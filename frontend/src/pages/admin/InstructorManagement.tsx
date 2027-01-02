import UserDirectory from "../../components/dashboard/UserDirectory";

export default function InstructorManagement() {
  return (
    <UserDirectory
      role="INSTRUCTOR"
      title="Instructor Management"
      description="Manage instructor accounts and teaching activity."
      addLabel="Add Instructor"
      activityLabel="Exams Created"
    />
  );
}
