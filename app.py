"""Flask web application for SkillBridge AI."""

from __future__ import annotations

import os
from typing import Any, Dict

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from services.analyzer import analyze_resume_vs_jd
from services.parser import DocumentParseError, resolve_input_text
from services.resources import SAMPLE_PRESETS

load_dotenv()


def create_app() -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024  # 12 MB combined upload limit

    @app.get("/")
    def index():
        """Render the main SkillBridge AI workspace."""
        ai_configured = bool(
            os.getenv("GEMINI_API_KEY", "").strip()
            and os.getenv("GEMINI_API_KEY", "").strip() != "your_gemini_api_key_here"
        )
        return render_template(
            "index.html",
            samples=SAMPLE_PRESETS,
            ai_configured=ai_configured,
            initial_result=None,
            error_message=None,
            resume_text="",
            jd_text="",
        )

    @app.get("/health")
    def health():
        """Health check endpoint for Render and monitoring."""
        return jsonify({"status": "ok", "service": "skillbridge-ai"}), 200

    @app.get("/api/samples")
    def get_samples():
        """Return sample job description and resume presets."""
        return jsonify({"samples": SAMPLE_PRESETS}), 200

    def _run_analysis_from_request() -> Dict[str, Any]:
        """Extract resume & JD from JSON or multipart form data and analyze."""
        if request.is_json:
            body = request.get_json(silent=True) or {}
            resume_text = resolve_input_text(body.get("resume_text"), None, "resume")
            jd_text = resolve_input_text(body.get("jd_text"), None, "job description")
        else:
            resume_text = resolve_input_text(
                request.form.get("resume_text"),
                request.files.get("resume_file"),
                "resume",
            )
            jd_text = resolve_input_text(
                request.form.get("jd_text"),
                request.files.get("jd_file"),
                "job description",
            )

        result = analyze_resume_vs_jd(resume_text, jd_text)
        result["input_meta"] = {
            "resume_words": len(resume_text.split()),
            "jd_words": len(jd_text.split()),
        }
        return result

    @app.post("/api/analyze")
    def api_analyze():
        """JSON API endpoint used by the frontend fetch() handler."""
        try:
            result = _run_analysis_from_request()
            return jsonify(result), 200
        except DocumentParseError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:  # pragma: no cover - defensive server guard
            app.logger.exception("Unexpected analysis error: %s", exc)
            return jsonify({"error": "Analysis failed due to an unexpected server error."}), 500

    @app.post("/analyze")
    def form_analyze():
        """Standard HTML form POST fallback rendering results directly via Jinja2."""
        ai_configured = bool(
            os.getenv("GEMINI_API_KEY", "").strip()
            and os.getenv("GEMINI_API_KEY", "").strip() != "your_gemini_api_key_here"
        )
        resume_val = request.form.get("resume_text", "")
        jd_val = request.form.get("jd_text", "")
        try:
            result = _run_analysis_from_request()
            return render_template(
                "index.html",
                samples=SAMPLE_PRESETS,
                ai_configured=ai_configured,
                initial_result=result,
                error_message=None,
                resume_text=resume_val,
                jd_text=jd_val,
            )
        except DocumentParseError as exc:
            return (
                render_template(
                    "index.html",
                    samples=SAMPLE_PRESETS,
                    ai_configured=ai_configured,
                    initial_result=None,
                    error_message=str(exc),
                    resume_text=resume_val,
                    jd_text=jd_val,
                ),
                400,
            )

    @app.errorhandler(413)
    def too_large(_error):
        """Return clear error when uploaded files exceed limit."""
        msg = "Uploaded files exceed the 12 MB combined size limit."
        if request.path.startswith("/api/"):
            return jsonify({"error": msg}), 413
        return msg, 413

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
