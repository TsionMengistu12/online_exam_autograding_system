import { useState } from "react";
import { X } from "lucide-react";
import Button from "../common/Button";
import { ValidationSummary } from "../common/UiStates";
import { registerStudent } from "../../services/users";
import "./user-form.css";

interface Props {
  open: boolean;
  role: "ADMIN" | "INSTRUCTOR" | "STUDENT" | "ALL";
  onClose: () => void;
  onSuccess: () => void;
}

export default function UserFormModal({
  open,
  role,
  onClose,
  onSuccess,
}: Props) {
  const [form, setForm] = useState({
    email: "",
    password: "",
    first_name: "",
    last_name: "",
    phone: "",
    student_id: "",
    requirePasswordChange: true,
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [validationErrors, setValidationErrors] = useState<string[]>([]);
  const [selectedRole, setSelectedRole] = useState<
    "ADMIN" | "INSTRUCTOR" | "STUDENT" | ""
  >(role === "ALL" ? "" : role);

  if (!open) return null;

  const update = (field: string, value: string | boolean) => {
    setForm((previous) => ({ ...previous, [field]: value }));
  };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    const issues:string[]=[];
    if(!form.email.trim())issues.push("Email address is required.");
    else if(!/^\S+@\S+\.\S+$/.test(form.email))issues.push("Enter a valid email address.");
    if(form.password.length<8)issues.push("Password must meet the minimum requirements (at least 8 characters).");
    if(!selectedRole)issues.push("Please select a user role.");
    setValidationErrors(issues);
    if(issues.length){
      return;
    }

    if (selectedRole !== "STUDENT") {
      setError(
        "The current backend registration endpoint only creates student accounts. An administrator-only user creation endpoint is needed for this role.",
      );
      return;
    }

    try {
      setLoading(true);

      await registerStudent({
        email: form.email,
        password: form.password,
        first_name: form.first_name,
        last_name: form.last_name,
      });

      onSuccess();
      onClose();

      setForm({
        email: "",
        password: "",
        first_name: "",
        last_name: "",
        phone: "",
        student_id: "",
        requirePasswordChange: true,
      });
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to create account.",
      );
    } finally {
      setLoading(false);
    }
  };

  const roleName = role.charAt(0) + role.slice(1).toLowerCase();

  return (
    <div className="modal-overlay" onMouseDown={onClose}>
      <div className="user-modal" onMouseDown={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div>
            <h2>Add New {roleName}</h2>
            <p>Create a new account and assign a platform role.</p>
          </div>
          <button className="modal-close" onClick={onClose}>
            <X size={21} />
          </button>
        </div>

        <form onSubmit={submit}>
          <div className="modal-body">
            <h3>ACCOUNT INFORMATION</h3>
            <ValidationSummary errors={validationErrors}/>
            <label>
              User Role *
              <select
                value={selectedRole}
                onChange={(e) =>
                  setSelectedRole(
                    e.target.value as "ADMIN" | "INSTRUCTOR" | "STUDENT",
                  )
                }
                disabled={role !== "ALL"}
              >
                <option value="">Select role</option>
                <option value="ADMIN">Admin</option>
                <option value="INSTRUCTOR">Instructor</option>
                <option value="STUDENT">Student</option>
              </select>
            </label>

            <div className="form-grid">
              <label>
                Email Address *
                <input
                  type="email"
                  required
                  value={form.email}
                  onChange={(e) => update("email", e.target.value)}
                  placeholder="Enter email address"
                />
              </label>

              <label>
                Temporary Password *
                <input
                  type="password"
                  required
                  minLength={8}
                  value={form.password}
                  onChange={(e) => update("password", e.target.value)}
                  placeholder="Minimum 8 characters"
                />
              </label>
            </div>

            <h3>PERSONAL INFORMATION</h3>

            <div className="form-grid">
              <label>
                First Name *
                <input
                  required
                  value={form.first_name}
                  onChange={(e) => update("first_name", e.target.value)}
                  placeholder="Enter first name"
                />
              </label>

              <label>
                Last Name *
                <input
                  required
                  value={form.last_name}
                  onChange={(e) => update("last_name", e.target.value)}
                  placeholder="Enter last name"
                />
              </label>
            </div>

            <div className="form-grid">
              <label>
                Phone Number
                <input
                  value={form.phone}
                  onChange={(e) => update("phone", e.target.value)}
                  placeholder="Enter phone number"
                />
              </label>

              {role === "STUDENT" && (
                <label>
                  Student ID
                  <input
                    value={form.student_id}
                    onChange={(e) => update("student_id", e.target.value)}
                    placeholder="Enter student ID"
                  />
                </label>
              )}
            </div>

            {role !== "ALL" && <><h3>ROLE ASSIGNMENT</h3><label>User Role<input value={roleName} disabled /></label></>}

            <label className="checkbox-field">
              <input
                type="checkbox"
                checked={form.requirePasswordChange}
                onChange={(e) =>
                  update("requirePasswordChange", e.target.checked)
                }
              />
              Require password change at first login
            </label>

            <p className="form-note">
              Phone number, student ID and first-login password requirements are
              not currently included in the confirmed registration API.
            </p>

            {error && <div className="form-error">{error}</div>}
          </div>

          <div className="modal-footer">
            <Button type="button" variant="outline" onClick={onClose}>
              Cancel
            </Button>
            <Button type="submit" loading={loading}>
              {role === "STUDENT" ? "Create Student" : `Create ${roleName}`}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
