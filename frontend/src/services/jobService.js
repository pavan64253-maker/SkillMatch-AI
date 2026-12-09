import api from './api';

export async function createJob(payload) {
  const { data } = await api.post('/jobs/', payload);
  return data;
}

export async function listJobs() {
  const { data } = await api.get('/jobs/');
  return data;
}

export async function getJobById(jobId) {
  const { data } = await api.get(`/jobs/${jobId}`);
  return data;
}

export async function deleteJob(jobId) {
  await api.delete(`/jobs/${jobId}`);
}
