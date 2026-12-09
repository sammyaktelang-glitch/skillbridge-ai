"""Hybrid resume-to-job-description skill gap analyzer (Gemini + deterministic fallback)."""

from __future__ import annotations

import json
import os
import re
from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple

from services.resources import (
    CATEGORY_FALLBACK_RESOURCES,
    CATEGORY_ORDER,
    SKILL_BY_NAME,
    SKILL_CATALOG,
    SkillDefinition,
)


def _skill_matches_text(skill: SkillDefinition, normalized_text: str) -> bool:
    """Return True if any canonical alias appears with clean token boundaries."""
    for alias in skill.aliases:
        escaped = re.escape(alias.lower())
        # Use non-alphanumeric boundaries so 'go' or 'ts' do not match inside words.
        pattern = rf"(?<![a-z0-9_+#.]){escaped}(?![a-z0-9_+#])"
        if re.search(pattern, normalized_text):
            return True
    return False


def _match_catalog_skill(skill_name: str) -> Optional[SkillDefinition]:
    """Find a SkillDefinition matching an arbitrary skill string."""
    low = skill_name.strip().lower()
    if low in SKILL_BY_NAME:
        return SKILL_BY_NAME[low]

    for skill in SKILL_CATALOG:
        if low == skill.name.lower() or low in skill.aliases:
            return skill
        for alias in skill.aliases:
            if len(alias) >= 3 and alias in low:
                return skill
    return None


def _normalize_category(raw_category: Optional[str]) -> str:
    """Map arbitrary category labels to one of the four dashboard axes."""
    if not raw_category:
        return "Technical Skills"
    low = raw_category.lower()
    if any(k in low for k in ("cloud", "devops", "infra", "arch", "system", "security")):
        return "Cloud & Architecture"
    if any(k in low for k in ("framework", "tool", "library", "db", "test", "git")):
        return "Frameworks & Tools"
    if any(k in low for k in ("soft", "comm", "agile", "lead", "product", "collab")):
        return "Soft Skills & Delivery"
    return "Technical Skills"


def _verified_resource_for_skill(
    skill_name: str, category: str
) -> Dict[str, Any]:
    """Return a guaranteed-valid free learning resource for a missing skill."""
    matched = _match_catalog_skill(skill_name)
    if matched:
        return {
            "title": matched.resource_title,
            "provider": matched.resource_provider,
            "url": matched.resource_url,
            "estimated_hours": matched.estimated_hours,
            "practice_task": matched.practice_task,
        }

    fb_title, fb_provider, fb_url = CATEGORY_FALLBACK_RESOURCES.get(
        category,
        ("freeCodeCamp Curriculum", "freeCodeCamp", "https://www.freecodecamp.org/learn/"),
    )
    return {
        "title": f"{skill_name} — {fb_title}",
        "provider": fb_provider,
        "url": fb_url,
        "estimated_hours": 4,
        "practice_task": f"Complete a hands-on mini-project demonstrating {skill_name} and document it on GitHub.",
    }


def _score_tier(score: int) -> Tuple[str, str]:
    """Return readiness label and badge tone for a numeric match score."""
    if score >= 80:
        return "Strong Match", "strong"
    if score >= 60:
        return "Solid Foundation", "moderate"
    if score >= 40:
        return "Growing Fit", "developing"
    return "Early Stretch", "stretch"


