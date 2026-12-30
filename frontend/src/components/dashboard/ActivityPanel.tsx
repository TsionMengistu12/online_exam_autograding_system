import DataTable from "../common/DataTable";
import EmptyState from "../common/EmptyState";
import StatusBadge from "../common/StatusBadge";
import type { TableColumn } from "../common/DataTable";

export interface Activity {
  id: string | number;
  user: string;
  activity: string;
  date: string;
  status: string;
}

interface ActivityPanelProps {
  activities: Activity[];
}

const columns: TableColumn<Activity>[] = [
  {
    header: "User",
    render: (item) => item.user,
  },
  {
    header: "Activity",
    render: (item) => item.activity,
  },
  {
    header: "Date",
    render: (item) => item.date,
  },
  {
    header: "Status",
    render: (item) => <StatusBadge status={item.status} />,
  },
];

export default function ActivityPanel({ activities }: ActivityPanelProps) {
  if (activities.length === 0) {
    return (
      <div className="card">
        <EmptyState
          title="No recent activity"
          description="Platform activity will appear here when records are available."
        />
      </div>
    );
  }

  return (
    <DataTable
      columns={columns}
      data={activities}
      getRowKey={(item) => item.id}
    />
  );
}
