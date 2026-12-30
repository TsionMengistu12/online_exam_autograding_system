import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import DashboardLayout from "./layouts/DashboardLayout";
import AdminDashboard from "./pages/admin/AdminDashboard";
import UserManagement from "./pages/admin/UserManagement";

function PlaceholderPage({ title }: { title: string }) {
  return (
    <div className="card">
      <h2>{title}</h2>
      <p>This page will be implemented in the next steps.</p>
    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Admin routes */}
        <Route path="/admin" element={<DashboardLayout role="admin" />}>
          <Route index element={<AdminDashboard />} />
          <Route
            path="users"
            element={<PlaceholderPage title="User Management" />}
          />
          <Route
            path="instructors"
            element={<PlaceholderPage title="Instructor Management" />}
          />
          <Route
            path="students"
            element={<PlaceholderPage title="Student Management" />}
          />
          <Route
            path="examinations"
            element={<PlaceholderPage title="Examinations" />}
          />
          <Route
            path="reports"
            element={<PlaceholderPage title="System Reports" />}
          />
          <Route
            path="notifications"
            element={<PlaceholderPage title="Notifications" />}
          />
          <Route
            path="settings"
            element={<PlaceholderPage title="Admin Settings" />}
          />
          <Route path="users" element={<UserManagement />} />
        </Route>

        {/* Instructor routes */}
        <Route
          path="/instructor"
          element={<DashboardLayout role="instructor" />}
        >
          <Route
            index
            element={<PlaceholderPage title="Instructor Dashboard" />}
          />
        </Route>

        {/* Student routes */}
        <Route path="/student" element={<DashboardLayout role="student" />}>
          <Route
            index
            element={<PlaceholderPage title="Student Dashboard" />}
          />
        </Route>

        <Route path="/" element={<Navigate to="/admin" replace />} />
        <Route path="*" element={<Navigate to="/admin" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
