import axios from 'axios';


const API_URL = import.meta.env.VITE_ENVIRONMENT === 'production' ? import.meta.env.VITE_API_URL : 'http://localhost:8000';

const publicInstance = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

const fileUploadInstance = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'multipart/form-data',
  },
});

export { publicInstance, fileUploadInstance };