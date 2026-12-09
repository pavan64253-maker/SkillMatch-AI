import { useEffect, useState } from 'react';
import { AlertCircle, Award, BarChart3, Info, Layers } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import DashboardLayout from '../layouts/DashboardLayout';
import { extractApiError } from '../services/api';
import { getMlComparison } from '../services/analysisService';

export default function ModelComparison() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function load() {
      try {
        const res = await getMlComparison();
        setData(res);
      } catch (err) {
        setError(extractApiError(err, 'Unable to load ML model evaluation results.'));
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const chartMetrics = (data?.models || []).map((m) => ({
    name: m.model_name,
    Accuracy: Number((m.accuracy * 100).toFixed(2)),
    Precision: Number((m.precision_score * 100).toFixed(2)),
    Recall: Number((m.recall_score * 100).toFixed(2)),
    'F1-Score': Number((m.f1_score * 100).toFixed(2)),
    'ROC-AUC': m.roc_auc ? Number((m.roc_auc * 100).toFixed(2)) : 0,
  }));

  const rfModel = data?.models?.find((m) => m.model_name === 'Random Forest') || data?.models?.[0];
  const featureImportance = rfModel?.feature_importance || [];

  return (
    <DashboardLayout>
      <div className="page-header">
        <div>
          <h1 className="page-title">Machine Learning Model Comparison</h1>
          <p className="page-subtitle">
            Held-out test evaluation for Logistic Regression, Random Forest, Support Vector Machine, K-Means, and SHAP.
          </p>
        </div>
        {data?.best_model && (
          <span className="badge badge-success" style={{ padding: '8px 14px', fontSize: '0.86rem' }}>
            <Award size={16} />
            Top Held-Out Model: {data.best_model}
          </span>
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
          <div className="alert alert-info" style={{ marginBottom: '22px' }}>
            <Info size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
            <div>
              <strong>Experiment Summary:</strong> {data.comparison_summary}{' '}
              <span style={{ color: 'var(--text-secondary)' }}>{data.synthetic_disclaimer}</span>
            </div>
          </div>

          {/* Metrics Table */}
          <div className="card" style={{ marginBottom: '22px' }}>
            <h2 style={{ fontSize: '1.1rem', marginBottom: '14px' }}>Evaluation Metrics Table (Held-Out Test Split)</h2>
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Model</th>
                    <th>Accuracy</th>
                    <th>Precision</th>
                    <th>Recall</th>
                    <th>F1-Score</th>
                    <th>ROC-AUC</th>
                    <th>Tuned Hyperparameters</th>
                  </tr>
                </thead>
                <tbody>
                  {data.models.map((m) => (
                    <tr key={m.model_name}>
                      <td>
                        <strong>{m.model_name}</strong>
                        {m.model_name === data.best_model && (
                          <span className="badge badge-teal" style={{ marginLeft: '8px' }}>Best</span>
                        )}
                      </td>
                      <td>{(m.accuracy * 100).toFixed(2)}%</td>
                      <td>{(m.precision_score * 100).toFixed(2)}%</td>
                      <td>{(m.recall_score * 100).toFixed(2)}%</td>
                      <td><strong>{(m.f1_score * 100).toFixed(2)}%</strong></td>
                      <td>{m.roc_auc !== null ? (m.roc_auc * 100).toFixed(2) + '%' : 'N/A'}</td>
                      <td style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                        {JSON.stringify(m.best_params)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Charts */}
          <div className="grid-2" style={{ marginBottom: '22px' }}>
            <div className="card">
              <h2 style={{ fontSize: '1.08rem', marginBottom: '14px' }}>Accuracy, Precision, Recall &amp; F1 Comparison (%)</h2>
              <div style={{ width: '100%', height: '290px' }}>
                <ResponsiveContainer>
                  <BarChart data={chartMetrics}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                    <YAxis domain={[0, 100]} />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="Accuracy" fill="#0f2942" />
                    <Bar dataKey="Precision" fill="#6d28d9" />
                    <Bar dataKey="Recall" fill="#0d9488" />
                    <Bar dataKey="F1-Score" fill="#f59e0b" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card">
              <h2 style={{ fontSize: '1.08rem', marginBottom: '14px' }}>
                Feature Importance ({rfModel?.model_name})
              </h2>
              <div style={{ width: '100%', height: '290px' }}>
                <ResponsiveContainer>
                  <BarChart data={featureImportance} layout="vertical" margin={{ left: 32 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis type="number" />
                    <YAxis type="category" dataKey="label" width={160} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="importance" name="Importance" fill="#0d9488" radius={[0, 6, 6, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Confusion Matrices */}
          <div className="card" style={{ marginBottom: '22px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
              <BarChart3 size={19} color="var(--navy-900)" />
              <h2 style={{ fontSize: '1.08rem' }}>Confusion Matrices (Held-Out Test Set)</h2>
            </div>
            <div className="grid-3">
              {data.models.map((m) => {
                const cm = m.confusion_matrix || [[0, 0], [0, 0]];
                return (
                  <div key={m.model_name} style={{ border: '1px solid var(--border-color)', borderRadius: '10px', padding: '14px' }}>
                    <h3 style={{ fontSize: '0.96rem', marginBottom: '10px' }}>{m.model_name}</h3>
                    <table className="data-table" style={{ fontSize: '0.82rem' }}>
                      <thead>
                        <tr>
                          <th>Actual \ Pred</th>
                          <th>Low (0)</th>
                          <th>Match (1)</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr>
                          <td><strong>Low (0)</strong></td>
                          <td style={{ backgroundColor: 'var(--success-bg)', fontWeight: 700 }}>{cm[0][0]}</td>
                          <td style={{ backgroundColor: 'var(--warning-bg)' }}>{cm[0][1]}</td>
                        </tr>
                        <tr>
                          <td><strong>Match (1)</strong></td>
                          <td style={{ backgroundColor: 'var(--warning-bg)' }}>{cm[1][0]}</td>
                          <td style={{ backgroundColor: 'var(--success-bg)', fontWeight: 700 }}>{cm[1][1]}</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                );
              })}
            </div>
          </div>

          {/* K-Means Clusters */}
          {data.kmeans_clusters?.length > 0 && (
            <div className="card" style={{ marginBottom: '22px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
                <Layers size={19} color="var(--teal-600)" />
                <h2 style={{ fontSize: '1.08rem' }}>K-Means Candidate Skill Profile Clusters</h2>
              </div>
              <div className="grid-2">
                {data.kmeans_clusters.map((cluster) => (
                  <div key={cluster.cluster_id} style={{ border: '1px solid var(--border-color)', borderRadius: '10px', padding: '14px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                      <strong>{cluster.label}</strong>
                      <span className="badge badge-purple">{cluster.candidate_count} profiles</span>
                    </div>
                    <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                      Top centroid terms: {cluster.top_terms.join(', ')}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Matplotlib / Seaborn Charts */}
          {data.charts?.length > 0 && (
            <div className="card">
              <h2 style={{ fontSize: '1.08rem', marginBottom: '14px' }}>
                Generated Matplotlib &amp; Seaborn Evaluation Plots
              </h2>
              <div className="grid-2">
                {data.charts.map((chart) => (
                  <div key={chart.filename} style={{ border: '1px solid var(--border-color)', borderRadius: '10px', padding: '12px' }}>
                    <div style={{ fontWeight: 600, fontSize: '0.9rem', marginBottom: '8px' }}>{chart.title}</div>
                    <img
                      src={chart.url}
                      alt={chart.title}
                      style={{ width: '100%', height: 'auto', borderRadius: '6px' }}
                    />
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </DashboardLayout>
  );
}
