import api from './api';
import { ENDPOINTS } from '../constants/api';

export const analyzeURL = (url) =>
    api.post(ENDPOINTS.ANALYZE_URL, { url }).then(r => r.data);

export const analyzeEmail = (data) =>
    api.post(ENDPOINTS.ANALYZE_EMAIL, data).then(r => r.data);

export const analyzeText = (text, channel = 'dashboard') =>
    api.post(ENDPOINTS.ANALYZE_TEXT, { text, channel }).then(r => r.data);

export const analyzeVoice = (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post(ENDPOINTS.VOICE_ANALYZE, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 60000,
    }).then(r => r.data);
};

export const decodeQR = (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post(ENDPOINTS.DECODE_QR, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    }).then(r => r.data);
};

export const crawlSite = (url) =>
    api.post(ENDPOINTS.CRAWL_SITE, { url }).then(r => r.data);
