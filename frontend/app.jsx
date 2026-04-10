const { useState, useEffect, useMemo } = React;
const { 
  LineChart, Line, BarChart, Bar, XAxis, YAxis, 
  CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine 
} = Recharts;

// API Interceptor
const api = axios.create({ baseURL: '/api' });
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});
api.interceptors.response.use(res => res, err => {
  if (err.response?.status === 401) {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.reload();
  }
  return Promise.reject(err);
});

// Helper: Color based on risk level
const getRiskColor = (level) => {
  if (level === 'high') return '#ef4444'; // red-500
  if (level === 'medium') return '#f59e0b'; // amber-500
  return '#10b981'; // emerald-500
};

// --- Components ---

function Login({ onLogin }) {
  const [email, setEmail] = useState('admin@demo.com');
  const [password, setPassword] = useState('admin123');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const res = await api.post('/auth/login', { email, password });
      localStorage.setItem('token', res.data.access_token);
      localStorage.setItem('user', JSON.stringify({
        role: res.data.role, name: res.data.name, id: res.data.user_id
      }));
      onLogin(res.data.role);
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed');
    }
  };

  return (
    <div className="flex h-screen items-center justify-center bg-base">
      <div className="glass p-8 rounded-xl shadow-2xl w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-display font-bold text-white mb-2">AcademiQ</h1>
          <p className="text-gray-400">AI-Powered Risk Prediction</p>
        </div>
        {error && <div className="bg-red-500/20 text-red-300 p-3 rounded mb-4 text-sm">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-1">Email / Role</label>
            <select 
              value={email} 
              onChange={e => setEmail(e.target.value)}
              className="w-full bg-white/5 border border-white/10 rounded p-2 text-white focus:outline-none focus:border-blue-500"
            >
              <option value="admin@demo.com">Admin (admin@demo.com)</option>
              <option value="mentor@demo.com">Mentor (mentor@demo.com)</option>
              <option value="student@demo.com">Student (student@demo.com)</option>
            </select>
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-1">Password</label>
            <input 
              type="password" value={password} onChange={e => setPassword(e.target.value)}
              className="w-full bg-white/5 border border-white/10 rounded p-2 text-white focus:outline-none focus:border-blue-500"
            />
          </div>
          <button type="submit" className="w-full bg-blue-600 hover:bg-blue-500 text-white font-medium py-2 rounded transition-colors">
            Sign In
          </button>
        </form>
      </div>
    </div>
  );
}

// --- Admin ---
function AdminDashboard() {
  const [data, setData] = useState(null);
  
  useEffect(() => {
    api.get('/dashboard/admin').then(res => setData(res.data));
  }, []);

  if (!data) return <div className="p-8">Loading...</div>;

  const chartData = Object.keys(data.risk_by_dept).map(dept => ({
    name: dept.split(" ")[0], // short name
    Risk: data.risk_by_dept[dept]
  }));

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-display font-bold">System Status Overview</h2>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="glass p-5 rounded-lg border-t-4 border-[#10b981]">
          <div className="text-gray-400 text-sm">Total Students</div>
          <div className="text-3xl font-bold mt-1">{data.total_students}</div>
        </div>
        <div className="glass p-5 rounded-lg border-t-4 border-[#ef4444]">
          <div className="text-gray-400 text-sm">High Risk</div>
          <div className="text-3xl font-bold mt-1 text-[#ef4444]">{data.high_risk}</div>
        </div>
        <div className="glass p-5 rounded-lg border-t-4 border-[#f59e0b]">
          <div className="text-gray-400 text-sm">Medium Risk</div>
          <div className="text-3xl font-bold mt-1 text-[#f59e0b]">{data.medium_risk}</div>
        </div>
        <div className="glass p-5 rounded-lg border-t-4 border-blue-500">
          <div className="text-gray-400 text-sm">Model F1 Score</div>
          <div className="text-3xl font-bold mt-1 text-blue-400">{data.model_accuracy.f1}</div>
        </div>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass p-5 rounded-lg">
          <h3 className="text-lg font-bold mb-4 font-display">Average Risk By Department</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" />
                <XAxis dataKey="name" stroke="#a1a1aa" />
                <YAxis stroke="#a1a1aa" domain={[0, 100]} />
                <Tooltip contentStyle={{backgroundColor: '#1c1f2e', border:'none', borderRadius:'8px'}} cursor={{fill: '#ffffff05'}} />
                <Bar dataKey="Risk" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="glass p-5 rounded-lg">
          <h3 className="text-lg font-bold mb-4 font-display">Recent Activity</h3>
          <p className="text-gray-400">Total Interventions Logged: {data.total_interventions}</p>
          <p className="text-sm text-gray-500 mt-4 leading-relaxed">
            The machine learning ensemble (XGBoost + Random Forest) accuracy is currently <span className="text-white">{data.model_accuracy.xgb}%</span>. 
            The SHAP analysis engine is identifying "Attendance Drop" and "IA-II Score" as the top leading indicators of academic dropout risk.
          </p>
        </div>
      </div>
    </div>
  );
}

