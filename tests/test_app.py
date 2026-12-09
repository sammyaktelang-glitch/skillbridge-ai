"""Automated tests for SkillBridge AI Flask routes, parser, and analyzer."""

from __future__ import annotations

import io
import unittest

from docx import Document

from app import create_app
from services.parser import DocumentParseError, extract_text_from_bytes


class SkillBridgeTestCase(unittest.TestCase):
    """Test suite covering Flask endpoints, document parsing, and skill gap output."""

    def setUp(self) -> None:
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_health_and_home_pages(self) -> None:
        health_resp = self.client.get("/health")
        self.assertEqual(health_resp.status_code, 200)
        self.assertEqual(health_resp.get_json()["status"], "ok")

        home_resp = self.client.get("/")
        self.assertEqual(home_resp.status_code, 200)
        self.assertIn(b"SkillBridge", home_resp.data)

    def test_samples_endpoint(self) -> None:
        resp = self.client.get("/api/samples")
        self.assertEqual(resp.status_code, 200)
        samples = resp.get_json()["samples"]
        self.assertGreaterEqual(len(samples), 3)

    def test_api_analyze_json_returns_score_skills_chart_and_plan(self) -> None:
        payload = {
            "jd_text": (
                "Seeking a Full-Stack Engineer with Python, Flask, React, TypeScript, "
                "PostgreSQL SQL, Docker, GitHub Actions CI/CD, and AWS experience."
            ),
            "resume_text": (
                "Software Developer experienced in Python, Flask, JavaScript, SQL, "
                "HTML5, CSS3, Git, GitHub, and REST APIs."
            ),
        }
        resp = self.client.post("/api/analyze", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()

        self.assertGreaterEqual(data["match_score"], 0)
        self.assertLessEqual(data["match_score"], 100)

        matched_names = {s["name"] for s in data["matched_skills"]}
        missing_names = {s["name"] for s in data["missing_skills"]}

        self.assertIn("Python", matched_names)
        self.assertIn("Flask", matched_names)
        self.assertIn("React", missing_names)
        self.assertIn("Docker", missing_names)

        self.assertEqual(len(data["category_breakdown"]), 4)
        self.assertGreaterEqual(len(data["learning_plan"]), 2)
        for week in data["learning_plan"]:
            self.assertTrue(week["resources"])
            for resource in week["resources"]:
                self.assertTrue(resource["url"].startswith("https://"))

    def test_api_analyze_supports_txt_and_docx_uploads(self) -> None:
        docx_buf = io.BytesIO()
        doc = Document()
        doc.add_paragraph(
            "Candidate skilled in Python, SQL, Pandas, Tableau, and GitHub collaboration."
        )
        doc.save(docx_buf)
        docx_buf.seek(0)

        jd_bytes = io.BytesIO(
            b"Looking for a Data Analyst with Python, Pandas, SQL, Statistics, and GCP BigQuery."
        )

        resp = self.client.post(
            "/api/analyze",
            data={
                "resume_file": (docx_buf, "resume.docx"),
                "jd_file": (jd_bytes, "job_description.txt"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        matched_names = {s["name"] for s in data["matched_skills"]}
        self.assertIn("Python", matched_names)
        self.assertIn("SQL", matched_names)

    def test_form_post_fallback_renders_html(self) -> None:
        resp = self.client.post(
            "/analyze",
            data={
                "jd_text": "We need Python, Flask, Docker, and Kubernetes skills for backend APIs.",
                "resume_text": "Built REST APIs using Python, Flask, SQL, and GitHub workflows.",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Skill Gap Report", resp.data)

    def test_rejects_short_input_and_unsupported_extension(self) -> None:
        resp = self.client.post(
            "/api/analyze",
            json={"jd_text": "Too short", "resume_text": "Also short"},
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("error", resp.get_json())

        with self.assertRaises(DocumentParseError):
            extract_text_from_bytes("malware.exe", b"binary")


if __name__ == "__main__":
    unittest.main()
