import "./layout.css";
import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Users,
  GraduationCap,
  BookOpen,
  ClipboardList,
  FileBarChart,
  Bell,
  Settings,
  Award,
  LogOut,
  X,
} from "lucide-react";
import { useState } from "react";
import { LogoutDialog } from "../common/UiStates";

interface SidebarProps {
  open: boolean;
  onClose: () => void;
  role?: "admin" | "instructor" | "student";
}

const adminNavigation = [
  { label: "Dashboard", path: "/admin", icon: LayoutDashboard },
  { label: "User Management", path: "/admin/users", icon: Users },
  { label: "Instructors", path: "/admin/instructors", icon: GraduationCap },
  { label: "Students", path: "/admin/students", icon: Users },
  { label: "Examinations", path: "/admin/exams", icon: BookOpen },
  { label: "System Reports", path: "/admin/reports", icon: FileBarChart },
];

const instructorNavigation = [
  { label: "Dashboard", path: "/instructor", icon: LayoutDashboard },
  { label: "Question Bank", path: "/instructor/questions", icon: BookOpen },
  { label: "Create Examination", path: "/instructor/create-exam", icon: GraduationCap },
  { label: "My Examinations", path: "/instructor/exams", icon: ClipboardList },
  { label: "Student Results", path: "/instructor/results", icon: Users },
  { label: "Question Analysis", path: "/instructor/analysis", icon: FileBarChart },
  { label: "Reports", path: "/instructor/reports", icon: FileBarChart },
];

const studentNavigation = [
  { label: "Dashboard", path: "/student", icon: LayoutDashboard },
  { label: "Available Exams", path: "/student/exams", icon: BookOpen },
  { label: "Upcoming Exams", path: "/student/upcoming", icon: ClipboardList },
  { label: "My Attempts", path: "/student/attempts", icon: FileBarChart },
  { label: "My Results", path: "/student/results", icon: Award },
];

export default function Sidebar({ open, onClose, role = "admin" }: SidebarProps) {
  const [logoutOpen,setLogoutOpen]=useState(false);
  const navigation = role === "instructor" ? instructorNavigation : role === "student" ? studentNavigation : adminNavigation;
  return (
    <>
      {open && <div className="sidebar-overlay" onClick={onClose} />}

      <aside className={`sidebar ${open ? "sidebar-open" : ""}`}>
        <div className="sidebar-brand">
          <div className="brand-icon">E</div>
          <div>
            <h2>EXAMFLOW</h2>
            <span>{role.toUpperCase()} PANEL</span>
          </div>
          <button className="mobile-close" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        <div className="sidebar-section">
          <p className="sidebar-label">MAIN MENU</p>

          {navigation.map(({ label, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              end={path === "/admin" || path === "/student" || path === "/instructor"}
              onClick={onClose}
              className={({ isActive }) =>
                `sidebar-link ${isActive ? "active" : ""}`
              }
            >
              <Icon size={19} />
              <span>{label}</span>
            </NavLink>
          ))}
        </div>

        <div className="sidebar-section">
          <p className="sidebar-label">{role !== "admin" ? "ACCOUNT" : "SYSTEM"}</p>

          <NavLink
            to={`/${role}/notifications`}
            onClick={onClose}
            className="sidebar-link"
          >
            <Bell size={19} />
            <span>Notifications</span>
          </NavLink>

          <NavLink
            to={`/${role}/${role === "admin" ? "settings" : "profile"}`}
            onClick={onClose}
            className="sidebar-link"
          >
            <Settings size={19} />
            <span>{role === "admin" ? "Settings" : "Profile Settings"}</span>
          </NavLink>
        </div>

        <div className="sidebar-profile">
          <div className="profile-avatar">A</div>
          <div className="profile-info">
            <strong>{role === "instructor" ? "Instructor" : role === "student" ? "Student" : "Administrator"}</strong>
            <span>{role === "admin" ? "Admin account" : `${role} account`}</span>
          </div>
        </div>

        <button
          className="sidebar-logout"
          onClick={() => setLogoutOpen(true)}
        >
          <LogOut size={18} />
          Logout
        </button>
      </aside>
      <LogoutDialog open={logoutOpen} onCancel={()=>setLogoutOpen(false)}/>
    </>
  );
}
