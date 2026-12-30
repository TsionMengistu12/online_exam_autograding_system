import { Users, GraduationCap, FileText, Activity } from "lucide-react";

import PageHeader from "../../components/common/PageHeader";
import StatCard from "../../components/common/StatCard";
import DashboardSection from "../../components/dashboard/DashboardSection";
import ChartPanel from "../../components/dashboard/ChartPanel";
import ActivityPanel from "../../components/dashboard/ActivityPanel";

const statistics = [
  {
    title: "Total Users",
    value: "—",
    description: "No statistics available",
    icon: Users,
  },
  {
    title: "Instructors",
    value: "—",
    description: "No statistics available",
    icon: GraduationCap,
  },
  {
    title: "Students",
    value: "—",
    description: "No statistics available",
    icon: Users,
  },
  {
    title: "Total Examinations",
    value: "—",
    description: "No statistics available",
    icon: FileText,
  },
  {
    title: "Active Examinations",
    value: "—",
    description: "No statistics available",
    icon: Activity,
  },
];

export default function AdminDashboard() {
  // Empty until actual data is supplied.
  const registrationData: {
    month: string;
    registrations: number;
  }[] = [];

  const activities: Parameters<typeof ActivityPanel>[0]["activities"] = [];

  return (
    <>
      <PageHeader
        title="Welcome to ExamFlow"
        description="Monitor users, examinations, and platform activity from one place."
      />

      <div className="stats-grid">
        {statistics.map((stat) => (
          <StatCard
            key={stat.title}
            title={stat.title}
            value={stat.value}
            description={stat.description}
            icon={stat.icon}
          />
        ))}
      </div>

      <DashboardSection
        title="User Registration Overview"
        description="Monthly platform registration activity."
      >
        <ChartPanel data={registrationData} />
      </DashboardSection>

      <DashboardSection
        title="Recent Platform Activity"
        description="A record of recent activities across the platform."
      >
        <ActivityPanel activities={activities} />
      </DashboardSection>
    </>
  );
}
