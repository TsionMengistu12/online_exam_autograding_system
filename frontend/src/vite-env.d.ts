/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_AUTH_API_URL: string;
  readonly VITE_QUESTION_API_URL: string;
  readonly VITE_EXAM_API_URL: string;
  readonly VITE_ATTEMPT_API_URL: string;
  readonly VITE_GRADING_API_URL: string;
  readonly VITE_NOTIFICATION_API_URL: string;
  readonly VITE_REPORTING_API_URL: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}