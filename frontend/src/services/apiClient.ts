import axios, { type AxiosInstance, AxiosError, type InternalAxiosRequestConfig } from 'axios';

const BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

export const apiClient: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  timeout: 60000,
  headers: {
    Accept: 'application/json',
  },
});

// Request Interceptor
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem('agenthire_auth_token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error: AxiosError) => Promise.reject(error)
);

// Response Interceptor — unwrap .data
apiClient.interceptors.response.use(
  (response) => response.data,
  (error: AxiosError) => {
    const detail = (error.response?.data as { detail?: string | object })?.detail;
    const message =
      typeof detail === 'string'
        ? detail
        : (error.response?.data as { message?: string })?.message
        ?? error.message
        ?? 'An unexpected error occurred';
    return Promise.reject({ message, status: error.response?.status ?? 500, originalError: error });
  }
);

// Typed helpers
export const api = {
  get: <T>(url: string, params?: Record<string, unknown>): Promise<T> =>
    apiClient.get(url, { params }) as unknown as Promise<T>,
  post: <T>(url: string, data?: unknown): Promise<T> =>
    apiClient.post(url, data) as unknown as Promise<T>,
  patch: <T>(url: string, data?: unknown): Promise<T> =>
    apiClient.patch(url, data) as unknown as Promise<T>,
  delete: <T>(url: string): Promise<T> =>
    apiClient.delete(url) as unknown as Promise<T>,
};
