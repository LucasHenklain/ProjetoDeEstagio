/* eslint-disable @typescript-eslint/no-explicit-any */
// API Service for Stock Dashboard Backend Integration

const API_BASE_URL = 'https://homolog.scaladatacenters.com/api/api';

// Types for API responses
export interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  pages: number;
  current_page: number;
  per_page: number;
}

// Removido uso de hook fora de componente

class ApiClient {
  private baseURL: string;

  constructor(baseURL: string) {
    this.baseURL = baseURL;
  }

  public async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;
    const config: RequestInit = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    try {
      const response = await fetch(url, config);
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      console.error(`API request failed: ${endpoint}`, error);
      throw error;
    }
  }

  async get<T>(endpoint: string, params?: Record<string, any>): Promise<T> {
    const searchParams = params ? new URLSearchParams(params).toString() : '';
    const url = searchParams ? `${endpoint}?${searchParams}` : endpoint;
    
    return this.request<T>(url, {
      method: 'GET',
    });
  }

  async post<T>(endpoint: string, data?: any): Promise<T> {
    return this.request<T>(endpoint, {
      method: 'POST',
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  async put<T>(endpoint: string, data?: any): Promise<T> {
    return this.request<T>(endpoint, {
      method: 'PUT',
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  async delete<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint, {
      method: 'DELETE',
    });
  }
}

// Create API client instance
export const apiClient = new ApiClient(API_BASE_URL);

// Hook para uso nos componentes: injeta headers do contexto
import { useAuth } from "../context/useAuth";
export function useApiClient() {
  const { user } = useAuth();

  // Monta headers de autenticação e organização
  const getHeaders = () => {
    if (user && user.token && user.currentOrganization) {
      return {
        Authorization: `Bearer ${user.token}`,
        "X-Organization": user.currentOrganization.id,
      };
    }
    return {};
  };

  // Métodos de requisição
  return {
    get: <T>(endpoint: string, params?: Record<string, any>) => {
      const searchParams = params ? new URLSearchParams(params).toString() : '';
      const url = searchParams ? `${endpoint}?${searchParams}` : endpoint;
      return apiClient.request<T>(url, {
        method: 'GET',
        headers: getHeaders(),
      });
    },
    post: <T>(endpoint: string, data?: any) => {
      return apiClient.request<T>(endpoint, {
        method: 'POST',
        body: data ? JSON.stringify(data) : undefined,
        headers: getHeaders(),
      });
    },
    put: <T>(endpoint: string, data?: any) => {
      return apiClient.request<T>(endpoint, {
        method: 'PUT',
        body: data ? JSON.stringify(data) : undefined,
        headers: getHeaders(),
      });
    },
    delete: <T>(endpoint: string) => {
      return apiClient.request<T>(endpoint, {
        method: 'DELETE',
        headers: getHeaders(),
      });
    },
  };
}

// Dashboard API
export const dashboardApi = {
  getStats: () => apiClient.get('/dashboard/stats'),
  getAlerts: () => apiClient.get('/dashboard/alerts'),
  getRecentMovements: (limit?: number) => 
    apiClient.get('/dashboard/recent-movements', limit ? { limit } : undefined),
  getMostUsedItems: (limit?: number, days?: number) => 
    apiClient.get('/dashboard/most-used-items', { limit, days }),
  getMovementTrends: (days?: number) => 
    apiClient.get('/dashboard/movement-trends', days ? { days } : undefined),
  getStockForecast: () => apiClient.get('/dashboard/stock-forecast'),
};

// Inventory API
export const inventoryApi = {
  getItems: (params?: {
    page?: number;
    per_page?: number;
    search?: string;
    alert_level?: string;
  }) => apiClient.get<PaginatedResponse<any>>('/inventory', params),
  
  getItem: (id: number) => apiClient.get(`/inventory/${id}`),
  
  createItem: (data: any) => apiClient.post('/inventory', data),
  
  updateItem: (id: number, data: any) => apiClient.put(`/inventory/${id}`, data),
  
  deleteItem: (id: number) => apiClient.delete(`/inventory/${id}`),
  
  getAlerts: () => apiClient.get('/alerts'),
  
  getMostUsed: (limit?: number, days?: number) => 
    apiClient.get('/inventory/most-used', { limit, days }),
  
  getStats: () => apiClient.get('/inventory/stats'),
};

// Movements API
export const movementsApi = {
  getMovements: (params?: {
    page?: number;
    per_page?: number;
    item_id?: number;
    tipo?: string;
    chamado?: string;
    ordem_servico?: string;
  }) => apiClient.get<PaginatedResponse<any>>('/movements', params),
  
  getMovement: (id: number) => apiClient.get(`/movements/${id}`),
  
  createMovement: (data: any) => apiClient.post('/movements', data),
  
  getRecent: (limit?: number) => 
    apiClient.get('/movements/recent', limit ? { limit } : undefined),
  
  getByChamado: (chamado: string) => 
    apiClient.get(`/movements/by-chamado/${chamado}`),
  
  getByOrdemServico: (ordemServico: string) => 
    apiClient.get(`/movements/by-ordem-servico/${ordemServico}`),
};

// Consumption Requests API
export const consumptionApi = {
  getRequests: (params?: {
    page?: number;
    per_page?: number;
    status?: string;
  }) => apiClient.get<PaginatedResponse<any>>('/consumption-requests', params),
  
  getRequest: (id: number) => apiClient.get(`/consumption-requests/${id}`),
  
  createRequest: (data: any) => apiClient.post('/consumption-requests', data),
  
  approveRequest: (id: number, data?: any) => 
    apiClient.put(`/consumption-requests/${id}/approve`, data),
  
  rejectRequest: (id: number, data?: any) => 
    apiClient.put(`/consumption-requests/${id}/reject`, data),
  
  getPending: () => apiClient.get('/consumption-requests/pending'),
  
  getUrgent: () => apiClient.get('/consumption-requests/urgent'),
};

// Purchase Requests API
export const purchaseApi = {
  getRequests: (params?: {
    page?: number;
    per_page?: number;
    status?: string;
  }) => apiClient.get<PaginatedResponse<any>>('/purchase-requests', params),
  
  getRequest: (id: number) => apiClient.get(`/purchase-requests/${id}`),
  
  createRequest: (data: any) => apiClient.post('/purchase-requests', data),
  
  updateRequest: (id: number, data: any) => 
    apiClient.put(`/purchase-requests/${id}`, data),
  
  completeRequest: (id: number) => 
    apiClient.put(`/purchase-requests/${id}/complete`),
  
  cancelRequest: (id: number) => 
    apiClient.put(`/purchase-requests/${id}/cancel`),
  
  getOpen: () => apiClient.get('/purchase-requests/open'),
  
  autoGenerate: () => apiClient.post('/purchase-requests/auto-generate'),
  
  getStats: () => apiClient.get('/purchase-requests/stats'),
};

// Notifications API
export const notificationsApi = {
  getNotifications: (userId: number, params?: {
    page?: number;
    per_page?: number;
    lida?: boolean;
  }) => apiClient.get('/notifications', { user_id: userId, ...params }),
  
  getNotification: (id: number) => apiClient.get(`/notifications/${id}`),
  
  markAsRead: (id: number) => apiClient.put(`/notifications/${id}/read`),
  
  markAllAsRead: (userId: number) => 
    apiClient.put('/notifications/mark-all-read', { user_id: userId }),
  
  getUnreadCount: (userId: number) => 
    apiClient.get('/notifications/unread-count', { user_id: userId }),
};

// Alerts API
export const alertsApi = {
  getSummary: () => apiClient.get('/alerts/summary'),
  
  checkAlerts: () => apiClient.post('/alerts/check'),
  
  autoCreatePurchaseRequests: () => apiClient.post('/alerts/auto-purchase'),
  
  deactivateResolved: () => apiClient.put('/alerts/deactivate-resolved'),
  
  runDailyMaintenance: () => apiClient.post('/alerts/daily-maintenance'),
  
  getAlerts: () => apiClient.get('/alerts'),
};

// Reports API
export const reportsApi = {
  getInventoryReport: () => apiClient.get('/reports/inventory'),
  
  getMovementsReport: (days?: number) => 
    apiClient.get('/reports/movements', days ? { days } : undefined),
  
  getConsumptionReport: (days?: number) => 
    apiClient.get('/reports/consumption', days ? { days } : undefined),
  
  getPurchaseReport: () => apiClient.get('/reports/purchase'),
  
  getForecastReport: () => apiClient.get('/reports/forecast'),
  
  getCompleteReport: () => apiClient.get('/reports/complete'),
  
  exportReport: (data: {
    report_type: string;
    format?: string;
    days?: number;
  }) => apiClient.post('/reports/export', data),
};

// Auth API
export const authApi = {
  login: (credentials: { username: string; password: string }) => 
    apiClient.post('/auth/login', credentials),
  
  register: (userData: any) => apiClient.post('/auth/register', userData),
  
  getMe: () => apiClient.get('/auth/me'),
  
  logout: () => apiClient.post('/auth/logout'),
};

// Users API
export const usersApi = {
  getUsers: () => apiClient.get('/users'),
  
  getUser: (id: number) => apiClient.get(`/users/${id}`),
  
  createUser: (data: any) => apiClient.post('/users', data),
  
  updateUser: (id: number, data: any) => apiClient.put(`/users/${id}`, data),
  
  deleteUser: (id: number) => apiClient.delete(`/users/${id}`),
};

