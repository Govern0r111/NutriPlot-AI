import axios from 'axios';
import { supabase } from '../lib/supabaseClient';

const RENDER_API_BASE_URL = import.meta.env.VITE_RENDER_API_URL || 'https://nutriplot-ai-tj6g.onrender.com/api/v1';

const resolveApiBaseUrl = () => {
  const configuredBaseUrl = import.meta.env.VITE_API_URL;
  const isLocalhost = ['localhost', '127.0.0.1'].includes(window.location.hostname);

  if (!configuredBaseUrl) {
    return isLocalhost ? 'http://localhost:8000/api/v1' : RENDER_API_BASE_URL;
  }

  if (configuredBaseUrl.startsWith('/') && !isLocalhost) {
    return `${RENDER_API_BASE_URL.replace(/\/api\/v1$/, '')}${configuredBaseUrl}`;
  }

  return configuredBaseUrl;
};

const API_BASE_URL = resolveApiBaseUrl();

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add Supabase session token
api.interceptors.request.use(
  async (config) => {
    if (typeof FormData !== 'undefined' && config.data instanceof FormData) {
      if (typeof config.headers?.set === 'function') {
        config.headers.set('Content-Type', undefined);
      } else if (config.headers) {
        delete config.headers['Content-Type'];
      }
    }

    const { data: { session } } = await supabase.auth.getSession();
    if (session?.access_token) {
      config.headers.Authorization = `Bearer ${session.access_token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      await supabase.auth.signOut();
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default api;
