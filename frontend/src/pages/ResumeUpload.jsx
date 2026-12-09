import { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  CheckCircle2,
  Cpu,
  FileText,
  Trash2,
  UploadCloud,
} from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import { extractApiError } from '../services/api';
import { runSingleAnalysis } from '../services/analysisService';
import { uploadResumeFile } from '../services/resumeService';

const ALLOWED_TYPES = [
  'application/pdf',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
];
const MAX_SIZE_BYTES = 5 * 1024 * 1024;

export default function ResumeUpload() {
  const navigate = useNavigate();
  const fileInputRef = useRef(null);

  const [selectedFile, setSelectedFile] = useState(null);
  const [fileStatus, setFileStatus] = useState('');
  const [jobTitle, setJobTitle] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [requiredSkillsRaw, setRequiredSkillsRaw] = useState('');
  const [preferredSkillsRaw, setPreferredSkillsRaw] = useState('');
  const [experienceReq, setExperienceReq] = useState('');
  const [modelName, setModelName] = useState('Random Forest');
  const [loadingStep, setLoadingStep] = useState('');
  const [error, setError] = useState('');

  function validateSelectedFile(file) {
    if (!file) return;
    const ext = file.name.toLowerCase().split('.').pop();
    if (!['pdf', 'docx'].includes(ext) && !ALLOWED_TYPES.includes(file.type)) {
      setSelectedFile(null);
      setFileStatus('Invalid file format. Please select a .pdf or .docx resume.');
      return;
    }
    if (file.size === 0) {
      setSelectedFile(null);
      setFileStatus('The selected file is empty.');
      return;
    }
    if (file.size > MAX_SIZE_BYTES) {
      setSelectedFile(null);
      setFileStatus('File exceeds the 5 MB upload limit.');
      return;
    }
    setSelectedFile(file);
    setFileStatus('Validated (Ready for NLP extraction)');
    setError('');
  }

  function handleDrop(e) {
    e.preventDefault();
    if (e.dataTransfer.files?.length) {
      validateSelectedFile(e.dataTransfer.files[0]);
    }
  }

  function parseSkillsList(raw) {
    const items = raw
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    return items.length ? items : null;
  }

  async function handleAnalyze(e) {
    e.preventDefault();
    setError('');

    if (!selectedFile) {
      setError('Please upload a PDF or DOCX resume file.');
      return;
    }
    if (jobTitle.trim().length < 2) {
      setError('Please enter a valid Job Title (at least 2 characters).');
      return;
    }
    if (jobDescription.trim().length < 20) {
      setError('Please paste a detailed Job Description (at least 20 characters).');
      return;
    }

    try {
      setLoadingStep('Uploading resume and extracting text with PyMuPDF / python-docx...');
      const uploadedResume = await uploadResumeFile(selectedFile);

      setLoadingStep('Running NLP, TF-IDF, Sentence-BERT, ML prediction, and SHAP explainability...');
      const result = await runSingleAnalysis({
        resume_id: uploadedResume.id,
        job_title: jobTitle.trim(),
        job_description: jobDescription.trim(),
        required_skills: parseSkillsList(requiredSkillsRaw),
        preferred_skills: parseSkillsList(preferredSkillsRaw),
        experience_requirement: experienceReq.trim() || null,
        model_name: modelName,
      });

      navigate(`/results/${result.id}`);
    } catch (err) {
      setError(extractApiError(err, 'Resume analysis failed. Please verify the file and inputs.'));
    } finally {
      setLoadingStep('');
    }
  }

  return (
    <DashboardLayout>
      <div className="page-header">
        <div>
          <h1 className="page-title">Single Resume Analysis</h1>
          <p className="page-subtitle">
            Upload a candidate resume (PDF or DOCX) and compare it against a target job description.
          </p>
        </div>
      </div>

      {error && (
        <div className="alert alert-error" role="alert">
          <AlertCircle size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
          <span>{error}</span>
        </div>
      )}

      {loadingStep && (
        <div className="alert alert-info" role="status">
          <div className="spinner-dark" style={{ width: '18px', height: '18px', borderWidth: '2px' }} />
          <span>{loadingStep}</span>
        </div>
      )}

      <form onSubmit={handleAnalyze} noValidate>
        <div className="grid-2" style={{ alignItems: 'start' }}>
          {/* Left: Resume Upload */}
          <div className="card">
            <h2 style={{ fontSize: '1.12rem', marginBottom: '14px' }}>1. Upload Candidate Resume</h2>
            <div
              className="dropzone"
              onClick={() => fileInputRef.current?.click()}
              onDragOver={(e) => e.preventDefault()}
              onDrop={handleDrop}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => e.key === 'Enter' && fileInputRef.current?.click()}
            >
              <UploadCloud size={36} color="var(--purple-600)" style={{ marginBottom: '10px' }} />
              <div style={{ fontWeight: 600, color: 'var(--navy-900)', marginBottom: '4px' }}>
                Click to select or drag &amp; drop a resume
              </div>
              <div style={{ fontSize: '0.84rem', color: 'var(--text-muted)' }}>
                Supported formats: PDF, DOCX (Max 5 MB)
              </div>
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.docx"
                style={{ display: 'none' }}
                onChange={(e) => validateSelectedFile(e.target.files?.[0])}
                aria-label="Upload resume file"
              />
            </div>

            {fileStatus && !selectedFile && (
              <div className="alert alert-error" style={{ marginTop: '14px', marginBottom: 0 }}>
                <AlertCircle size={17} />
                <span>{fileStatus}</span>
              </div>
            )}

            {selectedFile && (
              <div
                style={{
                  marginTop: '16px',
                  padding: '14px',
                  borderRadius: '10px',
                  border: '1px solid var(--success-border)',
                  backgroundColor: 'var(--success-bg)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: '10px',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', minWidth: 0 }}>
                  <FileText size={20} color="var(--success-text)" />
                  <div style={{ minWidth: 0 }}>
                    <div style={{ fontWeight: 600, fontSize: '0.9rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {selectedFile.name}
                    </div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--success-text)', display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <CheckCircle2 size={13} />
                      {(selectedFile.size / 1024).toFixed(1)} KB • {fileStatus}
                    </div>
                  </div>
                </div>
                <button
                  type="button"
                  className="btn btn-danger-outline btn-sm"
                  onClick={() => {
                    setSelectedFile(null);
                    setFileStatus('');
                    if (fileInputRef.current) fileInputRef.current.value = '';
                  }}
                >
                  <Trash2 size={14} />
                  Remove
                </button>
              </div>
            )}

            <div className="form-group" style={{ marginTop: '20px', marginBottom: 0 }}>
              <label htmlFor="ml-model-select" className="form-label">Supervised ML Model</label>
              <select
                id="ml-model-select"
                className="form-select"
                value={modelName}
                onChange={(e) => setModelName(e.target.value)}
              >
                <option value="Random Forest">Random Forest (Recommended)</option>
                <option value="Logistic Regression">Logistic Regression</option>
                <option value="Support Vector Machine">Support Vector Machine (SVM)</option>
              </select>
            </div>
          </div>

          {/* Right: Job Description */}
          <div className="card">
            <h2 style={{ fontSize: '1.12rem', marginBottom: '14px' }}>2. Enter Job Description</h2>

            <div className="form-group">
              <label htmlFor="job-title" className="form-label">Job Title *</label>
              <input
                id="job-title"
                type="text"
                className="form-input"
                placeholder="e.g., Machine Learning Engineer"
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="job-desc" className="form-label">Job Description *</label>
              <textarea
                id="job-desc"
                rows={6}
                className="form-textarea"
                placeholder="Paste the complete job description including required skills, preferred qualifications, and responsibilities..."
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="req-skills" className="form-label">
                Required Skills (Optional — auto-extracted if left blank)
              </label>
              <input
                id="req-skills"
                type="text"
                className="form-input"
                placeholder="Python, Scikit-learn, NLP, SQL, FastAPI"
                value={requiredSkillsRaw}
                onChange={(e) => setRequiredSkillsRaw(e.target.value)}
              />
            </div>

            <div className="grid-2">
              <div className="form-group">
                <label htmlFor="pref-skills" className="form-label">Preferred Skills (Optional)</label>
                <input
                  id="pref-skills"
                  type="text"
                  className="form-input"
                  placeholder="PyTorch, SHAP, React"
                  value={preferredSkillsRaw}
                  onChange={(e) => setPreferredSkillsRaw(e.target.value)}
                />
              </div>

              <div className="form-group">
                <label htmlFor="exp-req" className="form-label">Experience Requirement (Optional)</label>
                <input
                  id="exp-req"
                  type="text"
                  className="form-input"
                  placeholder="e.g., 3+ years"
                  value={experienceReq}
                  onChange={(e) => setExperienceReq(e.target.value)}
                />
              </div>
            </div>

            <button type="submit" className="btn btn-primary" style={{ width: '100%' }} disabled={Boolean(loadingStep)}>
              {loadingStep ? <span className="spinner" /> : <Cpu size={18} />}
              {loadingStep ? 'Analyzing...' : 'Analyze Resume'}
            </button>
          </div>
        </div>
      </form>
    </DashboardLayout>
  );
}
