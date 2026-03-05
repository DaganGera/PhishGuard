import api from './api';
import { ENDPOINTS } from '../constants/api';

export const getStats = () =>
    api.get(ENDPOINTS.DASHBOARD_STATS).then(r => r.data);

export const getDetectionHistory = (limit = 50) =>
    api.get(ENDPOINTS.DASHBOARD_DETECTIONS, { params: { limit } }).then(r => r.data);

export const getAlerts = () =>
    api.get(ENDPOINTS.DASHBOARD_DETECTIONS, {
        params: { limit: 50, verdict: 'PHISHING' },
    }).then(r => r.data);

export const submitFeedback = (detectionId, verdict) =>
    api.post(ENDPOINTS.FEEDBACK, {
        detection_id: detectionId,
        user_verdict: verdict,
    }).then(r => r.data);
