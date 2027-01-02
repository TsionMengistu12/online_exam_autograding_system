import { useState } from "react";
import { Outlet, useLocation } from "react-router-dom";
import Sidebar from "../components/layout/Sidebar";
import Topbar from "../components/layout/Topbar";
import "../components/layout/layout.css";

const titles: Record<string,string> = { "/student":"Student Dashboard", "/student/exams":"Available Examinations", "/student/upcoming":"Upcoming Examinations", "/student/attempts":"My Examination Attempts", "/student/results":"My Results", "/student/notifications":"Notifications", "/student/profile":"My Profile" };
export default function StudentLayout(){const [open,setOpen]=useState(false);const location=useLocation();const t=location.pathname.startsWith("/student/exams/")?"Examination Details":location.pathname.startsWith("/student/attempt/")?"Examination in Progress":location.pathname.startsWith("/student/results/")?"My Examination Result":location.pathname.startsWith("/student/submitted/")?"Examination Submitted":titles[location.pathname]||"Student";return <div className="dashboard-layout"><Sidebar role="student" open={open} onClose={()=>setOpen(false)}/><div className="dashboard-main"><Topbar title={t} onMenuClick={()=>setOpen(true)}/><main className="dashboard-content"><Outlet/></main></div></div>}
