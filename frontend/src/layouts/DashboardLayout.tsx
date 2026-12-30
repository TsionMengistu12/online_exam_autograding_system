import { useState } from "react";
import { Outlet, useLocation } from "react-router-dom";
import Sidebar from "../components/layout/Sidebar";
import Topbar from "../components/layout/Topbar";

interface DashboardLayoutProps {
  role: "admin" | "instructor" | "student";
}

export default function DashboardLayout({ role }: DashboardLayoutProps) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const location = useLocation();

  const pageTitles: Record<string, string> = {
    "/admin": "Admin Dashboard",
    "/admin/users": "User Management",
    "/admin/instructors": "Instructor Management",
    "/admin/students": "Student Management",
    "/admin/examinations": "Examinations",
    "/admin/reports": "System Reports",
    "/admin/notifications": "Notifications",
    "/admin/settings": "Admin Settings",

    "/instructor": "Instructor Dashboard",
    "/instructor/questions": "Question Bank",
    "/instructor/create-exam": "Create Examination",
    "/instructor/exams": "My Examinations",
    "/instructor/results": "Student Results",
    "/instructor/analysis": "Question Analysis",
    "/instructor/reports": "Reports",
    "/instructor/notifications": "Notifications",
    "/instructor/settings": "Profile Settings",

    "/student": "Student Dashboard",
    "/student/exams": "Available Examinations",
    "/student/upcoming": "Upcoming Examinations",
    "/student/attempts": "My Attempts",
    "/student/results": "My Results",
    "/student/notifications": "Notifications",
    "/student/settings": "Profile Settings",
  };

  const title = pageTitles[location.pathname] ?? "ExamFlow";

  const roleName = role.charAt(0).toUpperCase() + role.slice(1);

  return (
    <div className="dashboard-layout">
      <Sidebar
        role={role}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <div className="dashboard-main">
        <Topbar
          title={title}
          role={roleName}
          onMenuClick={() => setSidebarOpen(true)}
        />

        <main className="dashboard-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
