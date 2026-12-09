import api from './api';

export async function registerUser(payload) {
  const { data } = await api.post('/auth/register', payload);
  return data;
}

export async function loginUser(payload) {
  const { data } = await api.post('/auth/login', payload);
  return data;
}

export async function fetchCurrentUser() {
  const { data } = await api.get('/auth/me');
  return data;
}

export async function getUserProfile() {
  const { data } = await api.get('/users/profile');
  return data;
}

export async function updateUserProfile(payload) {
  const { data } = await api.put('/users/profile', payload);
  return data;
}
