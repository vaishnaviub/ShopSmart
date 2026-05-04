import axios from 'axios';

const API = axios.create({ baseURL: '/api' });

API.interceptors.response.use(
  res => res,
  err => {
    const status = err?.response?.status;
    if (status !== 401 && status !== 404) {
      console.error('API error:', err.message);
    }
    return Promise.reject(err);
  }
);

// --- Products ---
export const fetchProducts = (params = {}) => API.get('/products/', { params });
export const fetchProduct = (id) => API.get(`/products/${id}/`);
export const fetchCategories = () => API.get('/products/categories/');
export const fetchFeatured = () => API.get('/products/featured/');

// --- Recommendations ---
export const fetchPopular = (limit = 10) =>
  API.get('/recommendations/popular/', { params: { limit } });
export const fetchSimilar = (productId, limit = 8) =>
  API.get(`/recommendations/similar/${productId}/`, { params: { limit } });
export const fetchCollaborative = (userId, limit = 8) =>
  API.get(`/recommendations/collaborative/${userId}/`, { params: { limit } });
export const fetchHybrid = (userId, limit = 10) =>
  API.get(`/recommendations/for/${userId}/`, { params: { limit } });

// --- Users ---
export const registerUser = (data) => API.post('/users/register/', data);
export const loginUser = (data) => API.post('/users/login/', data);
export const logoutUser = () => API.post('/users/logout/');
export const fetchMe = () => API.get('/users/me/');
export const trackInteraction = (data) => API.post('/users/interact/', data);