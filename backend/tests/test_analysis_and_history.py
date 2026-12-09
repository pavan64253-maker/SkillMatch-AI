"""End-to-end integration tests for single matching, bulk ranking, history, dashboard, and report exports."""

import secrets

from tests.conftest import make_docx_bytes, make_pdf_bytes


def _auth_headers(client, email: str):
    sample_secret = f"Test{secrets.token_hex(6)}9"
    res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Integration Tester",
            "email": email,
            "password": sample_secret,
            "confirm_password": sample_secret,
            "role": "recruiter",
        },
    )
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_full_matching_bulk_history_and_export_flow(client):
    headers = _auth_headers(client, "e2e@example.com")

    # 1. Upload resume
    pdf_bytes = make_pdf_bytes(
        "Priya Sharma\nMachine Learning Engineer\n"
        "4 years of experience in Python, Machine Learning, NLP, Scikit-learn, PyTorch, FastAPI, MySQL, Git.\n"
        "Education: M.Tech in Artificial Intelligence"
    )
    res_up = client.post(
        "/api/resumes/upload",
        files={"file": ("priya.pdf", pdf_bytes, "application/pdf")},
        headers=headers,
    )
    assert res_up.status_code == 201
    resume_id = res_up.json()["id"]

    # 2. Single matching analysis
    single = client.post(
        "/api/analysis/single",
        json={
            "resume_id": resume_id,
            "job_title": "NLP & Machine Learning Engineer",
            "job_description": (
                "Required Skills: Python, Machine Learning, NLP, Scikit-learn, PyTorch, SQL.\n"
                "Preferred Skills: FastAPI, SHAP.\n"
                "Experience: 3+ years."
            ),
            "model_name": "Random Forest",
        },
        headers=headers,
    )
    assert single.status_code == 201
    analysis = single.json()
    analysis_id = analysis["id"]
    assert 0 <= analysis["compatibility_score"] <= 100
    assert "Python" in analysis["matched_skills"]
    assert "SQL" in analysis["missing_skills"]
    assert "shap" in analysis["explanation"]

    # 3. Bulk matching (including one bad file to ensure independent fault handling)
    good_docx = make_docx_bytes(
        "Liam Walker\nFrontend Developer\n2 years experience in React, JavaScript, HTML5, CSS3."
    )
    bulk = client.post(
        "/api/analysis/bulk",
        files=[
            ("files", ("priya_copy.pdf", pdf_bytes, "application/pdf")),
            ("files", ("liam.docx", good_docx, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")),
            ("files", ("corrupt.txt", b"invalid", "text/plain")),
        ],
        data={
            "job_title": "Python ML Engineer",
            "job_description": "Required Skills: Python, Machine Learning, Scikit-learn, NLP, PyTorch. Experience: 2+ years.",
            "model_name": "Random Forest",
        },
        headers=headers,
    )
    assert bulk.status_code == 201
    bulk_data = bulk.json()
    assert bulk_data["total_files"] == 3
    assert bulk_data["processed_count"] == 2
    assert bulk_data["failed_count"] == 1
    assert bulk_data["results"][0]["filename"] == "priya_copy.pdf"

    # 4. History & Unauthorized access check
    hist = client.get("/api/analysis/history", headers=headers)
    assert hist.status_code == 200
    assert len(hist.json()) == 3

    other_headers = _auth_headers(client, "other_recruiter@example.com")
    assert client.get(f"/api/analysis/{analysis_id}", headers=other_headers).status_code == 403

    # 5. Dashboard real counts
    dash = client.get("/api/dashboard/summary", headers=headers)
    assert dash.status_code == 200
    assert dash.json()["total_analyses"] == 3
    assert dash.json()["total_resumes_analyzed"] == 3

    # 6. Export PDF & CSV
    pdf_report = client.get(f"/api/reports/analysis/{analysis_id}", headers=headers)
    assert pdf_report.status_code == 200
    assert pdf_report.content.startswith(b"%PDF")

    csv_report = client.get("/api/reports/export-csv", headers=headers)
    assert csv_report.status_code == 200
    assert "Compatibility Score (%)" in csv_report.text

    # 7. ML Evaluation endpoint
    ml_comp = client.get("/api/ml/comparison", headers=headers)
    assert ml_comp.status_code == 200
    assert len(ml_comp.json()["models"]) == 3
