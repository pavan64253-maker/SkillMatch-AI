import { useMemo, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowUpDown,
  FileSpreadsheet,
  Search,
  UploadCloud,
  Users,
} from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import { extractApiError } from '../services/api';
import { downloadAnalysesCsv, runBulkAnalysis } from '../services/analysisService';

export default function BulkMatching() {
  const fileInputRef = useRef(null);
  const [files, setFiles] = useState([]);
  const [jobTitle, setJobTitle] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [modelName, setModelName] = useState('Random Forest');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [bulkResult, setBulkResult] = useState(null);

  const [searchQuery, setSearchQuery] = useState('');
  const [predictionFilter, setPredictionFilter] = useState('all');
  const [sortAsc, setSortAsc] = useState(false);

  function handleFileChange(e) {
    const picked = Array.from(e.target.files || []);
    setFiles(picked);
    setError('');
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    if (!files.length) {
      setError('Please select one or more PDF/DOCX resumes.');
      return;
    }
    if (jobTitle.trim().length < 2 || jobDescription.trim().length < 20) {
      setError('Enter a valid job title and a job description of at least 20 characters.');
      return;
    }

    const formData = new FormData();
    files.forEach((f) => formData.append('files', f));
    formData.append('job_title', jobTitle.trim());
    formData.append('job_description', jobDescription.trim());
    formData.append('model_name', modelName);

    setSubmitting(true);
    try {
      const response = await runBulkAnalysis(formData);
      setBulkResult(response);
    } catch (err) {
      setError(extractApiError(err, 'Bulk matching failed.'));
    } finally {
      setSubmitting(false);
    }
  }

  const filteredResults = useMemo(() => {
    if (!bulkResult?.results) return [];
    const filtered = bulkResult.results.filter((row) => {
      if (predictionFilter !== 'all' && (row.model_prediction || '').toLowerCase() !== predictionFilter) {
        return false;
      }
      if (searchQuery.trim()) {
        const q = searchQuery.trim().toLowerCase();
        const hay = `${row.filename} ${row.candidate_name || ''} ${row.matched_skills.join(' ')}`.toLowerCase();
        return hay.includes(q);
      }
      return true;
    });
    return [...filtered].sort((a, b) => {
      const sA = a.compatibility_score ?? -1;
      const sB = b.compatibility_score ?? -1;
      return sortAsc ? sA - sB : sB - sA;
    });
  }, [bulkResult, predictionFilter, searchQuery, sortAsc]);

  async function handleExportCsv() {
    if (!bulkResult?.job_id) return;
    try {
      await downloadAnalysesCsv({ job_id: bulkResult.job_id });
    } catch (err) {
      setError(extractApiError(err, 'Failed to export CSV.'));
    }
  }

  return (
    <DashboardLayout>
      <div className="page-header">
        <div>
          <h1 className="page-title">Bulk Resume Matching &amp; Candidate Ranking</h1>
          <p className="page-subtitle">
            Upload multiple resumes to evaluate independently and rank candidates strictly on skills and ML compatibility.
          </p>
        </div>
      </div>

      {error && (
        <div className="alert alert-error">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="card" style={{ marginBottom: '24px' }} noValidate>
        <div className="grid-2">
          <div>
            <h2 style={{ fontSize: '1.08rem', marginBottom: '12px' }}>Upload Multiple Resumes</h2>
            <div
              className="dropzone"
              onClick={() => fileInputRef.current?.click()}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => e.key === 'Enter' && fileInputRef.current?.click()}
            >
              <UploadCloud size={32} color="var(--purple-600)" style={{ marginBottom: '8px' }} />
              <div style={{ fontWeight: 600 }}>Select multiple PDF or DOCX resumes</div>
              <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                Individual file errors will not stop the remaining resumes from processing
              </div>
              <input
                ref={fileInputRef}
                type="file"
                multiple
                accept=".pdf,.docx"
                style={{ display: 'none' }}
                onChange={handleFileChange}
              />
            </div>

            {files.length > 0 && (
              <div style={{ marginTop: '12px', fontSize: '0.86rem', color: 'var(--navy-900)' }}>
                <strong>{files.length} file(s) selected:</strong>{' '}
                {files.map((f) => f.name).join(', ')}
              </div>
            )}

            <div className="form-group" style={{ marginTop: '16px', marginBottom: 0 }}>
              <label htmlFor="bulk-model" className="form-label">ML Classifier</label>
              <select
                id="bulk-model"
                className="form-select"
                value={modelName}
                onChange={(e) => setModelName(e.target.value)}
              >
                <option value="Random Forest">Random Forest</option>
                <option value="Logistic Regression">Logistic Regression</option>
                <option value="Support Vector Machine">Support Vector Machine</option>
              </select>
            </div>
          </div>

          <div>
            <h2 style={{ fontSize: '1.08rem', marginBottom: '12px' }}>Target Job Description</h2>
            <div className="form-group">
              <label htmlFor="bulk-title" className="form-label">Job Title *</label>
              <input
                id="bulk-title"
                type="text"
                className="form-input"
                placeholder="e.g., Full Stack Python & React Engineer"
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
                required
              />
            </div>
            <div className="form-group">
              <label htmlFor="bulk-desc" className="form-label">Job Description *</label>
              <textarea
                id="bulk-desc"
                rows={5}
                className="form-textarea"
                placeholder="Paste required skills, preferred qualifications, and role responsibilities..."
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="btn btn-primary" disabled={submitting}>
              {submitting ? <span className="spinner" /> : <Users size={17} />}
              {submitting ? 'Processing & Ranking...' : 'Rank Candidates'}
            </button>
          </div>
        </div>
      </form>

      {bulkResult && (
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px', marginBottom: '16px' }}>
            <div>
              <h2 style={{ fontSize: '1.12rem' }}>Candidate Ranking — {bulkResult.job_title}</h2>
              <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
                Processed {bulkResult.processed_count} of {bulkResult.total_files} resumes
                {bulkResult.failed_count > 0 ? ` (${bulkResult.failed_count} failed independently)` : ''}
              </p>
            </div>

            <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', alignItems: 'center' }}>
              <div style={{ position: 'relative' }}>
                <Search size={15} style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                <input
                  type="text"
                  className="form-input"
                  placeholder="Search candidate..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  style={{ paddingLeft: '32px', width: '190px' }}
                />
              </div>

              <select
                className="form-select"
                value={predictionFilter}
                onChange={(e) => setPredictionFilter(e.target.value)}
                style={{ width: '160px' }}
              >
                <option value="all">All Predictions</option>
                <option value="strong match">Strong Match</option>
                <option value="moderate match">Moderate Match</option>
                <option value="low match">Low Match</option>
              </select>

              <button type="button" className="btn btn-outline btn-sm" onClick={() => setSortAsc((p) => !p)}>
                <ArrowUpDown size={14} />
                {sortAsc ? 'Lowest First' : 'Highest First'}
              </button>

              {bulkResult.processed_count > 0 && (
                <button type="button" className="btn btn-accent btn-sm" onClick={handleExportCsv}>
                  <FileSpreadsheet size={14} />
                  Export CSV
                </button>
              )}
            </div>
          </div>

          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Rank / ID</th>
                  <th>Candidate Name</th>
                  <th>Filename</th>
                  <th>Match Score</th>
                  <th>Matched Skills</th>
                  <th>Missing Skills</th>
                  <th>Prediction</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {filteredResults.map((row) => (
                  <tr key={`${row.rank}-${row.filename}`}>
                    <td>
                      <strong>#{row.rank}</strong>
                      {row.resume_id ? <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>CID-{row.resume_id}</div> : null}
                    </td>
                    <td>{row.candidate_name || '—'}</td>
                    <td>{row.filename}</td>
                    <td>
                      {row.compatibility_score !== null ? (
                        <strong>{row.compatibility_score.toFixed(1)}%</strong>
                      ) : (
                        <span style={{ color: 'var(--danger-text)', fontSize: '0.82rem' }}>{row.error}</span>
                      )}
                    </td>
                    <td>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                        {row.matched_skills.slice(0, 4).map((s) => (
                          <span key={s} className="badge badge-success">{s}</span>
                        ))}
                        {row.matched_skills.length > 4 && <span className="badge badge-neutral">+{row.matched_skills.length - 4}</span>}
                      </div>
                    </td>
                    <td>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                        {row.missing_skills.slice(0, 4).map((s) => (
                          <span key={s} className="badge badge-warning">{s}</span>
                        ))}
                        {row.missing_skills.length > 4 && <span className="badge badge-neutral">+{row.missing_skills.length - 4}</span>}
                      </div>
                    </td>
                    <td>
                      <span
                        className={
                          row.model_prediction === 'Strong Match'
                            ? 'badge badge-success'
                            : row.model_prediction === 'Moderate Match'
                            ? 'badge badge-warning'
                            : 'badge badge-danger'
                        }
                      >
                        {row.model_prediction}
                      </span>
                    </td>
                    <td>
                      {row.analysis_id ? (
                        <Link to={`/results/${row.analysis_id}`} className="btn btn-outline btn-sm">
                          View
                        </Link>
                      ) : (
                        <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>Failed</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
