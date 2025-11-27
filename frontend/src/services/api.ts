import axios from 'axios';
import { authService } from './authService';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use(
  (config) => {
    const token = authService.getToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      authService.logout();
      window.location.href = '/';
    }
    return Promise.reject(error);
  }
);

export interface Application {
  id: number;
  applicant_name: string;
  amount: number;
  monthly_income: number;
  declared_debts: number;
  country: string;
  loan_purpose: string;
  created_at: string;
}

export interface PipelineStep {
  step_type: string;
  params: Record<string, any>;
}

export interface TerminalRule {
  condition: string;
  status: string;
}

export interface Pipeline {
  id: number;
  name: string;
  steps: PipelineStep[];
  terminal_rules: TerminalRule[];
  created_at: string;
}

export interface StepLog {
  step_type: string;
  status: string;
  output: Record<string, any>;
  message?: string;
}

export interface Run {
  id: number;
  application_id: number;
  pipeline_id: number;
  status: string;
  logs: StepLog[];
  created_at: string;
  completed_at?: string;
}

export const applicationsApi = {
  getAll: async (): Promise<Application[]> => {
    const response = await api.get<Application[]>('/applications');
    return response.data;
  },
  create: async (data: Omit<Application, 'id' | 'created_at'>): Promise<Application> => {
    const response = await api.post<Application>('/applications', data);
    return response.data;
  },
};

export const pipelinesApi = {
  getAll: async (): Promise<Pipeline[]> => {
    const response = await api.get<Pipeline[]>('/pipelines');
    return response.data;
  },
  getById: async (id: number): Promise<Pipeline> => {
    const response = await api.get<Pipeline>(`/pipelines/${id}`);
    return response.data;
  },
  create: async (data: Omit<Pipeline, 'id' | 'created_at'>): Promise<Pipeline> => {
    const response = await api.post<Pipeline>('/pipelines', data);
    return response.data;
  },
  update: async (id: number, data: Partial<Pipeline>): Promise<Pipeline> => {
    const response = await api.put<Pipeline>(`/pipelines/${id}`, data);
    return response.data;
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/pipelines/${id}`);
  },
};

export const runsApi = {
  getAll: async (): Promise<Run[]> => {
    const response = await api.get<Run[]>('/runs');
    return response.data;
  },
  getById: async (id: number): Promise<Run> => {
    const response = await api.get<Run>(`/runs/${id}`);
    return response.data;
  },
  create: async (data: { application_id: number; pipeline_id: number }): Promise<Run> => {
    const response = await api.post<Run>('/runs', data);
    return response.data;
  },
};

