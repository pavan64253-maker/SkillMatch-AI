-- SkillMatch AI - MySQL Database Initialization Script
-- Target: MySQL 8.0+ / 9.x

CREATE DATABASE IF NOT EXISTS resume_job_matcher
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE resume_job_matcher;

-- 1. Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('candidate', 'recruiter') NOT NULL DEFAULT 'candidate',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_users_email UNIQUE (email),
    INDEX idx_users_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Resumes table
CREATE TABLE IF NOT EXISTS resumes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    filename VARCHAR(255) NOT NULL,
    file_size_bytes INT NOT NULL DEFAULT 0,
    stored_path VARCHAR(512) NULL,
    candidate_name VARCHAR(150) NULL,
    extracted_text LONGTEXT NOT NULL,
    extracted_skills JSON NOT NULL,
    education JSON NULL,
    experience JSON NULL,
    experience_years DECIMAL(5,2) NULL,
    cluster_id INT NULL,
    cluster_label VARCHAR(120) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_resumes_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_resumes_user_created (user_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Jobs table
CREATE TABLE IF NOT EXISTS jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    job_title VARCHAR(200) NOT NULL,
    description LONGTEXT NOT NULL,
    required_skills JSON NOT NULL,
    preferred_skills JSON NOT NULL,
    experience_requirement VARCHAR(120) NULL,
    min_experience_years DECIMAL(5,2) NULL,
    responsibilities JSON NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_jobs_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_jobs_user_created (user_id, created_at),
    INDEX idx_jobs_title (job_title)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Analyses table
CREATE TABLE IF NOT EXISTS analyses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    resume_id INT NOT NULL,
    job_id INT NOT NULL,
    tfidf_score DECIMAL(6,4) NOT NULL,
    semantic_score DECIMAL(6,4) NOT NULL,
    skill_match_score DECIMAL(6,4) NOT NULL,
    compatibility_score DECIMAL(6,2) NOT NULL,
    model_prediction VARCHAR(60) NOT NULL,
    model_name VARCHAR(80) NOT NULL DEFAULT 'Random Forest',
    model_confidence DECIMAL(6,4) NULL,
    matched_skills JSON NOT NULL,
    missing_skills JSON NOT NULL,
    additional_skills JSON NOT NULL,
    preferred_matched_skills JSON NULL,
    preferred_missing_skills JSON NULL,
    explanation JSON NULL,
    experience_analysis JSON NULL,
    status VARCHAR(40) NOT NULL DEFAULT 'completed',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_analyses_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_analyses_resume FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE,
    CONSTRAINT fk_analyses_job FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    INDEX idx_analyses_user_created (user_id, created_at),
    INDEX idx_analyses_job_score (job_id, compatibility_score),
    INDEX idx_analyses_resume (resume_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. ML Model Results table
CREATE TABLE IF NOT EXISTS ml_model_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    accuracy DECIMAL(6,4) NOT NULL,
    precision_score DECIMAL(6,4) NOT NULL,
    recall_score DECIMAL(6,4) NOT NULL,
    f1_score DECIMAL(6,4) NOT NULL,
    roc_auc DECIMAL(6,4) NULL,
    confusion_matrix JSON NULL,
    feature_importance JSON NULL,
    best_params JSON NULL,
    dataset_note VARCHAR(255) NULL,
    trained_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ml_model_name (model_name),
    INDEX idx_ml_trained_at (trained_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Analysis History table
CREATE TABLE IF NOT EXISTS analysis_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    analysis_id INT NULL,
    action VARCHAR(80) NOT NULL,
    details VARCHAR(255) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_history_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_history_analysis FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE SET NULL,
    INDEX idx_history_user_created (user_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;