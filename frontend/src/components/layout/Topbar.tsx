import { Menu, Search, Bell, ChevronDown } from "lucide-react";

interface TopbarProps {
  title: string;
  onMenuClick: () => void;
  role: string;
}

export default function Topbar({ title, onMenuClick, role }: TopbarProps) {
  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          className="menu-button"
          onClick={onMenuClick}
          aria-label="Open sidebar"
        >
          <Menu size={22} />
        </button>

        <h2>{title}</h2>
      </div>

      <div className="topbar-right">
        <div className="topbar-search">
          <Search size={18} />
          <input type="text" placeholder="Search..." />
        </div>

        <button className="notification-button" aria-label="Notifications">
          <Bell size={20} />
          <span className="notification-dot" />
        </button>

        <div className="topbar-profile">
          <div className="profile-avatar">{role.charAt(0).toUpperCase()}</div>

          <div className="profile-info">
            <strong>{role}</strong>
            <span>{role === "Admin" ? "Administrator" : role}</span>
          </div>

          <ChevronDown size={16} />
        </div>
      </div>
    </header>
  );
}
