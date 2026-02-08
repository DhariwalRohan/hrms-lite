import { useEffect, useState } from "react";
import { ToastContainer, toast } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";

function App() {
  const [employees, setEmployees] = useState([]);
  const [attendance, setAttendance] = useState([]);
  const [employeeId, setEmployeeId] = useState("");
  const [date, setDate] = useState("");
  const [status, setStatus] = useState("Present");
  const [dark, setDark] = useState(false);

  const API = "https://hrms-backend-mhke.onrender.com";

  const loadEmployees = async () => {
    const res = await fetch(`${API}/employees`);
    setEmployees(await res.json());
  };

  const loadAttendance = async () => {
    const res = await fetch(`${API}/attendance`);
    setAttendance(await res.json());
  };

  useEffect(() => {
    loadEmployees();
    loadAttendance();
  }, []);

  const toggleDark = () => {
    setDark(!dark);
    document.body.classList.toggle("dark");
  };

  const markAttendance = async (e) => {
    e.preventDefault();
    await fetch(`${API}/attendance`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ employee_id: employeeId, date, status })
    });
    toast.success("Attendance marked!");
    setEmployeeId("");
    setDate("");
    loadAttendance();
  };

  const deleteAttendance = async (id) => {
    await fetch(`${API}/attendance/${id}`, { method: "DELETE" });
    loadAttendance();
  };

  const deleteEmployee = async (id) => {
    if (!window.confirm("Delete employee?")) return;
    await fetch(`${API}/employees/${id}`, { method: "DELETE" });
    loadEmployees();
    loadAttendance();
  };

  return (
    <div className="container">
      <div className="navbar">
        <h2>HRMS Lite</h2>
        <button className="toggle-btn" onClick={toggleDark}>
          {dark ? "☀ Light" : "🌙 Dark"}
        </button>
      </div>

      <h3>Mark Attendance</h3>
      <form onSubmit={markAttendance}>
        <select value={employeeId} onChange={e => setEmployeeId(e.target.value)} required>
          <option value="">Select Employee</option>
          {employees.map(e => (
            <option key={e.id} value={e.id}>{e.full_name}</option>
          ))}
        </select>

        <input type="date" value={date} onChange={e => setDate(e.target.value)} required />

        <select value={status} onChange={e => setStatus(e.target.value)}>
          <option>Present</option>
          <option>Absent</option>
        </select>

        <button type="submit">Submit</button>
      </form>

      <h3>Attendance List</h3>
      <ul>
        {attendance.map(a => {
          const emp = employees.find(e => e.id === a.employee_id);
          return (
            <li key={a.id}>
              {emp ? emp.full_name : "Unknown"} — {a.date} — {a.status}
              <button onClick={() => deleteAttendance(a.id)}>Delete</button>
            </li>
          );
        })}
      </ul>

      <h3>Employees</h3>
      <ul>
        {employees.map(emp => (
          <li key={emp.id}>
            {emp.full_name}
            <button onClick={() => deleteEmployee(emp.id)}>Delete</button>
          </li>
        ))}
      </ul>

      <ToastContainer />
    </div>
  );
}

export default App;
