import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
});

export const uploadPDF = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/upload/pdf', formData);
  return response.data;
};

export const uploadCSV = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/upload/csv', formData);
  return response.data;
};

export const predictSingle = async (text) => {
  const response = await axios.post(`${API_BASE_URL}/predict/`, {
    text: text,
  }, {
    headers: {
      'Content-Type': 'application/json',
    },
  });
  
  return response.data;
};

export const checkHealth = async () => {
  const response = await api.get('/');
  return response.data;
};

