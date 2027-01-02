import axios from "axios";

const createApiClient = (baseURL: string | undefined, servicePath: string) => {
  if (!baseURL) {
    throw new Error("API base URL is not configured.");
  }

  const normalizedBase = baseURL.replace(/\/+$/, "");
  const normalizedServicePath = servicePath.replace(/^\/+|\/+$/g, "");
  const client = axios.create({
    baseURL: normalizedBase.endsWith(`/${normalizedServicePath}`)
      ? normalizedBase
      : `${normalizedBase}/${normalizedServicePath}`,
    headers: {
      "Content-Type": "application/json",
    },
    timeout: 15000,
  });

  client.interceptors.request.use((config) => {
    const token = localStorage.getItem("access_token");

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  });

  return client;
};

export const authApi = createApiClient(
  import.meta.env.VITE_AUTH_API_URL,
  "api/auth",
);

export const questionApi = createApiClient(
  import.meta.env.VITE_QUESTION_API_URL,
  "api/questions",
);

export const examApi = createApiClient(
  import.meta.env.VITE_EXAM_API_URL,
  "api/exams",
);

export const attemptApi = createApiClient(
  import.meta.env.VITE_ATTEMPT_API_URL,
  "api/attempts",
);

export const gradingApi = createApiClient(
  import.meta.env.VITE_GRADING_API_URL,
  "api/grading",
);

export const notificationApi = createApiClient(
  import.meta.env.VITE_NOTIFICATION_API_URL,
  "api/notifications",
);

export const reportingApi = createApiClient(
  import.meta.env.VITE_REPORTING_API_URL,
  "api/reports",
);
