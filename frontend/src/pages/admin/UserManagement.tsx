import { useMemo, useState } from "react";
import { Plus, Search, Users, UserCheck, UserX } from "lucide-react";

import PageHeader from "../../components/common/PageHeader";
import Button from "../../components/common/Button";
import StatCard from "../../components/common/StatCard";
import Modal from "../../components/common/Modal";
import FormField from "../../components/common/FormField";
import DataTable from "../../components/common/DataTable";
import StatusBadge from "../../components/common/StatusBadge";

interface User {
  id: number;
  fullName: string;
  email: string;
  phone: string;
  role: "Admin" | "Instructor" | "Student";
  status: "Active" | "Inactive";
}

const ITEMS_PER_PAGE = 8;

export default function UserManagement() {
  const [users, setUsers] = useState<User[]>([]);
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState("All");
  const [statusFilter, setStatusFilter] = useState("All");
  const [currentPage, setCurrentPage] = useState(1);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const filteredUsers = useMemo(() => {
    return users.filter((user) => {
      const searchValue = search.toLowerCase();

      const matchesSearch =
        user.fullName.toLowerCase().includes(searchValue) ||
        user.email.toLowerCase().includes(searchValue);

      const matchesRole = roleFilter === "All" || user.role === roleFilter;

      const matchesStatus =
        statusFilter === "All" || user.status === statusFilter;

      return matchesSearch && matchesRole && matchesStatus;
    });
  }, [users, search, roleFilter, statusFilter]);

  const totalPages = Math.ceil(filteredUsers.length / ITEMS_PER_PAGE);

  const paginatedUsers = filteredUsers.slice(
    (currentPage - 1) * ITEMS_PER_PAGE,
    currentPage * ITEMS_PER_PAGE,
  );

  const activeUsers = users.filter((user) => user.status === "Active").length;

  const inactiveUsers = users.filter(
    (user) => user.status === "Inactive",
  ).length;

  function addUser(user: Omit<User, "id">) {
    setUsers((previous) => [...previous, { ...user, id: Date.now() }]);

    setCurrentPage(1);
    setIsModalOpen(false);
  }

  const columns = [
    {
      header: "Full Name",
      render: (user: User) => <strong>{user.fullName}</strong>,
    },
    {
      header: "Email Address",
      render: (user: User) => user.email,
    },
    {
      header: "Phone",
      render: (user: User) => user.phone || "—",
    },
    {
      header: "Role",
      render: (user: User) => user.role,
    },
    {
      header: "Status",
      render: (user: User) => <StatusBadge status={user.status} />,
    },
  ];

  return (
    <>
      <PageHeader
        title="User Management"
        description="Manage platform accounts, roles, and account status."
        action={
          <Button onClick={() => setIsModalOpen(true)}>
            <Plus size={17} />
            Add User
          </Button>
        }
      />

      <div className="stats-grid">
        <StatCard
          title="Total Users"
          value={users.length}
          description="Users currently in this page session"
          icon={Users}
        />

        <StatCard
          title="Active Users"
          value={activeUsers}
          description="Accounts marked active"
          icon={UserCheck}
        />

        <StatCard
          title="Inactive Users"
          value={inactiveUsers}
          description="Accounts marked inactive"
          icon={UserX}
        />
      </div>

      <section className="user-management-section">
        <div className="user-toolbar">
          <div className="user-search">
            <Search size={18} />

            <input
              type="search"
              placeholder="Search by name or email..."
              value={search}
              onChange={(event) => {
                setSearch(event.target.value);
                setCurrentPage(1);
              }}
            />
          </div>

          <select
            value={roleFilter}
            onChange={(event) => {
              setRoleFilter(event.target.value);
              setCurrentPage(1);
            }}
            aria-label="Filter by role"
          >
            <option value="All">All Roles</option>
            <option value="Admin">Admin</option>
            <option value="Instructor">Instructor</option>
            <option value="Student">Student</option>
          </select>

          <select
            value={statusFilter}
            onChange={(event) => {
              setStatusFilter(event.target.value);
              setCurrentPage(1);
            }}
            aria-label="Filter by status"
          >
            <option value="All">All Statuses</option>
            <option value="Active">Active</option>
            <option value="Inactive">Inactive</option>
          </select>
        </div>

        <DataTable
          columns={columns}
          data={paginatedUsers}
          getRowKey={(user) => user.id}
          emptyTitle="No users found"
          emptyDescription={
            users.length === 0
              ? "No user records have been added in this session."
              : "Try changing your search or filters."
          }
        />

        {filteredUsers.length > 0 && (
          <div className="pagination">
            <span>
              Showing {(currentPage - 1) * ITEMS_PER_PAGE + 1}–
              {Math.min(currentPage * ITEMS_PER_PAGE, filteredUsers.length)} of{" "}
              {filteredUsers.length} users
            </span>

            <div>
              <Button
                variant="secondary"
                disabled={currentPage === 1}
                onClick={() => setCurrentPage((page) => page - 1)}
              >
                Previous
              </Button>

              <span className="pagination-page">
                {currentPage} / {totalPages}
              </span>

              <Button
                variant="secondary"
                disabled={currentPage >= totalPages}
                onClick={() => setCurrentPage((page) => page + 1)}
              >
                Next
              </Button>
            </div>
          </div>
        )}
      </section>

      <AddUserModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onAdd={addUser}
      />
    </>
  );
}

