import { useEffect, useMemo, useState } from "react";
import { Search, Plus, MoreVertical, Users } from "lucide-react";
import Card from "../common/Card";
import Badge from "../common/Badge";
import Button from "../common/Button";
import UserFormModal from "../forms/UserFormModal";
import Modal from "../common/Modal";
import { ErrorState, LoadingState, SuccessToast } from "../common/UiStates";
import { getUsers, setUserStatus, type PlatformUser } from "../../services/users";
import "./user-directory.css";

type Role = "ADMIN" | "INSTRUCTOR" | "STUDENT";

interface Props {
  role: Role | "ALL";
  title: string;
  description: string;
  addLabel: string;
  activityLabel: string;
}

export default function UserDirectory({
  role,
  title,
  description,
  addLabel,
  activityLabel,
}: Props) {
  const [users, setUsers] = useState<PlatformUser[]>([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("ALL");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [deactivateUser, setDeactivateUser] = useState<PlatformUser | null>(null);
  const [deactivateError, setDeactivateError] = useState("");
  const [deactivating,setDeactivating]=useState(false);
  const [success,setSuccess]=useState("");

  const pageSize = 10;

  const loadUsers = async () => {
    try {
      setLoading(true);
      setError("");
      const data = await getUsers();
      setUsers(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load users.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let cancelled = false;

    getUsers()
      .then((data) => {
        if (!cancelled) {
          setUsers(data);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof Error ? err.message : "Unable to load users.",
          );
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  const filteredUsers = useMemo(() => {
    return users.filter((user) => {
      const matchesRole = role === "ALL" || user.role === role;

      const matchesSearch = `${user.first_name} ${user.last_name} ${user.email}`
        .toLowerCase()
        .includes(search.toLowerCase());

      const matchesStatus = status === "ALL" ||
        (status === "ACTIVE" && user.is_active === true) ||
        (status === "INACTIVE" && user.is_active === false);

      return matchesRole && matchesSearch && matchesStatus;
    });
  }, [users, role, search, status]);

  const totalPages = Math.max(1, Math.ceil(filteredUsers.length / pageSize));

  const currentUsers = filteredUsers.slice(
    (page - 1) * pageSize,
    page * pageSize,
  );

  const activeCount = users.filter(
    (user) => (role === "ALL" || user.role === role) && user.is_active === true,
  ).length;

  const inactiveCount = users.filter(
    (user) => (role === "ALL" || user.role === role) && user.is_active === false,
  ).length;

  const formatRole = (value: string) =>
    value.charAt(0) + value.slice(1).toLowerCase();
  const created=()=>{setSuccess("User created successfully.");void loadUsers()};
  const confirmStatusChange=async()=>{if(!deactivateUser)return;const nextStatus=!deactivateUser.is_active;setDeactivating(true);setDeactivateError("");try{await setUserStatus(deactivateUser.id,nextStatus);setDeactivateUser(null);setSuccess(nextStatus?"User reactivated successfully.":"User deactivated successfully.");await loadUsers()}catch(e){setDeactivateError(e instanceof Error?e.message:"Unable to update account status.")}finally{setDeactivating(false)}};

  return (
    <div className="page-container">
      <div className="page-heading directory-heading">
        <div>
          <h1>{title}</h1>
          <p>{description}</p>
        </div>

        <Button onClick={() => setModalOpen(true)}>
          <Plus size={16} />
          {addLabel}
        </Button>
      </div>

      <div className="directory-stats">
        <Card>
          <span>Total Users</span>
          <strong>
            {users.filter((u) => role === "ALL" || u.role === role).length}
          </strong>
        </Card>

        <Card>
          <span>Active Users</span>
          <strong>{activeCount}</strong>
        </Card>

        <Card>
          <span>Inactive Users</span>
          <strong>{inactiveCount}</strong>
        </Card>
      </div>

      <Card className="directory-card">
        <h2 className="section-title">{title} Directory</h2>

        <div className="directory-filters">
          <div className="directory-search">
            <Search size={18} />
            <input
              placeholder={`Search ${title.toLowerCase()} by name or email`}
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
            />
          </div>

          <select
            value={status}
            onChange={(e) => {
              setStatus(e.target.value);
              setPage(1);
            }}
          >
            <option value="ALL">All Statuses</option>
            <option value="ACTIVE">Active</option>
            <option value="INACTIVE">Inactive</option>
          </select>
        </div>

        {loading ? (
          <LoadingState message="Please wait while we load the user directory." />
        ) : error ? (
          <ErrorState message={error} onRetry={loadUsers} />
        ) : (
          <>
            <div className="table-wrapper">
              <table className="user-table">
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Email</th>
                    {role === "ALL" && <th>Role</th>}
                    <th>{activityLabel}</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {currentUsers.map((user) => (
                    <tr key={user.id}>
                      <td>
                        <div className="directory-user">
                          <div className="directory-avatar">
                            {user.first_name?.charAt(0).toUpperCase()}
                          </div>
                          <strong>
                            {user.first_name} {user.last_name}
                          </strong>
                        </div>
                      </td>

                      <td>{user.email}</td>

                      {role === "ALL" && <td>{formatRole(user.role)}</td>}

                      <td>
                        <span className="unavailable-value">—</span>
                      </td>

                      <td>
                          <Badge status={user.is_active === true ? "success" : user.is_active === false ? "danger" : "warning"}>
                          {user.is_active === true ? "Active" : user.is_active === false ? "Inactive" : "Unknown"}
                        </Badge>
                      </td>

                      <td>
                        <button
                          className="table-action"
                          title="Account editing and status changes require additional backend endpoints"
                          onClick={() => { setDeactivateError(""); setDeactivateUser(user); }}
                        >
                          <MoreVertical size={19} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {currentUsers.length === 0 && (
              <div className="directory-empty">
                <Users size={30} />
                <p>No matching users found.</p>
              </div>
            )}

            <div className="directory-pagination">
              <span>
                Showing {filteredUsers.length ? (page - 1) * pageSize + 1 : 0}
                {"–"}
                {Math.min(page * pageSize, filteredUsers.length)} of{" "}
                {filteredUsers.length}
              </span>

              <div>
                <button
                  disabled={page === 1}
                  onClick={() => setPage((p) => p - 1)}
                >
                  Previous
                </button>

                <span>
                  {page} / {totalPages}
                </span>

                <button
                  disabled={page >= totalPages}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next
                </button>
              </div>
            </div>
          </>
        )}
      </Card>

      <UserFormModal
        open={modalOpen}
        role={role}
        onClose={() => setModalOpen(false)}
        onSuccess={created}
      />
      {success&&<SuccessToast message={success} onClose={()=>setSuccess("")}/>}
      <Modal title={deactivateUser?.is_active?"Deactivate User":"Reactivate User"} isOpen={Boolean(deactivateUser)} onClose={()=>setDeactivateUser(null)}>
        {deactivateUser&&<div className="deactivate-dialog"><p>Are you sure you want to {deactivateUser.is_active?"deactivate":"reactivate"} this account?</p><p><strong>User:</strong> {deactivateUser.first_name} {deactivateUser.last_name}</p><p><strong>Email:</strong> {deactivateUser.email}</p>{deactivateUser.is_active&&<p className="deactivate-warning">The user will no longer be able to access the platform.</p>}{deactivateError&&<div className="form-error">{deactivateError}</div>}<div className="modal-footer"><Button variant="outline" onClick={()=>setDeactivateUser(null)}>Cancel</Button><Button variant={deactivateUser.is_active?"danger":"primary"} loading={deactivating} onClick={()=>void confirmStatusChange()}>{deactivateUser.is_active?"Deactivate Account":"Reactivate Account"}</Button></div></div>}
      </Modal>
    </div>
  );
}
