import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
});

export async function uploadDocument(file, settings = {}) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('chunk_strategy', settings.chunkStrategy || 'semantic');
  formData.append('chunk_size', settings.chunkSize || 1000);
  formData.append('chunk_overlap', settings.chunkOverlap || 200);

  const response = await api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
}

export async function uploadBatch(files, settings = {}) {
  const formData = new FormData();
  files.forEach((file) => formData.append('files', file));
  formData.append('chunk_strategy', settings.chunkStrategy || 'semantic');
  formData.append('chunk_size', settings.chunkSize || 1000);
  formData.append('chunk_overlap', settings.chunkOverlap || 200);

  const response = await api.post('/upload/batch', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
}

export async function listDocuments(status = null, limit = 50, offset = 0) {
  const params = { limit, offset };
  if (status) params.status = status;
  const response = await api.get('/documents', { params });
  return response.data;
}

export async function getDocument(documentId) {
  const response = await api.get(`/documents/${documentId}`);
  return response.data;
}

export async function getDocumentStatus(documentId) {
  const response = await api.get(`/documents/${documentId}/status`);
  return response.data;
}

export async function exportDocument(documentId, format = 'json') {
  const response = await api.get(`/documents/${documentId}/export`, {
    params: { format },
    responseType: format === 'json' ? 'json' : 'text',
  });
  return response.data;
}

export async function retryDocument(documentId, options = {}) {
  const response = await api.post(`/documents/${documentId}/retry`, options);
  return response.data;
}

export async function deleteDocument(documentId) {
  const response = await api.delete(`/documents/${documentId}`);
  return response.data;
}

export async function getHealth() {
  const response = await api.get('/health');
  return response.data;
}

export async function getDiagnostics() {
  const response = await api.get('/health/diagnostics');
  return response.data;
}

export default api;
