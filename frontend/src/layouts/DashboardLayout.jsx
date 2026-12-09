import { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import {
  BarChart3,
  BrainCircuit,
  FileSearch,
  History,
  Layers,
  LayoutDashboard,
  LogOut,
  Menu,
  Target,
  User,
  Users,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/analyze', label: 'Single Resume Analysis', icon: FileSearch },
  { to: '/bulk-matching', label: 'Bulk Candidate Ranking', icon: Users },
  { to: '/skill-gap', label: 'Skill Gap Analysis', icon: Target },
  { to: '/ml-comparison', label: 'ML Model Comparison', icon: BarChart3 },
  { to: '/history', label: 'Analysis History', icon: History },
  { to: '/profile', label: 'User Profile', icon: User },
];

export default function DashboardLayout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  function handleLogout() {
    logout();
    navigate('/login');
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? 'mobile-open' : ''}`}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Link to="/" className="sidebar-brand" style={{ flex: 1 }}>
            <BrainCircuit size={22} color="#14b8a6" />
            <span>SkillMatch AI</span>
          </Link>
          {sidebarOpen && (
            <button
              type="button"
              onClick={() => setSidebarOpen(false)}
              style={{
                background: 'none',
                border: 'none',
                color: '#ffffff',
                cursor: 'pointer',
                padding: '6px',
              }}
              aria-label="Close sidebar"
            >
              <X size={20} />
            </button>
          )}
        </div>

        <nav className="sidebar-nav" aria-label="Workspace navigation">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            >
              <Icon size={18} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div style={{ borderTop: '1px solid rgba(255,255,255,0.12)', paddingTop: '14px' }}>
          <div style={{ padding: '0 10px 12px', fontSize: '0.82rem', color: '#94a3b8' }}>
            <div style={{ color: '#ffffff', fontWeight: 600 }}>{user?.full_name}</div>
            <div style={{ textTransform: 'capitalize' }}>{user?.role} Account</div>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="sidebar-link"
            style={{ width: '100%', background: 'none', border: 'none', cursor: 'pointer', textAlign: 'left' }}
          >
            <LogOut size={18} />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      <div className="app-main">
        <header className="app-topbar">
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <button
              type="button"
              className="mobile-menu-btn"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open sidebar menu"
            >
              <Menu size={20} />
            </button>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-secondary)', fontSize: '0.88rem' }}>
              <Layers size={16} color="var(--purple-600)" />
              <span>NLP &amp; Machine Learning Recruitment Workspace</span>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <span className="badge badge-teal" style={{ textTransform: 'capitalize' }}>
              {user?.role || 'User'}
            </span>
            <Link to="/analyze" className="btn btn-primary btn-sm">
              Analyze Resume
            </Link>
          </div>
        </header>

        <main className="app-content">{children}</main>
      </div>
    </div>
  );
}
