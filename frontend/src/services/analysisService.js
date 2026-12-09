import api from './api';

export async function runSingleAnalysis(payload) {
  const { data } = await api.post('/analysis/single', payload);
  return data;
}

export async function runBulkAnalysis(formData) {
  const { data } = await api.post('/analysis/bulk', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 180000,
  });
  return data;
}

export async function getAnalysisById(analysisId) {
  const { data } = await api.get(`/analysis/${analysisId}`);
  return data;
}

export async function getAnalysisHistory(params = {}) {
  const { data } = await api.get('/analysis/history', { params });
  return data;
}

export async function deleteAnalysis(analysisId) {
  await api.delete(`/analysis/${analysisId}`);
}

export async function getDashboardSummary() {
  const { data } = await api.get('/dashboard/summary');
  return data;
}

export async function getDashboardCharts() {
  const { data } = await api.get('/dashboard/charts');
  return data;
}

export async function getMlComparison() {
  const { data } = await api.get('/ml/comparison');
  return data;
}

export async function getMlModelsStatus() {
  const { data } = await api.get('/ml/models');
  return data;
}

export async function downloadAnalysisPdf(analysisId) {
  const response = await api.get(`/reports/analysis/${analysisId}`, {
    responseType: 'blob',
  });
  const url = window.URL.createObjectURL(new Blob([response.data], { type: 'application/pdf' }));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', `skillmatch_analysis_${analysisId}.pdf`);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}

export async function downloadAnalysesCsv(params = {}) {
  const response = await api.get('/reports/export-csv', {
    params,
    responseType: 'blob',
  });
  const url = window.URL.createObjectURL(new Blob([response.data], { type: 'text/csv' }));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', 'skillmatch_analyses.csv');
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}
