import { useState } from 'react';
import { Link } from 'react-router-dom';
import { BrainCircuit, Menu, X } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const { isAuthenticated } = useAuth();

  return (
    <header className="navbar">
      <div className="container navbar-inner">
        <Link to="/" className="brand-logo">
          <span className="brand-icon">
            <BrainCircuit size={20} />
          </span>
          <span>SkillMatch AI</span>
        </Link>

        <nav className="nav-links" aria-label="Primary navigation">
          <a href="#home" className="nav-link">Home</a>
          <a href="#features" className="nav-link">Features</a>
          <a href="#how-it-works" className="nav-link">How It Works</a>
          <a href="#about" className="nav-link">About</a>
          <a href="#contact" className="nav-link">Contact</a>
        </nav>

        <div className="nav-actions">
          {isAuthenticated ? (
            <Link to="/dashboard" className="btn btn-primary">
              Go to Dashboard
            </Link>
          ) : (
            <>
              <Link to="/login" className="btn btn-outline">
                Login
              </Link>
              <Link to="/register" className="btn btn-primary">
                Get Started
              </Link>
            </>
          )}
        </div>

        <button
          type="button"
          className="mobile-menu-btn"
          aria-label="Toggle navigation menu"
          onClick={() => setMobileOpen((prev) => !prev)}
        >
          {mobileOpen ? <X size={22} /> : <Menu size={22} />}
        </button>
      </div>

      {mobileOpen && (
        <div
          style={{
            borderTop: '1px solid var(--border-color)',
            backgroundColor: '#ffffff',
            padding: '16px 24px',
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
          }}
        >
          <a href="#home" className="nav-link" onClick={() => setMobileOpen(false)}>Home</a>
          <a href="#features" className="nav-link" onClick={() => setMobileOpen(false)}>Features</a>
          <a href="#how-it-works" className="nav-link" onClick={() => setMobileOpen(false)}>How It Works</a>
          <a href="#about" className="nav-link" onClick={() => setMobileOpen(false)}>About</a>
          <a href="#contact" className="nav-link" onClick={() => setMobileOpen(false)}>Contact</a>
          <div style={{ display: 'flex', gap: '10px', marginTop: '6px' }}>
            {isAuthenticated ? (
              <Link to="/dashboard" className="btn btn-primary" style={{ flex: 1 }}>
                Dashboard
              </Link>
            ) : (
              <>
                <Link to="/login" className="btn btn-outline" style={{ flex: 1 }}>
                  Login
                </Link>
                <Link to="/register" className="btn btn-primary" style={{ flex: 1 }}>
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      )}
    </header>
  );
}