// --- Mentor ---
function MentorDashboard() {
  const [data, setData] = useState(null);
  
  useEffect(() => {
    api.get('/dashboard/mentor').then(res => setData(res.data));
  }, []);

  const handleAction = async (studentId, actionType) => {
    try {
      await api.post('/interventions/', { student_id: studentId, action_type: actionType });
      alert(`Action "${actionType}" logged successfully!`);
    } catch(e) {
      alert("Failed to log action.");
    }
  }

  if (!data) return <div className="p-8">Loading...</div>;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-display font-bold">My Assigned Students</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {data.students.map(s => (
          <div key={s.id} className="glass p-5 rounded-lg border border-white/5 relative overflow-hidden group">
            <div className="absolute top-0 left-0 w-1 h-full" style={{backgroundColor: getRiskColor(s.risk_level)}}></div>
            <div className="flex justify-between items-start mb-2">
              <h3 className="font-bold text-lg">{s.name}</h3>
              <div className="px-2 py-1 bg-white/5 rounded text-xs" style={{color: getRiskColor(s.risk_level)}}>
                {Math.round(s.latest_risk_score)}/100
              </div>
            </div>
            <div className="text-xs text-gray-400 mb-4">{s.roll_no} • {s.department} (Sem {s.semester})</div>
            
            <div className="text-sm bg-[#1c1f2e] p-3 rounded mb-4">
              {s.shap_sentence || "No risk explanation available."}
            </div>
            
            <div className="flex space-x-2 mt-auto">
              <button onClick={() => handleAction(s.id, '📅 Schedule Check-in')} className="flex-1 bg-white/5 hover:bg-white/10 p-2 rounded text-xs transition border border-white/10">
                Check-In
              </button>
              <button onClick={() => handleAction(s.id, '🚨 Flag for Counseling')} className="flex-1 bg-red-500/20 hover:bg-red-500/40 text-red-300 p-2 rounded text-xs transition border border-red-500/20">
                Flag Alert
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

// --- Student ---
function StudentDashboard() {
  const [data, setData] = useState(null);
  
  const fetchStudentData = () => {
    api.get('/dashboard/student').then(res => setData(res.data));
  };

  useEffect(() => {
    fetchStudentData();
  }, []);

  const toggleGoal = async (goal) => {
    await api.patch(`/goals/${goal.id}`, { completed: !goal.completed });
    fetchStudentData(); // Refresh to reflect completed status
  }

  if (!data) return <div className="p-8">Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center bg-gradient-to-r from-blue-900/40 to-purple-900/40 p-6 rounded-lg border border-white/10">
        <div>
          <h2 className="text-3xl font-display font-bold mb-1">Hello, {data.name.split(' ')[0]}</h2>
          <p className="text-gray-300">Welcome to your academic growth dashboard.</p>
        </div>
        <div className="text-right">
          <div className="text-sm text-gray-400">Current AI Trajectory</div>
          <div className="text-2xl font-bold flex items-center justify-end" style={{color: getRiskColor(data.risk_level)}}>
            {data.risk_level === 'high' ? 'Needs Attention' : (data.risk_level === 'medium' ? 'On Track' : 'Excelling')}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Trajectory Cart */}
        <div className="lg:col-span-2 glass p-5 rounded-lg">
          <h3 className="text-lg font-bold mb-4 font-display">Term Trajectory</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.risk_history}>
                <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" />
                <XAxis dataKey="week" stroke="#a1a1aa" tickFormatter={(val) => `Wk ${val}`} />
                <YAxis reversed stroke="#a1a1aa" domain={[0, 100]} />
                <Tooltip contentStyle={{backgroundColor: '#1c1f2e', border:'none', borderRadius:'8px'}} />
                <ReferenceLine y={40} stroke="#f59e0b" strokeDasharray="3 3" />
                <ReferenceLine y={70} stroke="#ef4444" strokeDasharray="3 3" />
                <Line type="monotone" dataKey="score" stroke="#8b5cf6" strokeWidth={3} dot={{r: 4}} />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div className="text-sm text-gray-500 text-center mt-2">
            Lower score means lower risk. Keep it up!
          </div>
        </div>

        {/* Goals */}
        <div className="glass p-5 rounded-lg flex flex-col">
          <h3 className="text-lg font-bold mb-4 font-display">Active Action Plan</h3>
          <div className="space-y-3 flex-1">
            {data.goals.map(g => (
              <div key={g.id} 
                   onClick={() => toggleGoal(g)}
                   className={`p-3 rounded-lg border cursor-pointer transition ${g.completed ? 'bg-green-500/10 border-green-500/30' : 'bg-white/5 border-white/10 hover:bg-white/10'}`}>
                <div className="flex items-center space-x-3">
                  <div className={`w-5 h-5 rounded flex items-center justify-center border ${g.completed ? 'bg-green-500 border-green-500' : 'border-gray-500'}`}>
                    {g.completed && <span className="text-white text-xs">✓</span>}
                  </div>
                  <div className={g.completed ? 'text-gray-400 line-through' : 'text-white'}>
                    {g.title}
                  </div>
                </div>
              </div>
            ))}
            {data.goals.length === 0 && <p className="text-gray-500 text-sm italic">Focus on regular studies, you're doing great!</p>}
          </div>
        </div>

      </div>

      <div className="glass p-5 rounded-lg">
         <h3 className="text-lg font-bold mb-4 font-display">AI Insight</h3>
         <p className="text-[#a5b4fc] text-lg leading-relaxed flex items-center space-x-2">
            <span>✨</span>
            <span>{data.shap_sentence || "Your performance parameters are stable."}</span>
         </p>
      </div>

    </div>
  );
}

