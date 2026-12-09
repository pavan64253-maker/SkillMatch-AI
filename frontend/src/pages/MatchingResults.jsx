import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  AlertCircle,
  BrainCircuit,
  Briefcase,
  Download,
  FileSpreadsheet,
  Info,
  Layers,
  Target,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import SkillBadge from '../components/SkillBadge';
import DashboardLayout from '../layouts/DashboardLayout';
import { extractApiError } from '../services/api';
import {
  downloadAnalysesCsv,
  downloadAnalysisPdf,
  getAnalysisById,
} from '../services/analysisService';

export default function MatchingResults() {
  const { analysisId } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const res = await getAnalysisById(analysisId);
        setData(res);
      } catch (err) {
        setError(extractApiError(err, 'Failed to load analysis results.'));
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [analysisId]);

  async function handleExportPdf() {
    setExporting(true);
    try {
      await downloadAnalysisPdf(analysisId);
    } catch (err) {
      setError(extractApiError(err, 'Failed to export PDF report.'));
    } finally {
      setExporting(false);
    }
  }

  async function handleExportCsv() {
    setExporting(true);
    try {
      await downloadAnalysesCsv({ analysis_id: analysisId });
    } catch (err) {
      setError(extractApiError(err, 'Failed to export CSV report.'));
    } finally {
      setExporting(false);
    }
  }

  const shapContribs = data?.explanation?.shap?.feature_contributions || [];
  const allModels = data?.explanation?.all_model_predictions || {};
  const scoreFormula = data?.explanation?.score_formula;

  return (
    <DashboardLayout>
      <div className="page-header">
        <div>
          <h1 className="page-title">Matching Results #{analysisId}</h1>
          <p className="page-subtitle">
            {data ? `${data.resume_filename} evaluated against ${data.job_title}` : 'Detailed NLP & ML analysis report'}
          </p>
        </div>
        {data && (
          <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
            <Link to={`/skill-gap/${data.id}`} className="btn btn-outline">
              <Target size={16} />
              Skill Gap Details
            </Link>
            <button type="button" className="btn btn-outline" onClick={handleExportCsv} disabled={exporting}>
              <FileSpreadsheet size={16} />
              Export CSV
            </button>
            <button type="button" className="btn btn-primary" onClick={handleExportPdf} disabled={exporting}>
              <Download size={16} />
              Download PDF
            </button>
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
      ) : data && (
        <>
          {/* A. Overall Match Score */}
          <div className="grid-4" style={{ marginBottom: '22px' }}>
            <div className="card" style={{ borderTop: '4px solid var(--teal-600)' }}>
              <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
                Overall Compatibility Score
              </div>
              <div style={{ fontSize: '2.1rem', fontWeight: 800, color: 'var(--navy-900)', margin: '6px 0' }}>
                {data.compatibility_score.toFixed(1)}%
              </div>
              <span
                className={
                  data.model_prediction === 'Strong Match'
                    ? 'badge badge-success'
                    : data.model_prediction === 'Moderate Match'
                    ? 'badge badge-warning'
                    : 'badge badge-danger'
                }
              >
                {data.model_prediction}
              </span>
            </div>

            <div className="card" style={{ borderTop: '4px solid var(--purple-600)' }}>
              <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
                Supervised ML Confidence ({data.model_name})
              </div>
              <div style={{ fontSize: '2.1rem', fontWeight: 800, color: 'var(--purple-700)', margin: '6px 0' }}>
                {((data.model_confidence ?? 0) * 100).toFixed(1)}%
              </div>
              <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                Predicted compatibility probability
              </div>
            </div>

            <div className="card" style={{ borderTop: '4px solid var(--navy-900)' }}>
              <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
                Required Skill Match Ratio
              </div>
              <div style={{ fontSize: '2.1rem', fontWeight: 800, color: 'var(--navy-900)', margin: '6px 0' }}>
                {(data.skill_match_score * 100).toFixed(1)}%
              </div>
              <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                {data.matched_skills.length} matched of {data.required_skills.length} required skills
              </div>
            </div>

            <div className="card" style={{ borderTop: '4px solid #475569' }}>
              <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
                Text Similarity (TF-IDF / SBERT)
              </div>
              <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--navy-900)', margin: '8px 0 4px' }}>
                {(data.tfidf_score * 100).toFixed(1)}% / {(data.semantic_score * 100).toFixed(1)}%
              </div>
              <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                Cosine similarity (not a hiring probability)
              </div>
            </div>
          </div>

          {scoreFormula && (
            <div className="alert alert-info" style={{ marginBottom: '22px' }}>
              <Info size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
              <div>
                <strong>How scores are calculated:</strong> {scoreFormula.description}{' '}
                TF-IDF cosine similarity ({data.tfidf_score}) and Sentence-BERT cosine similarity ({data.semantic_score}) measure document similarity rather than probability.
              </div>
            </div>
          )}

          {/* B, C, D: Matched, Missing, Additional Skills */}
          <div className="grid-3" style={{ marginBottom: '22px' }}>
            <div className="card">
              <h2 style={{ fontSize: '1.05rem', marginBottom: '12px', color: 'var(--success-text)' }}>
                Matched Required Skills ({data.matched_skills.length})
              </h2>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                {data.matched_skills.length ? (
                  data.matched_skills.map((s) => <SkillBadge key={s} skill={s} variant="matched" />)
                ) : (
                  <span style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>No required skills matched.</span>
                )}
              </div>
            </div>

            <div className="card">
              <h2 style={{ fontSize: '1.05rem', marginBottom: '12px', color: 'var(--warning-text)' }}>
                Missing Required Skills ({data.missing_skills.length})
              </h2>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                {data.missing_skills.length ? (
                  data.missing_skills.map((s) => <SkillBadge key={s} skill={s} variant="missing" />)
                ) : (
                  <span style={{ fontSize: '0.88rem', color: 'var(--success-text)' }}>All required skills matched!</span>
                )}
              </div>
            </div>

            <div className="card">
              <h2 style={{ fontSize: '1.05rem', marginBottom: '12px', color: 'var(--purple-700)' }}>
                Additional Resume Skills ({data.additional_skills.length})
              </h2>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                {data.additional_skills.length ? (
                  data.additional_skills.map((s) => <SkillBadge key={s} skill={s} variant="additional" />)
                ) : (
                  <span style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>No additional skills detected.</span>
                )}
              </div>
            </div>
          </div>

          {/* E & F: Experience Analysis & Model Comparison */}
          <div className="grid-2" style={{ marginBottom: '22px' }}>
            <div className="card">
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                <Briefcase size={18} color="var(--navy-900)" />
                <h2 style={{ fontSize: '1.08rem' }}>Experience &amp; Cluster Profile</h2>
              </div>
              <p style={{ fontSize: '0.92rem', color: 'var(--text-secondary)', marginBottom: '12px' }}>
                {data.experience_analysis?.summary || 'No reliable experience duration detected in resume.'}
              </p>
              {data.candidate_name && (
                <div style={{ fontSize: '0.88rem', marginBottom: '8px' }}>
                  <strong>Extracted Candidate Name:</strong> {data.candidate_name}
                </div>
              )}
              {data.cluster_info && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '10px' }}>
                  <Layers size={16} color="var(--teal-600)" />
                  <span style={{ fontSize: '0.88rem' }}>
                    <strong>K-Means Profile Cluster:</strong>{' '}
                    <span className="badge badge-teal">{data.cluster_info.cluster_label}</span>
                  </span>
                </div>
              )}
            </div>

            <div className="card">
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                <BrainCircuit size={18} color="var(--purple-600)" />
                <h2 style={{ fontSize: '1.08rem' }}>Model Breakdown</h2>
              </div>
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Method / Model</th>
                      <th>Output</th>
                      <th>Details</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>TF-IDF Cosine Similarity</td>
                      <td><strong>{(data.tfidf_score * 100).toFixed(1)}%</strong></td>
                      <td>Lexical keyword overlap</td>
                    </tr>
                    <tr>
                      <td>Sentence-BERT (all-MiniLM-L6-v2)</td>
                      <td><strong>{(data.semantic_score * 100).toFixed(1)}%</strong></td>
                      <td>Pretrained semantic cosine</td>
                    </tr>
                    {Object.entries(allModels).map(([mName, mInfo]) => (
                      <tr key={mName}>
                        <td>{mName}</td>
                        <td><strong>{(mInfo.probability * 100).toFixed(1)}%</strong></td>
                        <td>{mInfo.label}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* G: SHAP Explainability */}
          <div className="card">
            <h2 style={{ fontSize: '1.12rem', marginBottom: '8px' }}>
              Explainable AI (SHAP Feature Attribution)
            </h2>
            <p style={{ fontSize: '0.86rem', color: 'var(--text-secondary)', marginBottom: '16px' }}>
              {data.explanation?.shap?.scope_disclaimer}
            </p>

            <div className="grid-2" style={{ alignItems: 'center' }}>
              <div style={{ width: '100%', height: '280px' }}>
                <ResponsiveContainer>
                  <BarChart data={shapContribs} layout="vertical" margin={{ left: 30, right: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis type="number" />
                    <YAxis type="category" dataKey="label" width={155} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <ReferenceLine x={0} stroke="#64748b" />
                    <Bar dataKey="shap_value" name="SHAP Impact" radius={[4, 4, 4, 4]}>
                      {shapContribs.map((entry) => (
                        <Cell
                          key={entry.feature}
                          fill={entry.shap_value >= 0 ? '#0d9488' : '#dc2626'}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div>
                <h3 style={{ fontSize: '1rem', marginBottom: '10px' }}>Key Explanation Drivers</h3>
                <ul style={{ paddingLeft: '18px', display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                  {(data.explanation?.shap?.summary_reasons || []).map((reason, idx) => (
                    <li key={idx}>{reason}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        </>
      )}
    </DashboardLayout>
  );
}
