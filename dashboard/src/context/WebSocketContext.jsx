import React, { createContext, useContext, useEffect, useRef, useState, useCallback } from 'react';
import { WS_URL } from '../constants/api';

const WebSocketContext = createContext(null);

export function WebSocketProvider({ children }) {
    const [detections, setDetections] = useState([]);
    const [connectionStatus, setConnectionStatus] = useState('disconnected');
    const [lastEvent, setLastEvent] = useState(null);
    const wsRef = useRef(null);
    const reconnectTimeout = useRef(null);
    const reconnectDelay = useRef(1000);

    const connect = useCallback(() => {
        if (wsRef.current?.readyState === WebSocket.OPEN) return;

        try {
            const ws = new WebSocket(`${WS_URL}/api/v1/ws/feed`);
            wsRef.current = ws;

            ws.onopen = () => {
                setConnectionStatus('connected');
                reconnectDelay.current = 1000;
            };

            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    if (data.type === 'detection') {
                        setDetections(prev => [data.data, ...prev].slice(0, 100));
                        setLastEvent(data);
                    }
                    if (data.type === 'ping') {
                        ws.send('pong');
                    }
                } catch { }
            };

            ws.onclose = () => {
                setConnectionStatus('disconnected');
                // Exponential backoff reconnect
                reconnectTimeout.current = setTimeout(() => {
                    reconnectDelay.current = Math.min(reconnectDelay.current * 2, 30000);
                    connect();
                }, reconnectDelay.current);
            };

            ws.onerror = () => {
                ws.close();
            };
        } catch {
            setConnectionStatus('disconnected');
        }
    }, []);

    useEffect(() => {
        connect();
        return () => {
            if (wsRef.current) wsRef.current.close();
            if (reconnectTimeout.current) clearTimeout(reconnectTimeout.current);
        };
    }, [connect]);

    return (
        <WebSocketContext.Provider value={{ detections, connectionStatus, lastEvent }}>
            {children}
        </WebSocketContext.Provider>
    );
}

export function useWebSocket() {
    return useContext(WebSocketContext);
}
