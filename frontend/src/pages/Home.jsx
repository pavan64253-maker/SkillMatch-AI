import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BarChart3,
  BrainCircuit,
  Briefcase,
  CheckCircle2,
  Cpu,
  FileSearch,
  FileText,
  Layers,
  ListOrdered,
  Mail,
  Network,
  ShieldCheck,
  Sparkles,
  Target,
  Upload,
} from 'lucide-react';
import Navbar from '../components/Navbar';
import { useAuth } from '../context/AuthContext';

const VALUE_PILLARS = [
  { title: 'Intelligent Resume Analysis', icon: FileSearch },
  { title: 'ML-Powered Matching', icon: Cpu },
  { title: 'Skill Gap Identification', icon: Target },
  { title: 'Candidate Ranking', icon: ListOrdered },
];

const FEATURES = [
  {
    title: 'Resume Parsing',
    description: 'Extract clean text, candidate names, education, and work experience from PDF and DOCX resumes using PyMuPDF and python-docx.',
    icon: FileText,
    color: '#0f2942',
  },
  {
    title: 'Intelligent Skill Extraction',
    description: 'Recognize multi-word technical skills and aliases through NLP normalization and a categorized skill dictionary without false positives.',
    icon: Sparkles,
    color: '#6d28d9',
  },
  {
    title: 'Job Compatibility Analysis',
    description: 'Combine TF-IDF cosine similarity, Sentence-BERT semantic embeddings, and supervised ML models to evaluate compatibility.',
    icon: BrainCircuit,
    color: '#0d9488',
  },
  {
    title: 'Candidate Ranking',
    description: 'Process multiple candidate resumes independently against one job description and rank applicants transparently by skill and ML scores.',
    icon: ListOrdered,
    color: '#0f2942',
  },
  {
    title: 'Skill Gap Analysis',
    description: 'Pinpoint matched required skills, missing mandatory qualifications, additional skills, and targeted technical learning topics.',
    icon: Target,
    color: '#6d28d9',
  },
  {
    title: 'ML Model Comparison',
    description: 'Compare Logistic Regression, Random Forest, and Support Vector Machine models with held-out metrics, confusion matrices, and SHAP.',
    icon: BarChart3,
    color: '#0d9488',
  },
];

const WORKFLOW_STEPS = [
  { step: '01', title: 'Upload Resume', description: 'Upload PDF or DOCX candidate resumes securely with instant validation.', icon: Upload },
  { step: '02', title: 'Add Job Description', description: 'Paste a job description to extract required, preferred, and experience criteria.', icon: Briefcase },
  { step: '03', title: 'AI/ML Analysis', description: 'Run NLP preprocessing, TF-IDF, Sentence-BERT, K-Means, and trained ML classifiers.', icon: Cpu },
  { step: '04', title: 'View Matching Results', description: 'Inspect compatibility scores, skill gaps, SHAP explanations, and PDF/CSV reports.', icon: CheckCircle2 },
];

const TECHNOLOGIES = [
  {
    name: 'NLP',
    detail: 'NLTK & spaCy tokenization, stop-word filtering, and lemmatization preserving technical terms.',
    icon: FileSearch,
  },
  {
    name: 'TF-IDF',
    detail: 'Weighted n-gram term vectorization and cosine similarity for lexical overlap measurement.',
    icon: Layers,
  },
  {
    name: 'Machine Learning',
    detail: 'Logistic Regression, Random Forest, SVM, and K-Means clustering trained with scikit-learn.',
    icon: BarChart3,
  },
  {
    name: 'Sentence-BERT',
    detail: 'Pretrained all-MiniLM-L6-v2 embeddings capturing contextual semantic meaning beyond exact keywords.',
    icon: Network,
  },
  {
    name: 'Explainable AI',
    detail: 'SHAP feature attributions explaining positive and negative drivers behind every ML prediction.',
    icon: ShieldCheck,
  },
];

