import { reportingApi } from "./api";

export interface InstructorDashboardSummary {
  total_exams: number;
  total_questions: number;
  total_students: number;
  total_attempts: number;
  average_pass_rate: number;
}

export async function getInstructorDashboardSummary() {
  const response = await reportingApi.get<InstructorDashboardSummary>(
    "/api/reports/dashboard/"
  );

  return response.data;
}
