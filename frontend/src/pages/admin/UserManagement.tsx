import UserDirectory from "../../components/dashboard/UserDirectory";

export default function UserManagement() {
  return (
    <UserDirectory
      role="ALL"
      title="User Management"
      description="Manage administrator, instructor and student accounts."
      addLabel="Add New User"
      activityLabel="Activity"
    />
  );
}
