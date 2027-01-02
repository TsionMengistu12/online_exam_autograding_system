import {
  Users,
  GraduationCap,
  BookOpen,
  ClipboardList,
  Activity,
  BarChart3,
} from "lucide-react";
import Card from "../../components/common/Card";
import "./admin.css";
import { useEffect, useState } from "react";
import { getUsers } from "../../services/users";
import { authApi, examApi, reportingApi } from "../../services/api";
import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const statisticItems = [
  {
    title: "Total Users",
    icon: Users,
    description: "Registered platform accounts",
  },
  {
    title: "Instructors",
    icon: GraduationCap,
    description: "Registered instructors",
  },
  {
    title: "Students",
    icon: Users,
    description: "Registered students",
  },
  {
    title: "Total Exams",
    icon: BookOpen,
    description: "Created examinations",
  },
  {
    title: "Active Exams",
    icon: ClipboardList,
    description: "Currently available exams",
  },
];

export default function AdminDashboard() {
  const [stats, setStats] = useState<Record<string, number>>({});
  const [userCount, setUserCount] = useState<number | null>(null);
  const [registrationHistory,setRegistrationHistory]=useState<{month:string;total:number;students:number;instructors:number;admins:number}[]>([]);
  useEffect(() => { let alive = true; Promise.allSettled([getUsers(), examApi.get("/"), reportingApi.get("/dashboard/"),authApi.get("/users/registration-history/")]).then(([u, e, r,h]) => { if (!alive) return; const rows = u.status === "fulfilled" ? u.value : []; const exams = e.status === "fulfilled" ? (Array.isArray(e.value.data) ? e.value.data : e.value.data.results || []) : []; setUserCount(u.status === "fulfilled" ? rows.length : null); setStats({ instructors: rows.filter(x => x.role === "INSTRUCTOR").length, students: rows.filter(x => x.role === "STUDENT").length, exams: exams.length, active: exams.filter((x: { status?: string }) => ["PUBLISHED", "ACTIVE"].includes(x.status || "")).length, attempts: r.status === "fulfilled" ? Number(r.value.data.total_attempts || 0) : 0 });if(h.status==="fulfilled")setRegistrationHistory(h.value.data.registration_history||[]); }); return () => { alive = false; }; }, []);
  return (
    <div className="page-container">
      <div className="page-heading">
        <h1>Admin Dashboard</h1>
        <p>Monitor users, examinations and platform activity.</p>
      </div>

      <section className="dashboard-section">
        <h2 className="section-title">Platform Overview</h2>

        <div className="stats-grid">
          {statisticItems.map(({ title, icon: Icon, description }) => (
            <Card key={title}>
              <div className="stat-card">
                <div className="stat-top">
                  <span>{title}</span>
                  <div className="stat-icon">
                    <Icon size={21} />
                  </div>
                </div>

                <div className="stat-value">{title === "Total Users" ? userCount ?? "—" : title === "Instructors" ? stats.instructors ?? "—" : title === "Students" ? stats.students ?? "—" : title === "Total Exams" ? stats.exams ?? "—" : stats.active ?? "—"}</div>
                <p>{description}</p>
                <span className="stat-note">Awaiting reporting data</span>
              </div>
            </Card>
          ))}
        </div>
      </section>

      <section className="dashboard-section">
        <h2 className="section-title">Platform Activity</h2>

        <Card>
          <div className="section-card-heading">
            <div>
              <h3>User Registration Activity</h3>
              <p>Monthly registration overview</p>
            </div>
            <Activity size={21} color="#166534" />
          </div>

          <div className="empty-chart">
            <BarChart3 size={38} />
            <p>Monthly user registrations by role</p>
            <ResponsiveContainer width="100%" height={180}><LineChart data={registrationHistory}><XAxis dataKey="month"/><YAxis allowDecimals={false}/><Tooltip/><Line type="monotone" dataKey="students" name="Students" stroke="#15803d"/><Line type="monotone" dataKey="instructors" name="Instructors" stroke="#86a98c"/><Line type="monotone" dataKey="admins" name="Admins" stroke="#d97706"/></LineChart></ResponsiveContainer>
          </div>
        </Card>
      </section>

      <section className="dashboard-section">
        <h2 className="section-title">Recent Platform Activity</h2>

        <Card>
          <div className="empty-activity">
            <Activity size={30} />
            <h3>No activity data loaded</h3>
            <p>
              Recent registrations, exam creation and account changes will
              appear here when the activity endpoint is connected.
            </p>
          </div>
        </Card>
      </section>
    </div>
  );
}
