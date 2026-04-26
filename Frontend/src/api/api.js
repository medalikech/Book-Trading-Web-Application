import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth APIs
export const registerUser = (data) => {
  return api.post('/auth/register', data);
};

export const loginUser = (data) => {
  return api.post('/auth/login', data);
};

// Posts APIs
export const getPosts = () => {
  return api.get('/posts');
};

export const createPost = (data) => {
  return api.post('/posts', data);
};

export const getPost = (id) => {
  return api.get(`/posts/${id}`);
};

export const updatePost = (id, data) => {
  return api.put(`/posts/${id}`, data);
};

export const deletePost = (id) => {
  return api.delete(`/posts/${id}`);
};

// Trade APIs
export const getMyTrades = () => {
  return api.get('/trades/my-trades');
};

export const acceptTrade = (id) => {
  return api.post(`/trades/${id}/accept`);
};

export const refuseTrade = (id) => {
  return api.post(`/trades/${id}/refuse`);
};

export const createTradeRequest = (data) => {
  return api.post('/trades', data);
};

export const getTrades = () => {
  return api.get('/trades');
};

export const getSentTrades = () => {
  return api.get('/trades/sent');
};

// Rating APIs
export const rateUser = (userId, stars) => {
  return api.post('/ratings', { user_id: userId, stars });
};

export const getUserRating = (userId) => {
  return api.get(`/ratings/user/${userId}`);
};

// Post (book) rating APIs
export const ratePost = (postId, stars) => {
  return api.post('/ratings/post', { post_id: postId, stars });
};

export const getPostRating = (postId) => {
  return api.get(`/ratings/post/${postId}`);
};

// User APIs
export const getUser = (id) => {
  return api.get(`/users/${id}`);
};

export const updateUser = (id, data) => {
  return api.put(`/users/${id}`, data);
};

export default api;
