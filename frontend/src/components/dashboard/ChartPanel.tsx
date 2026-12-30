import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import EmptyState from "../common/EmptyState";

interface RegistrationPoint {
  month: string;
  registrations: number;
}

interface ChartPanelProps {
  data: RegistrationPoint[];
}

export default function ChartPanel({ data }: ChartPanelProps) {
  if (data.length === 0) {
    return (
      <div className="chart-panel card">
        <EmptyState
          title="No registration data available"
          description="Monthly registration statistics will appear here when data is available."
        />
      </div>
    );
  }

  return (
    <div className="chart-panel card">
      <ResponsiveContainer width="100%" height={300}>
        <LineChart
          data={data}
          margin={{ top: 10, right: 15, left: 0, bottom: 5 }}
        >
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="month" />
          <YAxis allowDecimals={false} />
          <Tooltip />
          <Line
            type="monotone"
            dataKey="registrations"
            name="Registrations"
            stroke="#15803D"
            strokeWidth={3}
            dot={{ r: 4 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
