import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { AlertCircle, BookOpen, CheckCircle2, Target } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import SkillBadge from '../components/SkillBadge';
import DashboardLayout from '../layouts/DashboardLayout';
import { extractApiError } from '../services/api';
import { getAnalysisById, getAnalysisHistory } from '../services/analysisService';

export default function SkillGapAnalysis() {
  const { analysisId } = useParams();
  const [historyList, setHistoryList] = useState([]);
  const [selectedId, setSelectedId] = useState(analysisId || '');
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function init() {
      try {
        const history = await getAnalysisHistory();
        setHistoryList(history);
        const targetId = analysisId || (history[0]?.analysis_id ? String(history[0].analysis_id) : '');
        setSelectedId(targetId);
        if (targetId) {
          const d = await getAnalysisById(targetId);
          setDetail(d);
        }
      } catch (err) {
        setError(extractApiError(err, 'Failed to load skill gap analysis.'));
      } finally {
        setLoading(false);
      }
    }
    init();
  }, [analysisId]);

  async function handleSelectChange(newId) {
    setSelectedId(newId);
    if (!newId) return;
    setLoading(true);
    setError('');
    try {
      const d = await getAnalysisById(newId);
      setDetail(d);
    } catch (err) {
      setError(extractApiError(err, 'Failed to load selected analysis.'));
    } finally {
      setLoading(false);
    }
  }

  const chartData = detail
    ? [
        { category: 'Required Skills', count: detail.required_skills.length },
        { category: 'Matched Required', count: detail.matched_skills.length },
        { category: 'Missing Required', count: detail.missing_skills.length },
        { category: 'Preferred Matched', count: detail.preferred_matched_skills.length },
        { category: 'Additional Skills', count: detail.additional_skills.length },
      ]
    : [];

  return (
    <DashboardLayout>
      <div className="page-header">
        <div>
          <h1 className="page-title">Skill Gap Analysis</h1>
          <p className="page-subtitle">
            Compare required job qualifications against candidate skills and inspect targeted learning topics.
          </p>
        </div>

        {historyList.length > 0 && (
          <div style={{ minWidth: '280px' }}>
            <select
              className="form-select"
              value={selectedId}
              onChange={(e) => handleSelectChange(e.target.value)}
              aria-label="Select analysis to inspect"
            >
              {historyList.map((item) => (
                <option key={item.id} value={item.analysis_id}>
                  #{item.analysis_id} — {item.job_title} ({item.resume_filename})
                </option>
              ))}
            </select>
          </div>
        )}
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
      ) : !detail ? (
        <div className="card" style={{ textAlign: 'center', padding: '48px' }}>
          <Target size={36} color="var(--purple-600)" style={{ marginBottom: '10px' }} />
          <h2 style={{ fontSize: '1.2rem', marginBottom: '8px' }}>No Analyses Found Yet</h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '18px' }}>
            Run a resume-to-job analysis first to generate a skill gap breakdown.
          </p>
          <Link to="/analyze" className="btn btn-primary">
            Analyze Resume
          </Link>
        </div>
      ) : (
        <>
          <div className="grid-2" style={{ marginBottom: '22px' }}>
            <div className="card">
              <h2 style={{ fontSize: '1.08rem', marginBottom: '14px' }}>Skill Coverage Comparison</h2>
              <div style={{ width: '100%', height: '250px' }}>
                <ResponsiveContainer>
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="category" tick={{ fontSize: 11 }} />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Bar dataKey="count" name="Skill Count" fill="#6d28d9" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card">
              <h2 style={{ fontSize: '1.08rem', marginBottom: '14px' }}>Job vs. Candidate Skill Summary</h2>
              <div style={{ marginBottom: '14px' }}>
                <div style={{ fontSize: '0.84rem', fontWeight: 700, marginBottom: '6px' }}>
                  Required Job Skills ({detail.required_skills.length})
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                  {detail.required_skills.map((s) => (
                    <SkillBadge
                      key={s}
                      skill={s}
                      variant={detail.matched_skills.includes(s) ? 'matched' : 'missing'}
                    />
                  ))}
                </div>
              </div>

              <div>
                <div style={{ fontSize: '0.84rem', fontWeight: 700, marginBottom: '6px' }}>
                  Available Candidate Skills ({detail.resume_skills.length})
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                  {detail.resume_skills.map((s) => (
                    <SkillBadge key={s} skill={s} variant="neutral" />
                  ))}
                </div>
              </div>
            </div>
          </div>

          <div className="grid-3" style={{ marginBottom: '22px' }}>
            <div className="card">
              <h3 style={{ fontSize: '1rem', marginBottom: '10px', color: 'var(--warning-text)' }}>
                Missing Required Skills ({detail.missing_skills.length})
              </h3>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                {detail.missing_skills.length ? (
                  detail.missing_skills.map((s) => <SkillBadge key={s} skill={s} variant="missing" />)
                ) : (
                  <span style={{ color: 'var(--success-text)', fontSize: '0.88rem' }}>None — full required coverage!</span>
                )}
              </div>
            </div>

            <div className="card">
              <h3 style={{ fontSize: '1rem', marginBottom: '10px', color: 'var(--navy-900)' }}>
                Preferred Skills ({detail.preferred_skills.length})
              </h3>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                {detail.preferred_skills.length ? (
                  detail.preferred_skills.map((s) => (
                    <SkillBadge
                      key={s}
                      skill={s}
                      variant={detail.preferred_matched_skills.includes(s) ? 'matched' : 'neutral'}
                    />
                  ))
                ) : (
                  <span style={{ color: 'var(--text-muted)', fontSize: '0.88rem' }}>No preferred skills listed.</span>
                )}
              </div>
            </div>

            <div className="card">
              <h3 style={{ fontSize: '1rem', marginBottom: '10px', color: 'var(--purple-700)' }}>
                Additional Candidate Skills ({detail.additional_skills.length})
              </h3>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                {detail.additional_skills.length ? (
                  detail.additional_skills.map((s) => <SkillBadge key={s} skill={s} variant="additional" />)
                ) : (
                  <span style={{ color: 'var(--text-muted)', fontSize: '0.88rem' }}>No additional skills detected.</span>
                )}
              </div>
            </div>
          </div>

          {/* Learning Topic Suggestions */}
          <div className="card">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
              <BookOpen size={19} color="var(--teal-600)" />
              <h2 style={{ fontSize: '1.1rem' }}>Recommended Learning Topics for Missing Technical Skills</h2>
            </div>
            {detail.learning_recommendations?.length ? (
              <div className="grid-2">
                {detail.learning_recommendations.map((rec) => (
                  <div
                    key={rec.skill}
                    style={{
                      padding: '14px',
                      borderRadius: '10px',
                      border: '1px solid var(--border-color)',
                      backgroundColor: 'var(--bg-page)',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                      <strong style={{ color: 'var(--navy-900)' }}>{rec.skill}</strong>
                      <span className="badge badge-purple">{rec.category}</span>
                    </div>
                    <ul style={{ paddingLeft: '18px', fontSize: '0.86rem', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '4px' }}>
                      {rec.recommended_topics.map((topic, idx) => (
                        <li key={idx}>{topic}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--success-text)' }}>
                <CheckCircle2 size={18} />
                <span>No missing required skills detected for this role.</span>
              </div>
            )}
          </div>
        </>
      )}
    </DashboardLayout>
  );
}
