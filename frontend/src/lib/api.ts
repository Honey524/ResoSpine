const API_BASE_URL = 'http://localhost:5000';

// Helper function to get auth headers
export const getAuthHeaders = () => {
  const token = localStorage.getItem('accessToken');
  return {
    'Content-Type': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` }),
  };
};

// Authentication APIs
export const authAPI = {
  login: async (email: string, password: string) => {
    const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || 'Login failed');
    }
    return response.json();
  },

  register: async (data: any) => {
    const response = await fetch(`${API_BASE_URL}/api/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || 'Registration failed');
    }
    return response.json();
  },
};

// MRI Scan APIs
export const scanAPI = {
  uploadMRI: async (file: File, patientId?: number) => {
    const formData = new FormData();
    formData.append('file', file);
    if (patientId) {
      formData.append('patient_id', patientId.toString());
    }

    const token = localStorage.getItem('accessToken');
    const response = await fetch(`${API_BASE_URL}/api/predict`, {
      method: 'POST',
      headers: {
        ...(token && { 'Authorization': `Bearer ${token}` }),
      },
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || 'Upload failed');
    }
    return response.json();
  },

  getAllScans: async () => {
    const response = await fetch(`${API_BASE_URL}/api/scans`, {
      headers: getAuthHeaders(),
    });
    if (!response.ok) throw new Error('Failed to fetch scans');
    return response.json();
  },

  getScanById: async (id: number) => {
    const response = await fetch(`${API_BASE_URL}/api/scans/${id}`, {
      headers: getAuthHeaders(),
    });
    if (!response.ok) throw new Error('Failed to fetch scan');
    return response.json();
  },
};

// Appointment APIs
export const appointmentAPI = {
  getAll: async () => {
    const response = await fetch(`${API_BASE_URL}/api/appointments`, {
      headers: getAuthHeaders(),
    });
    if (!response.ok) throw new Error('Failed to fetch appointments');
    return response.json();
  },

  create: async (data: any) => {
    const response = await fetch(`${API_BASE_URL}/api/appointments`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to create appointment');
    return response.json();
  },

  update: async (id: number, data: any) => {
    const response = await fetch(`${API_BASE_URL}/api/appointments/${id}`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to update appointment');
    return response.json();
  },
};

// AI Chat APIs
export const chatAPI = {
  doctorChat: async (message: string, context?: any) => {
    const response = await fetch(`${API_BASE_URL}/api/chat/doctor`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ message, ...context }),
    });
    if (!response.ok) throw new Error('Chat failed');
    return response.json();
  },

  patientChat: async (message: string, context?: any) => {
    const response = await fetch(`${API_BASE_URL}/api/chat/patient`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ message, ...context }),
    });
    if (!response.ok) throw new Error('Chat failed');
    return response.json();
  },
};

// User APIs
export const userAPI = {
  getProfile: async (id: number) => {
    const response = await fetch(`${API_BASE_URL}/api/users/${id}`, {
      headers: getAuthHeaders(),
    });
    if (!response.ok) throw new Error('Failed to fetch user profile');
    return response.json();
  },

  updateProfile: async (id: number, data: any) => {
    const response = await fetch(`${API_BASE_URL}/api/users/${id}`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to update profile');
    return response.json();
  },
};

// Health Check
export const healthCheck = async () => {
  const response = await fetch(`${API_BASE_URL}/api/health`);
  if (!response.ok) throw new Error('API is not available');
  return response.json();
};
