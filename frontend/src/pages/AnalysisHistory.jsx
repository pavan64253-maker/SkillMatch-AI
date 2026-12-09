import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertCircle, Eye, FileSpreadsheet, History, Search, Trash2 } from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import { extractApiError } from '../services/api';
import {
  deleteAnalysis,
  downloadAnalysesCsv,
  getAnalysisHistory,
} from '../services/analysisService';

export default function AnalysisHistory() {
  const [items, setItems] = useState([]);
  const [search, setSearch] = useState('');
  const [predictionFilter, setPredictionFilter] = useState('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  async function loadHistory(searchVal = search, filterVal = predictionFilter) {
    setLoading(true);
    setError('');
    try {
      const data = await getAnalysisHistory({
        search: searchVal || undefined,
        prediction_filter: filterVal !== 'all' ? filterVal : undefined,
      });
      setItems(data);
    } catch (err) {
      setError(extractApiError(err, 'Unable to load analysis history.'));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadHistory('', 'all');
  }, []);

  async function handleDelete(analysisId) {
    try {
      await deleteAnalysis(analysisId);
      setItems((prev) => prev.filter((item) => item.analysis_id !== analysisId));
    } catch (err) {
      setError(extractApiError(err, 'Failed to delete analysis record.'));
    }
  }

  async function handleExportAll() {
    try {
      await downloadAnalysesCsv();
    } catch (err) {
      setError(extractApiError(err, 'Failed to export CSV.'));
    }
  }

  return (
    <DashboardLayout>
      <div className="page-header">
        <div>
          <h1 className="page-title">Analysis History</h1>
          <p className="page-subtitle">Review, filter, export, or remove your previous resume matching analyses.</p>
        </div>
        {items.length > 0 && (
          <button type="button" className="btn btn-outline" onClick={handleExportAll}>
            <FileSpreadsheet size={16} />
            Export All CSV
          </button>
        )}
      </div>

      {error && (
        <div className="alert alert-error">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      <div className="card">
        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', marginBottom: '18px' }}>
          <div style={{ position: 'relative', flex: '1 1 240px' }}>
            <Search size={16} style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              type="text"
              className="form-input"
              placeholder="Search by job title or resume filename..."
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                loadHistory(e.target.value, predictionFilter);
              }}
              style={{ paddingLeft: '36px' }}
            />
          </div>

          <select
            className="form-select"
            value={predictionFilter}
            onChange={(e) => {
              setPredictionFilter(e.target.value);
              loadHistory(search, e.target.value);
            }}
            style={{ width: '190px' }}
          >
            <option value="all">All Match Tiers</option>
            <option value="strong match">Strong Match</option>
            <option value="moderate match">Moderate Match</option>
            <option value="low match">Low Match</option>
          </select>
        </div>

        {loading ? (
          <div style={{ display: 'flex', justifyContent: 'center', padding: '42px' }}>
            <div className="spinner-dark" />
          </div>
        ) : !items.length ? (
          <div style={{ textAlign: 'center', padding: '42px', color: 'var(--text-muted)' }}>
            <History size={34} style={{ marginBottom: '8px' }} />
            <p>No analysis records match your filters.</p>
          </div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Analysis ID</th>
                  <th>Date</th>
                  <th>Job Title</th>
                  <th>Resume Filename</th>
                  <th>Matching Score</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {items.map((row) => (
                  <tr key={row.id}>
                    <td><strong>#{row.analysis_id}</strong></td>
                    <td>{row.created_at ? new Date(row.created_at).toLocaleString() : '—'}</td>
                    <td>{row.job_title}</td>
                    <td>{row.resume_filename}</td>
                    <td>
                      <strong>{row.compatibility_score?.toFixed(1)}%</strong>{' '}
                      <span
                        className={
                          row.model_prediction === 'Strong Match'
                            ? 'badge badge-success'
                            : row.model_prediction === 'Moderate Match'
                            ? 'badge badge-warning'
                            : 'badge badge-danger'
                        }
                        style={{ marginLeft: '6px' }}
                      >
                        {row.model_prediction}
                      </span>
                    </td>
                    <td>
                      <span className="badge badge-teal" style={{ textTransform: 'capitalize' }}>
                        {row.status}
                      </span>
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: '8px' }}>
                        <Link to={`/results/${row.analysis_id}`} className="btn btn-outline btn-sm">
                          <Eye size={14} />
                          View
                        </Link>
                        <button
                          type="button"
                          className="btn btn-danger-outline btn-sm"
                          onClick={() => handleDelete(row.analysis_id)}
                          aria-label={`Delete analysis ${row.analysis_id}`}
                        >
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
