import { useState } from "react";
import { Outlet, useLocation } from "react-router-dom";
import Sidebar from "../components/layout/Sidebar";
import Topbar from "../components/layout/Topbar";
import "../components/layout/layout.css";

const titles: Record<string, string> = { "/instructor": "Instructor Dashboard", "/instructor/questions": "Question Bank", "/instructor/create-exam": "Create Examination", "/instructor/exams": "My Examinations", "/instructor/results": "Student Results", "/instructor/analysis": "Question Analysis", "/instructor/reports": "Reports", "/instructor/notifications": "Notifications", "/instructor/profile": "Profile Settings" };
export default function InstructorLayout() { const [open, setOpen] = useState(false); const location = useLocation(); const title = location.pathname.startsWith("/instructor/exams/") ? "Examination Details" : titles[location.pathname] || "Instructor"; return <div className="dashboard-layout"><Sidebar role="instructor" open={open} onClose={() => setOpen(false)} /><div className="dashboard-main"><Topbar title={title} onMenuClick={() => setOpen(true)} /><main className="dashboard-content"><Outlet /></main></div></div>; }
