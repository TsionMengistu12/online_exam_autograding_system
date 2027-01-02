import "./common.css";
interface BadgeProps {
  children: string;
  status?: "success" | "warning" | "danger" | "neutral";
}

export default function Badge({ children, status = "neutral" }: BadgeProps) {
  return <span className={`status-badge ${status}`}>{children}</span>;
}
