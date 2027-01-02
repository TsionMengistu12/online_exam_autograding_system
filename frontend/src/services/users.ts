export interface PlatformUser {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: 'ADMIN' | 'INSTRUCTOR' | 'STUDENT';
  created_at: string;
  is_active?: boolean;
}

const AUTH_ROOT = (import.meta.env.VITE_AUTH_API_URL || 'http://localhost:8001').replace(/\/+$/, '');
const AUTH_API = AUTH_ROOT.endsWith('/api/auth') ? AUTH_ROOT : `${AUTH_ROOT}/api/auth`;

function getHeaders() {
  const token = localStorage.getItem('access_token') || localStorage.getItem('access');

  return {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
}

async function handleResponse(response: Response) {
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data.detail ||
      data.message ||
      data.email?.[0] ||
      data.password?.[0] ||
      'Request failed. Please try again.'
    );
  }

  return data;
}

export async function getUsers(): Promise<PlatformUser[]> {
  const response = await fetch(`${AUTH_API}/users/`, {
    headers: getHeaders(),
  });

  const data = await handleResponse(response);

  return Array.isArray(data) ? data : data.results || [];
}

export async function login(email: string, password: string) {
  const response = await fetch(`${AUTH_API}/login/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });
  return handleResponse(response) as Promise<{ access: string; refresh: string }>;
}

export async function registerStudent(payload: {
  email: string;
  first_name: string;
  last_name: string;
  password: string;
}) {
  const response = await fetch(`${AUTH_API}/register/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  return handleResponse(response);
}

export async function createUser(payload: {
  email: string;
  first_name: string;
  last_name: string;
  password: string;
  role: 'ADMIN' | 'INSTRUCTOR' | 'STUDENT';
}) {
  const response = await fetch(`${AUTH_API}/users/`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify(payload),
  });
  return handleResponse(response);
}

export async function setUserStatus(id: string, is_active: boolean) {
  const response = await fetch(`${AUTH_API}/users/${id}/status/`, {
    method: 'PATCH',
    headers: getHeaders(),
    body: JSON.stringify({ is_active }),
  });
  return handleResponse(response);
}