def _build_learning_plan_from_missing(
    missing_skills: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Create an adaptive 2-to-6 week learning roadmap from prioritized missing skills."""
    if not missing_skills:
        return [
            {
                "week": 1,
                "theme": "Portfolio Polish & Mock Interviews",
                "goal": "Quantify project impact and prepare system/behavioral stories.",
                "hours": 4,
                "skills": ["Resume Impact Metrics", "Technical Storytelling"],
                "tasks": [
                    "Tailor resume bullet points with measurable metrics aligned to the JD.",
                    "Rehearse 3 STAR-method engineering stories and walkthroughs of your top repo.",
                ],
                "resources": [
                    {
                        "skill": "System Design & Interview Prep",
                        "title": "Developer Roadmaps & Best Practices",
                        "provider": "Roadmap.sh",
                        "url": "https://roadmap.sh/",
                    },
                    {
                        "skill": "Technical Communication",
                        "title": "Technical Writing Courses",
                        "provider": "Google Developers",
                        "url": "https://developers.google.com/tech-writing",
                    },
                ],
            },
            {
                "week": 2,
                "theme": "Production Deployment & Testing Edge",
                "goal": "Demonstrate end-to-end ownership before applying.",
                "hours": 4,
                "skills": ["Automated Testing", "Live Demo Polish"],
                "tasks": [
                    "Add CI checks and a clean README architecture diagram to your flagship project.",
                    "Deploy and verify your live demo link under realistic inputs.",
                ],
                "resources": [
                    {
                        "skill": "CI/CD",
                        "title": "Understanding GitHub Actions",
                        "provider": "GitHub Docs",
                        "url": "https://docs.github.com/en/actions/get-started/understand-github-actions",
                    }
                ],
            },
        ]

    # Sort high-priority technical/framework skills earlier, soft skills/capstone last
    priority_rank = {"High": 0, "Medium": 1, "Nice-to-Have": 2}
    ordered = sorted(
        missing_skills,
        key=lambda item: (
            priority_rank.get(item.get("priority", "Medium"), 1),
            CATEGORY_ORDER.index(item.get("category", "Technical Skills"))
            if item.get("category") in CATEGORY_ORDER
            else 0,
        ),
    )

    # Decide 2 to 6 weeks dynamically based on gap count
    total = len(ordered)
    if total <= 3:
        num_weeks = 2
    elif total <= 6:
        num_weeks = 3
    elif total <= 9:
        num_weeks = 4
    elif total <= 12:
        num_weeks = 5
    else:
        num_weeks = 6

    # Distribute skills evenly across weeks (reserve final week or pair nicely)
    buckets: List[List[Dict[str, Any]]] = [[] for _ in range(num_weeks)]
    for idx, item in enumerate(ordered[:15]):
        buckets[idx % num_weeks if num_weeks == 2 else min(idx * num_weeks // min(total, 15), num_weeks - 1)].append(item)

    plan: List[Dict[str, Any]] = []
    for week_idx, items in enumerate(buckets, start=1):
        if not items:
            continue
        week_skills = [item["name"] for item in items]
        categories = sorted({item["category"] for item in items})
        theme = (
            f"Core Foundations: {', '.join(week_skills[:2])}"
            if week_idx == 1
            else (
                f"Applied Capstone: {', '.join(week_skills[:2])}"
                if week_idx == num_weeks
                else f"{categories[0]}: {', '.join(week_skills[:2])}"
            )
        )

        tasks: List[str] = []
        resources: List[Dict[str, str]] = []
        seen_urls = set()
        total_hours = 0

        for item in items:
            res = _verified_resource_for_skill(item["name"], item["category"])
            total_hours += res["estimated_hours"]
            tasks.append(f"{item['name']}: {res['practice_task']}")
            if res["url"] not in seen_urls:
                seen_urls.add(res["url"])
                resources.append(
                    {
                        "skill": item["name"],
                        "title": res["title"],
                        "provider": res["provider"],
                        "url": res["url"],
                    }
                )

        if week_idx == num_weeks:
            tasks.append(
                "Integrate newly learned skills into a GitHub portfolio project and update your resume bullets."
            )

        plan.append(
            {
                "week": week_idx,
                "theme": theme,
                "goal": f"Close gaps in {', '.join(week_skills)} through guided study and hands-on implementation.",
                "hours": max(3, min(total_hours, 14)),
                "skills": week_skills,
                "tasks": tasks,
                "resources": resources,
            }
        )

    return plan


def analyze_deterministic(resume_text: str, jd_text: str) -> Dict[str, Any]:
    """Analyze resume vs. job description using the curated taxonomy & weighted scoring."""
    resume_low = resume_text.lower()
    jd_low = jd_text.lower()

    jd_skills: List[SkillDefinition] = [
        skill for skill in SKILL_CATALOG if _skill_matches_text(skill, jd_low)
    ]

    # Fallback if a non-tech JD has very few catalog matches
    if not jd_skills:
        jd_skills = [
            s
            for s in SKILL_CATALOG
            if s.name in {"Cross-Functional Collaboration", "Technical Writing & Documentation", "SQL", "Python"}
        ]

    matched_skills: List[Dict[str, str]] = []
    missing_skills: List[Dict[str, str]] = []
    cat_totals: Dict[str, int] = defaultdict(int)
    cat_hits: Dict[str, int] = defaultdict(int)

    for skill in jd_skills:
        cat_totals[skill.category] += 1
        in_resume = _skill_matches_text(skill, resume_low)
        if in_resume:
            cat_hits[skill.category] += 1
            matched_skills.append({"name": skill.name, "category": skill.category})
        else:
            # Determine priority by frequency/placement in JD
            mentions = sum(jd_low.count(alias) for alias in skill.aliases)
            priority = (
                "High"
                if (mentions >= 2 or skill.category in {"Technical Skills", "Frameworks & Tools"})
                else ("Nice-to-Have" if skill.category == "Soft Skills & Delivery" else "Medium")
            )
            missing_skills.append(
                {
                    "name": skill.name,
                    "category": skill.category,
                    "priority": priority,
                }
            )

    # Also surface notable extra skills present on resume for context
    bonus_skills = [
        skill.name
        for skill in SKILL_CATALOG
        if _skill_matches_text(skill, resume_low) and skill not in jd_skills
    ][:6]

    # Weighted score: 75% skill overlap + 25% meaningful keyword coverage
    skill_ratio = len(matched_skills) / max(len(jd_skills), 1)
    jd_tokens = {
        tok
        for tok in re.findall(r"[a-z]{4,}", jd_low)
        if tok not in {"with", "that", "this", "from", "have", "will", "your", "team", "work", "experience", "using", "strong", "years", "skills", "required", "plus"}
    }
    resume_tokens = set(re.findall(r"[a-z]{4,}", resume_low))
    lexical_ratio = len(jd_tokens & resume_tokens) / max(len(jd_tokens), 1)
    raw_score = round((0.78 * skill_ratio + 0.22 * lexical_ratio) * 100)
    match_score = max(12, min(98, raw_score))

    category_breakdown: List[Dict[str, Any]] = []
    for cat in CATEGORY_ORDER:
        total_c = cat_totals.get(cat, 0)
        hits_c = cat_hits.get(cat, 0)
        if total_c > 0:
            pct = round((hits_c / total_c) * 100)
        else:
            # Baseline alignment if JD did not mention this category explicitly
            pct = 75 if matched_skills else 50
        category_breakdown.append(
            {
                "category": cat,
                "score": pct,
                "matched_count": hits_c,
                "required_count": total_c,
            }
        )

    tier_label, tier_tone = _score_tier(match_score)
    learning_plan = _build_learning_plan_from_missing(missing_skills)

    top_missing = ", ".join(s["name"] for s in missing_skills[:3])
    if missing_skills:
        summary = (
            f"You match {len(matched_skills)} of {len(jd_skills)} key competencies detected in the job description "
            f"({match_score}% overall fit — {tier_label}). Focusing first on {top_missing} will unlock the fastest jump in readiness."
        )
    else:
        summary = (
            f"Strong alignment across all {len(jd_skills)} detected requirements ({match_score}% overall fit). "
            "Focus on quantifying your project outcomes and sharpening interview readiness."
        )

    return {
        "engine": "SkillBridge Deterministic Engine",
        "used_ai": False,
        "match_score": match_score,
        "tier_label": tier_label,
        "tier_tone": tier_tone,
        "summary": summary,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "bonus_skills": bonus_skills,
        "category_breakdown": category_breakdown,
        "learning_plan": learning_plan,
        "stats": {
            "matched_count": len(matched_skills),
            "missing_count": len(missing_skills),
            "total_jd_skills": len(jd_skills),
            "plan_weeks": len(learning_plan),
        },
    }


def _analyze_with_gemini(resume_text: str, jd_text: str, api_key: str) -> Dict[str, Any]:
    """Call Google Gemini API with structured JSON output and validate/enrich resources."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a senior technical recruiter and career coach.
Compare the candidate's RESUME against the JOB DESCRIPTION and return a strict JSON object.

Rules:
1. match_score: integer 0-100 representing realistic qualification fit.
2. summary: concise 2-3 sentence assessment highlighting strengths and highest-leverage gaps.
3. matched_skills: list of objects {{"name": str, "category": one of {CATEGORY_ORDER}}}.
4. missing_skills: list of objects {{"name": str, "category": one of {CATEGORY_ORDER}, "priority": "High" | "Medium" | "Nice-to-Have"}} ordered by importance.
5. bonus_skills: up to 6 relevant skills from the resume not explicitly required in the JD.
6. category_breakdown: exactly 4 objects, one for each category in {CATEGORY_ORDER}, with fields {{"category": str, "score": int 0-100, "matched_count": int, "required_count": int}}.
7. learning_plan: adaptive 2 to 6 week plan tailored to the missing skills. Each week object has:
   - "week": int (1..N)
   - "theme": concise week focus title
   - "goal": 1-sentence outcome
   - "hours": int (estimated study hours, 3-12)
   - "skills": list of skill strings covered that week
   - "tasks": list of 2-3 concrete hands-on tasks
   - "resources": list of objects {{"skill": str, "title": str, "provider": str, "url": str}} using ONLY real, free, well-known official docs/courses (e.g. MDN, docs.python.org, react.dev, freecodecamp.org, kaggle.com/learn, sqlbolt.com, docs.docker.com, kubernetes.io, roadmap.sh).

JOB DESCRIPTION:
\"\"\"{jd_text[:12000]}\"\"\"

RESUME:
\"\"\"{resume_text[:12000]}\"\"\"
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )

    payload = json.loads(response.text)

    match_score = max(0, min(100, int(payload.get("match_score", 50))))
    tier_label, tier_tone = _score_tier(match_score)

    matched_skills = [
        {
            "name": str(item.get("name", "")).strip(),
            "category": _normalize_category(item.get("category")),
        }
        for item in payload.get("matched_skills", [])
        if str(item.get("name", "")).strip()
    ]

    missing_skills = [
        {
            "name": str(item.get("name", "")).strip(),
            "category": _normalize_category(item.get("category")),
            "priority": item.get("priority")
            if item.get("priority") in {"High", "Medium", "Nice-to-Have"}
            else "Medium",
        }
        for item in payload.get("missing_skills", [])
        if str(item.get("name", "")).strip()
    ]

    # Ensure all 4 dashboard categories exist cleanly
    raw_cats = {
        _normalize_category(item.get("category")): item
        for item in payload.get("category_breakdown", [])
        if isinstance(item, dict)
    }
    category_breakdown: List[Dict[str, Any]] = []
    for cat in CATEGORY_ORDER:
        item = raw_cats.get(cat, {})
        matched_c = len([s for s in matched_skills if s["category"] == cat])
        missing_c = len([s for s in missing_skills if s["category"] == cat])
        req_c = int(item.get("required_count", matched_c + missing_c))
        score_c = max(0, min(100, int(item.get("score", round((matched_c / req_c) * 100) if req_c else 75))))
        category_breakdown.append(
            {
                "category": cat,
                "score": score_c,
                "matched_count": int(item.get("matched_count", matched_c)),
                "required_count": req_c,
            }
        )

    # Enrich/verify learning plan links against curated safe URLs when matched in catalog
    raw_plan = payload.get("learning_plan", [])
    learning_plan: List[Dict[str, Any]] = []
    for idx, week in enumerate(raw_plan[:6], start=1):
        if not isinstance(week, dict):
            continue
        skills = [str(s).strip() for s in week.get("skills", []) if str(s).strip()]
        tasks = [str(t).strip() for t in week.get("tasks", []) if str(t).strip()]
        verified_resources: List[Dict[str, str]] = []
        seen_urls = set()

        for skill_name in skills:
            cat = _normalize_category(
                next((m["category"] for m in missing_skills if m["name"].lower() == skill_name.lower()), None)
            )
            catalog_match = _match_catalog_skill(skill_name)
            if catalog_match:
                res_entry = {
                    "skill": skill_name,
                    "title": catalog_match.resource_title,
                    "provider": catalog_match.resource_provider,
                    "url": catalog_match.resource_url,
                }
                if res_entry["url"] not in seen_urls:
                    seen_urls.add(res_entry["url"])
                    verified_resources.append(res_entry)

        # Keep model-provided https resources only if they look valid & not already duplicated
        for r in week.get("resources", []):
            if not isinstance(r, dict):
                continue
            url = str(r.get("url", "")).strip()
            if url.startswith("https://") and url not in seen_urls and len(verified_resources) < 4:
                seen_urls.add(url)
                verified_resources.append(
                    {
                        "skill": str(r.get("skill", skills[0] if skills else "Skill")).strip(),
                        "title": str(r.get("title", "Free Learning Resource")).strip(),
                        "provider": str(r.get("provider", "Official Docs")).strip(),
                        "url": url,
                    }
                )

        if not verified_resources and skills:
            fallback_res = _verified_resource_for_skill(skills[0], "Technical Skills")
            verified_resources.append(
                {
                    "skill": skills[0],
                    "title": fallback_res["title"],
                    "provider": fallback_res["provider"],
                    "url": fallback_res["url"],
                }
            )

        learning_plan.append(
            {
                "week": int(week.get("week", idx)),
                "theme": str(week.get("theme", f"Week {idx} Focus")).strip(),
                "goal": str(week.get("goal", "Build practical fluency in target skills.")).strip(),
                "hours": max(2, min(16, int(week.get("hours", 5)))),
                "skills": skills,
                "tasks": tasks,
                "resources": verified_resources,
            }
        )

    if not learning_plan:
        learning_plan = _build_learning_plan_from_missing(missing_skills)

    return {
        "engine": "Google Gemini 2.5 Flash",
        "used_ai": True,
        "match_score": match_score,
        "tier_label": tier_label,
        "tier_tone": tier_tone,
        "summary": str(payload.get("summary", "")).strip()
        or f"Overall fit estimated at {match_score}% ({tier_label}).",
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "bonus_skills": [str(b).strip() for b in payload.get("bonus_skills", [])[:6] if str(b).strip()],
        "category_breakdown": category_breakdown,
        "learning_plan": learning_plan,
        "stats": {
            "matched_count": len(matched_skills),
            "missing_count": len(missing_skills),
            "total_jd_skills": len(matched_skills) + len(missing_skills),
            "plan_weeks": len(learning_plan),
        },
    }


def analyze_resume_vs_jd(resume_text: str, jd_text: str) -> Dict[str, Any]:
    """Run Gemini analysis when configured, with automatic deterministic fallback."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if api_key and api_key != "your_gemini_api_key_here":
        try:
            return _analyze_with_gemini(resume_text, jd_text, api_key)
        except Exception as exc:
            fallback = analyze_deterministic(resume_text, jd_text)
            fallback["notice"] = (
                f"Gemini API was unavailable ({type(exc).__name__}); showed instant built-in analysis."
            )
            return fallback

    return analyze_deterministic(resume_text, jd_text)
