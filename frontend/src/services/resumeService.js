import api from './api';

export async function uploadResumeFile(file) {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await api.post('/resumes/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}

export async function listResumes() {
  const { data } = await api.get('/resumes/');
  return data;
}

export async function getResumeById(resumeId) {
  const { data } = await api.get(`/resumes/${resumeId}`);
  return data;
}

export async function deleteResume(resumeId) {
  await api.delete(`/resumes/${resumeId}`);
}
