import UserDirectory from "../../components/dashboard/UserDirectory";

export default function StudentManagement() {
  return (
    <UserDirectory
      role="STUDENT"
      title="Student Management"
      description="Manage student accounts and examination access."
      addLabel="Add Student"
      activityLabel="Exams Taken"
    />
  );
}
