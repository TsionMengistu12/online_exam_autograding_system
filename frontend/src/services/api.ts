import axios from "axios";

const createApiClient = (baseURL: string | undefined) => {
  if (!baseURL) {
    throw new Error("API base URL is not configured.");
  }

  const client = axios.create({
    baseURL,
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
  import.meta.env.VITE_AUTH_API_URL
);

export const questionApi = createApiClient(
  import.meta.env.VITE_QUESTION_API_URL
);

export const examApi = createApiClient(
  import.meta.env.VITE_EXAM_API_URL
);

export const attemptApi = createApiClient(
  import.meta.env.VITE_ATTEMPT_API_URL
);

export const gradingApi = createApiClient(
  import.meta.env.VITE_GRADING_API_URL
);

export const notificationApi = createApiClient(
  import.meta.env.VITE_NOTIFICATION_API_URL
);

export const reportingApi = createApiClient(
  import.meta.env.VITE_REPORTING_API_URL
);