export default function Home() {
  const { isAuthenticated } = useAuth();
  const analyzeTarget = isAuthenticated ? '/analyze' : '/register';

  return (
    <div>
      <Navbar />

      {/* HERO SECTION */}
      <section id="home" className="hero-section">
        <div className="container hero-grid">
          <div>
            <span className="hero-eyebrow">
              <BrainCircuit size={15} />
              NLP + Machine Learning + Explainable AI
            </span>
            <h1 className="hero-title">
              Find the Right Talent with Intelligent Resume Matching
            </h1>
            <p className="hero-subtitle">
              Analyze resumes, discover skill compatibility, identify skill gaps, and make better
              recruitment decisions using Natural Language Processing and Machine Learning.
            </p>
            <div className="hero-cta">
              <Link to={analyzeTarget} className="btn btn-primary">
                Analyze Resume
                <ArrowRight size={17} />
              </Link>
              <a href="#features" className="btn btn-outline">
                Explore Features
              </a>
            </div>
          </div>

          {/* Clean CSS / Icon Hero Illustration */}
          <div className="hero-visual-panel" aria-label="Resume and job matching illustration">
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '14px' }}>
              <div className="card" style={{ padding: '14px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                  <FileText size={16} color="var(--navy-900)" />
                  <strong style={{ fontSize: '0.84rem' }}>Resume Preview</strong>
                </div>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', marginBottom: '8px' }}>
                  ML Engineer • Python, PyTorch, NLP, FastAPI, SQL
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                  <span className="badge badge-success">Python</span>
                  <span className="badge badge-success">NLP</span>
                  <span className="badge badge-success">FastAPI</span>
                </div>
              </div>

              <div className="card" style={{ padding: '14px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                  <Briefcase size={16} color="var(--purple-600)" />
                  <strong style={{ fontSize: '0.84rem' }}>Job Description</strong>
                </div>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', marginBottom: '8px' }}>
                  Required: Python, NLP, Scikit-learn, SQL, SHAP
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                  <span className="badge badge-purple">Scikit-learn</span>
                  <span className="badge badge-warning">SHAP Gap</span>
                </div>
              </div>
            </div>

            <div className="card" style={{ padding: '16px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                <span style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--navy-900)' }}>
                  Compatibility Evaluation Preview
                </span>
                <span className="badge badge-teal">Explainable ML</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '12px' }}>
                <div
                  style={{
                    width: '68px',
                    height: '68px',
                    borderRadius: '50%',
                    border: '6px solid var(--teal-600)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontWeight: 800,
                    fontSize: '0.95rem',
                    color: 'var(--navy-900)',
                    flexShrink: 0,
                  }}
                >
                  Score
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.78rem', marginBottom: '4px' }}>
                    <span>TF-IDF + Sentence-BERT</span>
                    <span style={{ fontWeight: 600, color: 'var(--teal-700)' }}>Semantic + Lexical</span>
                  </div>
                  <div style={{ height: '7px', backgroundColor: 'var(--bg-muted)', borderRadius: '999px', overflow: 'hidden', marginBottom: '8px' }}>
                    <div style={{ width: '78%', height: '100%', backgroundColor: 'var(--teal-600)' }} />
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.78rem', marginBottom: '4px' }}>
                    <span>Required Skill Coverage</span>
                    <span style={{ fontWeight: 600, color: 'var(--purple-700)' }}>SHAP Attributed</span>
                  </div>
                  <div style={{ height: '7px', backgroundColor: 'var(--bg-muted)', borderRadius: '999px', overflow: 'hidden' }}>
                    <div style={{ width: '82%', height: '100%', backgroundColor: 'var(--purple-600)' }} />
                  </div>
                </div>
              </div>
              <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                Real scores are computed dynamically from uploaded documents using trained scikit-learn models.
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* TRUST / VALUE SECTION */}
      <section style={{ padding: '32px 0', borderBottom: '1px solid var(--border-color)', backgroundColor: 'var(--bg-page)' }}>
        <div className="container grid-4">
          {VALUE_PILLARS.map(({ title, icon: Icon }) => (
            <div key={title} className="card" style={{ padding: '16px', display: 'flex', alignItems: 'center', gap: '12px' }}>
              <div
                style={{
                  width: '40px',
                  height: '40px',
                  borderRadius: '10px',
                  backgroundColor: 'var(--teal-50)',
                  color: 'var(--teal-700)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                }}
              >
                <Icon size={20} />
              </div>
              <span style={{ fontWeight: 700, fontSize: '0.92rem', color: 'var(--navy-900)' }}>{title}</span>
            </div>
          ))}
        </div>
      </section>

      {/* FEATURES SECTION */}
      <section id="features" className="section section-white">
        <div className="container">
          <div className="section-header">
            <h2>Core Capabilities Built for Transparent Hiring</h2>
            <p>
              Every evaluation combines structured document parsing, semantic NLP representations, and
              auditable supervised machine learning.
            </p>
          </div>
          <div className="grid-3">
            {FEATURES.map(({ title, description, icon: Icon, color }) => (
              <div key={title} className="card card-hover">
                <div
                  style={{
                    width: '44px',
                    height: '44px',
                    borderRadius: '10px',
                    backgroundColor: 'var(--bg-page)',
                    border: '1px solid var(--border-color)',
                    color,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    marginBottom: '16px',
                  }}
                >
                  <Icon size={22} />
                </div>
                <h3 style={{ fontSize: '1.1rem', marginBottom: '8px' }}>{title}</h3>
                <p style={{ fontSize: '0.92rem', color: 'var(--text-secondary)' }}>{description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* HOW IT WORKS SECTION */}
      <section id="how-it-works" className="section">
        <div className="container">
          <div className="section-header">
            <h2>How It Works</h2>
            <p>Four structured steps from raw resume files to explainable ML compatibility insights.</p>
          </div>
          <div className="grid-4">
            {WORKFLOW_STEPS.map(({ step, title, description, icon: Icon }) => (
              <div key={step} className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
                  <span className="badge badge-purple">Step {step}</span>
                  <Icon size={20} color="var(--teal-600)" />
                </div>
                <h3 style={{ fontSize: '1.05rem', marginBottom: '8px' }}>{title}</h3>
                <p style={{ fontSize: '0.88rem', color: 'var(--text-secondary)' }}>{description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ML TECHNOLOGY SECTION */}
      <section id="about" className="section section-white">
        <div className="container">
          <div className="section-header">
            <h2>Machine Learning &amp; NLP Technology Stack</h2>
            <p>
              Powered by verified open-source Python data science libraries, pretrained Sentence-BERT
              embeddings, and SHAP explainability.
            </p>
          </div>
          <div className="grid-3">
            {TECHNOLOGIES.map(({ name, detail, icon: Icon }) => (
              <div key={name} className="card">
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
                  <Icon size={20} color="var(--purple-600)" />
                  <h3 style={{ fontSize: '1.05rem' }}>{name}</h3>
                </div>
                <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>{detail}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA SECTION */}
      <section style={{ backgroundColor: 'var(--navy-900)', color: '#ffffff', padding: '56px 0', textAlign: 'center' }}>
        <div className="container">
          <h2 style={{ color: '#ffffff', fontSize: '2rem', marginBottom: '12px' }}>
            Make Every Resume Count
          </h2>
          <p style={{ color: '#cbd5e1', maxWidth: '560px', margin: '0 auto 24px' }}>
            Upload a candidate resume, compare it against job requirements, and inspect explainable ML
            scoring in seconds.
          </p>
          <Link to={analyzeTarget} className="btn btn-accent">
            Start Analyzing
            <ArrowRight size={17} />
          </Link>
        </div>
      </section>

      {/* FOOTER */}
      <footer id="contact" style={{ backgroundColor: '#ffffff', borderTop: '1px solid var(--border-color)', padding: '48px 0 28px' }}>
        <div className="container">
          <div className="grid-4" style={{ marginBottom: '32px' }}>
            <div>
              <div className="brand-logo" style={{ marginBottom: '10px' }}>
                <span className="brand-icon"><BrainCircuit size={18} /></span>
                <span>SkillMatch AI</span>
              </div>
              <p style={{ fontSize: '0.86rem', color: 'var(--text-secondary)' }}>
                Full-stack AI/ML recruitment assistance platform built with React, FastAPI, MySQL,
                scikit-learn, Sentence-BERT, K-Means, and SHAP.
              </p>
            </div>

            <div>
              <h4 style={{ fontSize: '0.92rem', marginBottom: '12px' }}>Quick Links</h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '0.86rem', color: 'var(--text-secondary)' }}>
                <a href="#home">Home</a>
                <a href="#features">Features</a>
                <a href="#how-it-works">How It Works</a>
                <Link to="/login">Login</Link>
                <Link to="/register">Register</Link>
              </div>
            </div>

            <div>
              <h4 style={{ fontSize: '0.92rem', marginBottom: '12px' }}>Features &amp; Stack</h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '0.86rem', color: 'var(--text-secondary)' }}>
                <span>PDF &amp; DOCX Extraction</span>
                <span>TF-IDF &amp; Sentence-BERT</span>
                <span>LR, Random Forest &amp; SVM</span>
                <span>SHAP Explainable AI</span>
                <span>MySQL &amp; FastAPI</span>
              </div>
            </div>

            <div>
              <h4 style={{ fontSize: '0.92rem', marginBottom: '12px' }}>Contact</h4>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.86rem', color: 'var(--text-secondary)', marginBottom: '8px' }}>
                <Mail size={15} />
                <span>contact@skillmatch-ai.local</span>
              </div>
              <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                Local development deployment on React + FastAPI + MySQL.
              </p>
            </div>
          </div>

          <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: '18px', textAlign: 'center', fontSize: '0.82rem', color: 'var(--text-muted)' }}>
            © {new Date().getFullYear()} SkillMatch AI. Built for transparent NLP &amp; Machine Learning resume evaluation.
          </div>
        </div>
      </footer>
    </div>
  );
}
