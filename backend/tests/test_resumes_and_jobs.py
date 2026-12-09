"""Tests for PDF/DOCX resume upload, file validation, job creation, and ownership enforcement."""

import secrets

from tests.conftest import make_docx_bytes, make_pdf_bytes


def _register_and_get_headers(client, email: str, role: str = "candidate"):
    sample_secret = f"Test{secrets.token_hex(6)}9"
    res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Test User",
            "email": email,
            "password": sample_secret,
            "confirm_password": sample_secret,
            "role": role,
        },
    )
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_pdf_docx_upload_and_invalid_file_rejection(client):
    headers = _register_and_get_headers(client, "resumeuser@example.com")

    # Invalid file extension
    bad = client.post(
        "/api/resumes/upload",
        files={"file": ("malware.txt", b"plain text content", "text/plain")},
        headers=headers,
    )
    assert bad.status_code == 400

    # Spoofed PDF magic bytes
    spoof = client.post(
        "/api/resumes/upload",
        files={"file": ("fake.pdf", b"not really a pdf", "application/pdf")},
        headers=headers,
    )
    assert spoof.status_code == 400

    # Valid PDF upload
    pdf_bytes = make_pdf_bytes(
        "Rohan Patel\nMachine Learning Engineer\n4 years of experience in Python, FastAPI, Scikit-learn, NLP, MySQL."
    )
    pdf_res = client.post(
        "/api/resumes/upload",
        files={"file": ("rohan_resume.pdf", pdf_bytes, "application/pdf")},
        headers=headers,
    )
    assert pdf_res.status_code == 201
    pdf_data = pdf_res.json()
    assert "Python" in pdf_data["extracted_skills"]
    assert "FastAPI" in pdf_data["extracted_skills"]
    assert pdf_data["candidate_name"] == "Rohan Patel"

    # Valid DOCX upload
    docx_bytes = make_docx_bytes(
        "Maya Chen\nFrontend React Developer\n3 years of experience with React, TypeScript, HTML5, CSS3, Git."
    )
    docx_res = client.post(
        "/api/resumes/upload",
        files={
            "file": (
                "maya_resume.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        headers=headers,
    )
    assert docx_res.status_code == 201
    assert "React" in docx_res.json()["extracted_skills"]

    # Ownership check from another user
    other_headers = _register_and_get_headers(client, "intruder@example.com")
    forbidden = client.get(f"/api/resumes/{pdf_data['id']}", headers=other_headers)
    assert forbidden.status_code == 403


def test_job_creation_extracts_skills(client):
    headers = _register_and_get_headers(client, "jobcreator@example.com", role="recruiter")
    res = client.post(
        "/api/jobs/",
        json={
            "job_title": "Senior Python ML Engineer",
            "description": (
                "Required Skills: Python, Scikit-learn, NLP, SQL, PyTorch.\n"
                "Preferred Skills: FastAPI, SHAP, Sentence-BERT.\n"
                "Experience: 3+ years of production machine learning.\n"
                "Responsibilities:\n- Build NLP skill extraction services."
            ),
        },
        headers=headers,
    )
    assert res.status_code == 201
    data = res.json()
    assert "Python" in data["required_skills"]
    assert "SHAP" in data["preferred_skills"]
    assert data["min_experience_years"] == 3.0
