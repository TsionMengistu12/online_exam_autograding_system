import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import DashboardLayout from "./layouts/DashboardLayout";
import AdminDashboard from "./pages/admin/AdminDashboard";
import UserManagement from "./pages/admin/UserManagement";
import InstructorManagement from "./pages/admin/InstructorManagement";
import StudentManagement from "./pages/admin/StudentManagement";
import { ForgotPasswordPage, LoginPage } from "./pages/admin/AuthPages";
import SystemReports from "./pages/admin/SystemReports";
import AdminSettings from "./pages/admin/AdminSettings";
import InstructorLayout from "./layouts/InstructorLayout";
import { InstructorDashboard, QuestionBank, ExamList, CreateExam, ExamDetails, InstructorResults, ResultDetails, QuestionAnalysis, InstructorReports, NotificationsPage, InstructorProfile } from "./pages/instructor/InstructorPages";
import StudentLayout from "./layouts/StudentLayout";
import { StudentDashboard, AvailableExams, UpcomingExams, StudentExamDetails, TakeExam, SubmitConfirmation, ExamSubmitted, MyAttempts, MyResults, StudentResultDetails, StudentNotifications, StudentProfile } from "./pages/student/StudentPages";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/" element={<Navigate to="/admin" replace />} />

        <Route path="/admin" element={<DashboardLayout />}>
          <Route index element={<AdminDashboard />} />

          <Route path="users" element={<UserManagement />} />

          <Route path="instructors" element={<InstructorManagement />} />

          <Route path="students" element={<StudentManagement />} />
          <Route path="reports" element={<SystemReports />} />
          <Route path="settings" element={<AdminSettings />} />
        </Route>

        <Route path="/instructor" element={<InstructorLayout />}>
          <Route index element={<InstructorDashboard />} />
          <Route path="questions" element={<QuestionBank />} />
          <Route path="create-exam" element={<CreateExam />} />
          <Route path="exams" element={<ExamList />} />
          <Route path="exams/:examId" element={<ExamDetails />} />
          <Route path="results" element={<InstructorResults />} />
          <Route path="results/:resultId" element={<ResultDetails />} />
          <Route path="analysis" element={<QuestionAnalysis />} />
          <Route path="reports" element={<InstructorReports />} />
          <Route path="notifications" element={<NotificationsPage />} />
          <Route path="profile" element={<InstructorProfile />} />
        </Route>

        <Route path="/student" element={<StudentLayout />}>
          <Route index element={<StudentDashboard/>}/>
          <Route path="exams" element={<AvailableExams/>}/>
          <Route path="upcoming" element={<UpcomingExams/>}/>
          <Route path="exams/:examId" element={<StudentExamDetails/>}/>
          <Route path="attempt/:attemptId" element={<TakeExam/>}/>
          <Route path="attempt/:attemptId/confirm" element={<SubmitConfirmation/>}/>
          <Route path="submitted/:attemptId" element={<ExamSubmitted/>}/>
          <Route path="attempts" element={<MyAttempts/>}/>
          <Route path="results" element={<MyResults/>}/>
          <Route path="results/:resultId" element={<StudentResultDetails/>}/>
          <Route path="notifications" element={<StudentNotifications/>}/>
          <Route path="profile" element={<StudentProfile/>}/>
        </Route>

        <Route path="*" element={<Navigate to="/admin" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
