import { useEffect, useState } from 'react';
import { AlertCircle, Calendar, CheckCircle2, Mail, Save, Shield, User } from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import { useAuth } from '../context/AuthContext';
import { extractApiError } from '../services/api';
import { getUserProfile, updateUserProfile } from '../services/authService';

export default function Profile() {
  const { user, refreshUser } = useAuth();
  const [profile, setProfile] = useState(user);
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [role, setRole] = useState(user?.role || 'candidate');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    async function load() {
      try {
        const data = await getUserProfile();
        setProfile(data);
        setFullName(data.full_name);
        setRole(data.role);
        refreshUser(data);
      } catch (err) {
        setError(extractApiError(err, 'Failed to load profile.'));
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  async function handleSave(e) {
    e.preventDefault();
    setError('');
    setSuccess('');
    if (fullName.trim().length < 2) {
      setError('Full name must be at least 2 characters.');
      return;
    }
    setSaving(true);
    try {
      const updated = await updateUserProfile({
        full_name: fullName.trim(),
        role,
      });
      setProfile(updated);
      refreshUser(updated);
      setSuccess('Profile updated successfully.');
    } catch (err) {
      setError(extractApiError(err, 'Failed to update profile.'));
    } finally {
      setSaving(false);
    }
  }

  return (
    <DashboardLayout>
      <div className="page-header">
        <div>
          <h1 className="page-title">User Profile</h1>
          <p className="page-subtitle">Manage your account details and role preferences.</p>
        </div>
      </div>

      {loading ? (
        <div className="card" style={{ display: 'flex', justifyContent: 'center', padding: '48px' }}>
          <div className="spinner-dark" />
        </div>
      ) : (
        <div className="grid-2">
          <div className="card">
            <h2 style={{ fontSize: '1.15rem', marginBottom: '18px' }}>Account Summary</h2>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <User size={18} color="var(--navy-900)" />
                <div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Full Name</div>
                  <div style={{ fontWeight: 600 }}>{profile?.full_name}</div>
                </div>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Mail size={18} color="var(--purple-600)" />
                <div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Email Address</div>
                  <div style={{ fontWeight: 600 }}>{profile?.email}</div>
                </div>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Shield size={18} color="var(--teal-600)" />
                <div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Account Type</div>
                  <div style={{ fontWeight: 600, textTransform: 'capitalize' }}>{profile?.role}</div>
                </div>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Calendar size={18} color="var(--text-secondary)" />
                <div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Registration Date</div>
                  <div style={{ fontWeight: 600 }}>
                    {profile?.created_at ? new Date(profile.created_at).toLocaleDateString() : '—'}
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="card">
            <h2 style={{ fontSize: '1.15rem', marginBottom: '18px' }}>Update Profile</h2>
            {error && (
              <div className="alert alert-error">
                <AlertCircle size={18} />
                <span>{error}</span>
              </div>
            )}
            {success && (
              <div className="alert alert-success">
                <CheckCircle2 size={18} />
                <span>{success}</span>
              </div>
            )}

            <form onSubmit={handleSave}>
              <div className="form-group">
                <label htmlFor="profile-name" className="form-label">Full Name</label>
                <input
                  id="profile-name"
                  type="text"
                  className="form-input"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="profile-email" className="form-label">Email Address (Read-only)</label>
                <input
                  id="profile-email"
                  type="email"
                  className="form-input"
                  value={profile?.email || ''}
                  disabled
                />
              </div>

              <div className="form-group">
                <label htmlFor="profile-role" className="form-label">Account Type</label>
                <select
                  id="profile-role"
                  className="form-select"
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                >
                  <option value="candidate">Candidate</option>
                  <option value="recruiter">Recruiter</option>
                </select>
              </div>

              <button type="submit" className="btn btn-primary" disabled={saving}>
                {saving ? <span className="spinner" /> : <Save size={17} />}
                {saving ? 'Saving...' : 'Save Changes'}
              </button>
            </form>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
