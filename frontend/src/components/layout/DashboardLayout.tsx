import "./layout.css";
import { useState } from "react";
import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";
import Topbar from "./Topbar";
import "../components/layout/layout.css";

export default function DashboardLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="dashboard-layout">
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <Topbar onMenuClick={() => setSidebarOpen(true)} />

      <main className="dashboard-main">
        <Outlet />
      </main>
    </div>
  );
}