// --- Main Layout ---
function App() {
  const [role, setRole] = useState(null);
  const [user, setUser] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    const userStr = localStorage.getItem('user');
    if (token && userStr) {
      const u = JSON.parse(userStr);
      setRole(u.role);
      setUser(u);
    }
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setRole(null);
    setUser(null);
  }

  if (!role) return <Login onLogin={r => window.location.reload()} />;

  let DashboardComponent;
  if (role === 'admin') DashboardComponent = AdminDashboard;
  else if (role === 'mentor') DashboardComponent = MentorDashboard;
  else DashboardComponent = StudentDashboard;

  return (
    <div className="flex min-h-screen">
      {/* Sidebar */}
      <div className="w-64 glass border-r-0 border-white/5 flex flex-col p-6 hidden md:flex">
        <h1 className="text-2xl font-display font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-500 mb-8">
          AcademiQ
        </h1>
        <nav className="flex-1 space-y-2">
          <a href="#" className="block px-4 py-3 rounded-lg bg-white/10 text-white font-medium">Dashboard</a>
          {role !== 'student' && <a href="#" className="block px-4 py-3 rounded-lg text-gray-400 hover:bg-white/5 transition">Students</a>}
          {role === 'mentor' && <a href="#" className="block px-4 py-3 rounded-lg text-gray-400 hover:bg-white/5 transition">Interventions</a>}
          {role === 'admin' && <a href="#" className="block px-4 py-3 rounded-lg text-gray-400 hover:bg-white/5 transition">Settings</a>}
        </nav>
        <div className="mt-auto pt-6 border-t border-white/10">
          <div className="flex items-center space-x-3 mb-4">
            <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-purple-500 to-blue-500 flex items-center justify-center text-white font-bold font-display uppercase">
              {user?.name.substring(0,2)}
            </div>
            <div>
              <div className="text-sm font-medium">{user?.name}</div>
              <div className="text-xs text-gray-400 uppercase">{role}</div>
            </div>
          </div>
          <button onClick={handleLogout} className="w-full py-2 bg-white/5 hover:bg-red-500/20 hover:text-red-300 rounded text-sm text-gray-400 transition">
            Sign Out
          </button>
        </div>
      </div>
      
      {/* Main Content */}
      <div className="flex-1 flex flex-col h-screen overflow-y-auto">
        {/* Mobile header placeholder */}
        <div className="md:hidden glass p-4 flex justify-between items-center border-b border-white/5">
          <h1 className="text-xl font-display font-bold">AcademiQ</h1>
          <button onClick={handleLogout} className="text-xs border px-2 py-1 rounded">Logout</button>
        </div>
        <main className="p-4 md:p-8 flex-1 max-w-7xl mx-auto w-full">
          <DashboardComponent />
        </main>
      </div>
    </div>
  );
}

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
