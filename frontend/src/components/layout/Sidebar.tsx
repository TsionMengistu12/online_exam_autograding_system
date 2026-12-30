import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Users,
  UserRound,
  GraduationCap,
  FileText,
  ClipboardList,
  BarChart3,
  Bell,
  Settings,
  BookOpen,
  PlusCircle,
  LogOut,
  X,
} from "lucide-react";

interface SidebarProps {
  role: "admin" | "instructor" | "student";
  isOpen: boolean;
  onClose: () => void;
}

const navigation = {
  admin: [
    { label: "Dashboard", path: "/admin", icon: LayoutDashboard },
    { label: "User Management", path: "/admin/users", icon: Users },
    { label: "Instructors", path: "/admin/instructors", icon: UserRound },
    { label: "Students", path: "/admin/students", icon: GraduationCap },
    { label: "Examinations", path: "/admin/examinations", icon: FileText },
    { label: "System Reports", path: "/admin/reports", icon: BarChart3 },
    { label: "Notifications", path: "/admin/notifications", icon: Bell },
    { label: "Settings", path: "/admin/settings", icon: Settings },
  ],

  instructor: [
    { label: "Dashboard", path: "/instructor", icon: LayoutDashboard },
    { label: "Question Bank", path: "/instructor/questions", icon: BookOpen },
    {
      label: "Create Examination",
      path: "/instructor/create-exam",
      icon: PlusCircle,
    },
    { label: "My Examinations", path: "/instructor/exams", icon: FileText },
    {
      label: "Student Results",
      path: "/instructor/results",
      icon: ClipboardList,
    },
    {
      label: "Question Analysis",
      path: "/instructor/analysis",
      icon: BarChart3,
    },
    { label: "Reports", path: "/instructor/reports", icon: BarChart3 },
    { label: "Notifications", path: "/instructor/notifications", icon: Bell },
    { label: "Profile Settings", path: "/instructor/settings", icon: Settings },
  ],

  student: [
    { label: "Dashboard", path: "/student", icon: LayoutDashboard },
    { label: "Available Exams", path: "/student/exams", icon: FileText },
    { label: "Upcoming Exams", path: "/student/upcoming", icon: ClipboardList },
    { label: "My Attempts", path: "/student/attempts", icon: BookOpen },
    { label: "My Results", path: "/student/results", icon: BarChart3 },
    { label: "Notifications", path: "/student/notifications", icon: Bell },
    { label: "Profile Settings", path: "/student/settings", icon: Settings },
  ],
};

const roleLabels = {
  admin: "Administrator",
  instructor: "Instructor",
  student: "Student",
};

export default function Sidebar({ role, isOpen, onClose }: SidebarProps) {
  const links = navigation[role];

  return (
    <>
      {isOpen && <div className="sidebar-overlay" onClick={onClose} />}

      <aside className={`sidebar ${isOpen ? "sidebar-open" : ""}`}>
        <div className="sidebar-brand">
          <div className="brand-logo">E</div>

          <div className="brand-text">
            <h2>EXAMFLOW</h2>
            <span>ONLINE EXAMINATION SYSTEM</span>
          </div>

          <button
            className="sidebar-close"
            onClick={onClose}
            aria-label="Close sidebar"
          >
            <X size={20} />
          </button>
        </div>

        <div className="sidebar-role">{roleLabels[role]}</div>

        <nav className="sidebar-nav">
          {links.map((item) => {
            const Icon = item.icon;

            return (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.path === `/${role}`}
                onClick={onClose}
                className={({ isActive }) =>
                  `sidebar-link ${isActive ? "active" : ""}`
                }
              >
                <Icon size={19} />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <button className="sidebar-link logout-link">
            <LogOut size={19} />
            <span>Logout</span>
          </button>
        </div>
      </aside>
    </>
  );
}
