import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  AlertCircle,
  ArrowRight,
  BarChart3,
  Briefcase,
  FileSearch,
  FileText,
  History,
  TrendingUp,
  Users,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import DashboardLayout from '../layouts/DashboardLayout';
import { extractApiError } from '../services/api';
import { getDashboardCharts, getDashboardSummary } from '../services/analysisService';

function predictionBadgeClass(prediction) {
  const low = (prediction || '').toLowerCase();
  if (low.includes('strong')) return 'badge badge-success';
  if (low.includes('moderate')) return 'badge badge-warning';
  return 'badge badge-danger';
}

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [charts, setCharts] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function loadDashboard() {
      try {
        const [summaryData, chartsData] = await Promise.all([
          getDashboardSummary(),
          getDashboardCharts(),
        ]);
        setSummary(summaryData);
        setCharts(chartsData);
      } catch (err) {
        setError(extractApiError(err, 'Unable to load dashboard metrics.'));
      } finally {
        setLoading(false);
      }
    }
    loadDashboard();
  }, []);

  return (
    <DashboardLayout>
      <div className="page-header">
        <div>
          <h1 className="page-title">Recruitment Analytics Dashboard</h1>
          <p className="page-subtitle">
            Live metrics computed from your uploaded resumes, job descriptions, and ML analyses.
          </p>
        </div>
        <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
          <Link to="/analyze" className="btn btn-primary">
            <FileSearch size={17} />
            Analyze Single Resume
          </Link>
          <Link to="/bulk-matching" className="btn btn-outline">
            <Users size={17} />
            Bulk Resume Matching
          </Link>
        </div>
      </div>

      {error && (
        <div className="alert alert-error">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <div className="card" style={{ display: 'flex', justifyContent: 'center', padding: '56px' }}>
          <div className="spinner-dark" />
        </div>
      ) : (
        <>
          {/* Stat Cards */}
          <div className="grid-4" style={{ marginBottom: '22px' }}>
            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                <span style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
                  Total Resumes Analyzed
                </span>
                <FileText size={19} color="var(--navy-900)" />
              </div>
              <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--navy-900)' }}>
                {summary?.total_resumes_analyzed ?? 0}
              </div>
            </div>

            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                <span style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
                  Job Descriptions
                </span>
                <Briefcase size={19} color="var(--purple-600)" />
              </div>
              <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--navy-900)' }}>
                {summary?.total_jobs_analyzed ?? 0}
              </div>
            </div>

            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                <span style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
                  Average Matching Score
                </span>
                <TrendingUp size={19} color="var(--teal-600)" />
              </div>
              <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--teal-700)' }}>
                {(summary?.average_matching_score ?? 0).toFixed(1)}%
              </div>
            </div>

            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                <span style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
                  Completed Analyses
                </span>
                <Activity size={19} color="var(--purple-600)" />
              </div>
              <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--navy-900)' }}>
                {summary?.total_analyses ?? 0}
              </div>
            </div>
          </div>

          {/* Quick Actions */}
          <div className="grid-4" style={{ marginBottom: '22px' }}>
            <Link to="/analyze" className="card card-hover" style={{ padding: '16px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <FileSearch size={18} color="var(--navy-900)" />
                <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>Analyze Single Resume</span>
              </div>
              <ArrowRight size={16} color="var(--text-muted)" />
            </Link>
            <Link to="/bulk-matching" className="card card-hover" style={{ padding: '16px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Users size={18} color="var(--purple-600)" />
                <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>Bulk Resume Matching</span>
              </div>
              <ArrowRight size={16} color="var(--text-muted)" />
            </Link>
            <Link to="/history" className="card card-hover" style={{ padding: '16px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <History size={18} color="var(--teal-600)" />
                <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>View Analysis History</span>
              </div>
              <ArrowRight size={16} color="var(--text-muted)" />
            </Link>
            <Link to="/ml-comparison" className="card card-hover" style={{ padding: '16px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <BarChart3 size={18} color="var(--navy-900)" />
                <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>Compare ML Models</span>
              </div>
              <ArrowRight size={16} color="var(--text-muted)" />
            </Link>
          </div>

          {/* Charts */}
          <div className="grid-2" style={{ marginBottom: '22px' }}>
            <div className="card">
              <h2 style={{ fontSize: '1.08rem', marginBottom: '16px' }}>Matching Score Distribution</h2>
              <div style={{ width: '100%', height: '250px' }}>
                <ResponsiveContainer>
                  <BarChart data={charts?.score_distribution || []}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="range" />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Bar dataKey="count" name="Analyses" fill="#0f2942" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card">
              <h2 style={{ fontSize: '1.08rem', marginBottom: '16px' }}>Top Required Skills Across Your Jobs</h2>
              {charts?.skill_demand?.length ? (
                <div style={{ width: '100%', height: '250px' }}>
                  <ResponsiveContainer>
                    <BarChart data={charts.skill_demand} layout="vertical" margin={{ left: 24 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis type="number" allowDecimals={false} />
                      <YAxis type="category" dataKey="skill" width={110} tick={{ fontSize: 12 }} />
                      <Tooltip />
                      <Bar dataKey="demand_count" name="Job Count" fill="#0d9488" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div style={{ padding: '48px 16px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.9rem' }}>
                  No job descriptions analyzed yet. Run your first resume analysis to see skill demand.
                </div>
              )}
            </div>
          </div>

          {/* Recent Analyses & Activities */}
          <div className="grid-2">
            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
                <h2 style={{ fontSize: '1.08rem' }}>Recent Analyses</h2>
                <Link to="/history" style={{ fontSize: '0.84rem', color: 'var(--purple-600)', fontWeight: 600 }}>
                  View all
                </Link>
              </div>
              {summary?.recent_analyses?.length ? (
                <div className="table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Resume</th>
                        <th>Job Title</th>
                        <th>Score</th>
                        <th>Prediction</th>
                      </tr>
                    </thead>
                    <tbody>
                      {summary.recent_analyses.map((item) => (
                        <tr key={item.id}>
                          <td>
                            <Link to={`/results/${item.id}`} style={{ fontWeight: 600, color: 'var(--navy-900)' }}>
                              {item.resume_filename}
                            </Link>
                          </td>
                          <td>{item.job_title}</td>
                          <td style={{ fontWeight: 700 }}>{item.compatibility_score.toFixed(1)}%</td>
                          <td>
                            <span className={predictionBadgeClass(item.model_prediction)}>
                              {item.model_prediction}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
                  No analyses yet. Click &ldquo;Analyze Single Resume&rdquo; to begin.
                </p>
              )}
            </div>

            <div className="card">
              <h2 style={{ fontSize: '1.08rem', marginBottom: '14px' }}>Recent Activities</h2>
              {summary?.recent_activities?.length ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  {summary.recent_activities.map((act) => (
                    <div
                      key={act.id}
                      style={{
                        padding: '10px 12px',
                        borderRadius: '8px',
                        backgroundColor: 'var(--bg-page)',
                        border: '1px solid var(--border-color)',
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '2px' }}>
                        <strong style={{ fontSize: '0.84rem', textTransform: 'capitalize' }}>
                          {act.action.replace(/_/g, ' ')}
                        </strong>
                        <span style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                          {act.created_at ? new Date(act.created_at).toLocaleString() : ''}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.84rem', color: 'var(--text-secondary)' }}>{act.details}</div>
                    </div>
                  ))}
                </div>
              ) : (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
                  Activity logs appear automatically as you upload resumes and run matching analyses.
                </p>
              )}
            </div>
          </div>
        </>
      )}
    </DashboardLayout>
  );
}