interface AddUserModalProps {
  isOpen: boolean;
  onClose: () => void;
  onAdd: (user: Omit<User, "id">) => void;
}

function AddUserModal({ isOpen, onClose, onAdd }: AddUserModalProps) {
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<User["role"]>("Student");
  const [requirePasswordChange, setRequirePasswordChange] = useState(true);
  const [error, setError] = useState("");

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    if (password.length < 8) {
      setError("Temporary password must contain at least 8 characters.");
      return;
    }

    if (!email.includes("@")) {
      setError("Enter a valid email address.");
      return;
    }

    onAdd({
      fullName: fullName.trim(),
      email: email.trim(),
      phone: phone.trim(),
      role,
      status: "Active",
    });

    setFullName("");
    setEmail("");
    setPhone("");
    setPassword("");
    setRole("Student");
    setRequirePasswordChange(true);
  }

  return (
    <Modal title="Add New User" isOpen={isOpen} onClose={onClose} width="650px">
      <form onSubmit={handleSubmit}>
        <div className="user-form-grid">
          <FormField
            label="Full Name"
            name="fullName"
            placeholder="Enter full name"
            value={fullName}
            onChange={(event) => setFullName(event.target.value)}
            required
          />

          <FormField
            label="Email Address"
            name="email"
            type="email"
            placeholder="Enter email address"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            required
          />

          <FormField
            label="Phone Number"
            name="phone"
            type="tel"
            placeholder="Enter phone number"
            value={phone}
            onChange={(event) => setPhone(event.target.value)}
          />

          <FormField
            label="Temporary Password"
            name="password"
            type="password"
            placeholder="Enter temporary password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            minLength={8}
            required
          />

          <div className="form-field">
            <label htmlFor="user-role">User Role</label>

            <select
              id="user-role"
              value={role}
              onChange={(event) => setRole(event.target.value as User["role"])}
            >
              <option value="Admin">Admin</option>
              <option value="Instructor">Instructor</option>
              <option value="Student">Student</option>
            </select>
          </div>
        </div>

        <label className="form-checkbox">
          <input
            type="checkbox"
            checked={requirePasswordChange}
            onChange={(event) => setRequirePasswordChange(event.target.checked)}
          />
          Require password change on first login
        </label>

        {error && <p className="form-error">{error}</p>}

        <div className="modal-actions">
          <Button type="button" variant="secondary" onClick={onClose}>
            Cancel
          </Button>

          <Button type="submit">Create User</Button>
        </div>
      </form>
    </Modal>
  );
}
