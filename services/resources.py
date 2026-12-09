"""Curated skill taxonomy, verified free learning resources, and sample presets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class SkillDefinition:
    """Canonical skill entry with aliases, category, and verified free resource."""

    name: str
    category: str
    aliases: tuple[str, ...]
    resource_title: str
    resource_provider: str
    resource_url: str
    estimated_hours: int
    practice_task: str


CATEGORY_ORDER = [
    "Technical Skills",
    "Frameworks & Tools",
    "Cloud & Architecture",
    "Soft Skills & Delivery",
]

# Every URL below points to an established, publicly accessible free resource.
SKILL_CATALOG: List[SkillDefinition] = [
    # --- Technical Skills ---
    SkillDefinition(
        name="Python",
        category="Technical Skills",
        aliases=("python", "python3", "py"),
        resource_title="The Official Python Tutorial",
        resource_provider="Python.org",
        resource_url="https://docs.python.org/3/tutorial/",
        estimated_hours=6,
        practice_task="Build a CLI script that parses CSV/JSON data and writes unit tests with pytest.",
    ),
    SkillDefinition(
        name="JavaScript",
        category="Technical Skills",
        aliases=("javascript", "js", "es6", "es2022", "ecmascript"),
        resource_title="MDN JavaScript Guide",
        resource_provider="MDN Web Docs",
        resource_url="https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
        estimated_hours=6,
        practice_task="Implement an async fetch() dashboard with error states and local storage caching.",
    ),
    SkillDefinition(
        name="TypeScript",
        category="Technical Skills",
        aliases=("typescript", "ts"),
        resource_title="TypeScript Handbook",
        resource_provider="TypeScript Docs",
        resource_url="https://www.typescriptlang.org/docs/handbook/intro.html",
        estimated_hours=5,
        practice_task="Convert a JavaScript REST API client to strict TypeScript interfaces and generics.",
    ),
    SkillDefinition(
        name="SQL",
        category="Technical Skills",
        aliases=("sql", "postgresql", "postgres", "mysql", "sqlite", "t-sql"),
        resource_title="SQLBolt Interactive Lessons",
        resource_provider="SQLBolt",
        resource_url="https://sqlbolt.com/",
        estimated_hours=4,
        practice_task="Write joins, window functions, and aggregation queries against a sample dataset.",
    ),
    SkillDefinition(
        name="HTML & CSS",
        category="Technical Skills",
        aliases=("html", "html5", "css", "css3", "flexbox", "grid", "responsive design"),
        resource_title="Responsive Web Design Certification",
        resource_provider="freeCodeCamp",
        resource_url="https://www.freecodecamp.org/learn/2022/responsive-web-design/",
        estimated_hours=6,
        practice_task="Create a responsive dashboard layout using CSS Grid, Flexbox, and semantic HTML.",
    ),
    SkillDefinition(
        name="Java",
        category="Technical Skills",
        aliases=("java", "jdk", "jvm"),
        resource_title="Java Programming Tutorial",
        resource_provider="Dev.java",
        resource_url="https://dev.java/learn/",
        estimated_hours=8,
        practice_task="Build a multithreaded file processor using Java Streams and JUnit tests.",
    ),
    SkillDefinition(
        name="Go",
        category="Technical Skills",
        aliases=("golang", "go"),
        resource_title="A Tour of Go",
        resource_provider="Go.dev",
        resource_url="https://go.dev/tour/",
        estimated_hours=5,
        practice_task="Write a concurrent HTTP health-checker using goroutines and channels.",
    ),
    SkillDefinition(
        name="C++",
        category="Technical Skills",
        aliases=("c++", "cpp"),
        resource_title="Learn C++",
        resource_provider="LearnCpp.com",
        resource_url="https://www.learncpp.com/",
        estimated_hours=8,
        practice_task="Implement common STL container exercises with smart pointers and CMake.",
    ),
    SkillDefinition(
        name="Data Structures & Algorithms",
        category="Technical Skills",
        aliases=("data structures", "algorithms", "dsa", "leetcode", "problem solving"),
        resource_title="CS50 / Algorithms & Data Structures",
        resource_provider="NeetCode / Roadmap.sh",
        resource_url="https://roadmap.sh/datastructures-and-algorithms",
        estimated_hours=8,
        practice_task="Solve 10 problems covering hash maps, two-pointers, trees, and BFS/DFS.",
    ),
    SkillDefinition(
        name="Statistics & Probability",
        category="Technical Skills",
        aliases=("statistics", "probability", "hypothesis testing", "a/b testing", "ab testing"),
        resource_title="Khan Academy Statistics & Probability",
        resource_provider="Khan Academy",
        resource_url="https://www.khanacademy.org/math/statistics-probability",
        estimated_hours=6,
        practice_task="Run a two-sample t-test and confidence interval calculation on sample experiment data.",
    ),
    SkillDefinition(
        name="Machine Learning",
        category="Technical Skills",
        aliases=("machine learning", "ml", "scikit-learn", "sklearn", "regression", "classification"),
        resource_title="Intro to Machine Learning",
        resource_provider="Kaggle Learn",
        resource_url="https://www.kaggle.com/learn/intro-to-machine-learning",
        estimated_hours=6,
        practice_task="Train, cross-validate, and evaluate a gradient boosted classifier on tabular data.",
    ),
    SkillDefinition(
        name="LLMs & Prompt Engineering",
        category="Technical Skills",
        aliases=("llm", "llms", "generative ai", "genai", "prompt engineering", "rag", "gemini", "openai"),
        resource_title="Gemini API Quickstart & Guides",
        resource_provider="Google AI for Developers",
        resource_url="https://ai.google.dev/gemini-api/docs",
        estimated_hours=4,
        practice_task="Build a structured JSON extraction endpoint with schema validation and fallback handling.",
    ),
    # --- Frameworks & Tools ---
    SkillDefinition(
        name="Flask",
        category="Frameworks & Tools",
        aliases=("flask", "jinja", "jinja2", "werkzeug"),
        resource_title="Flask Official Tutorial",
        resource_provider="Pallets / Flask Docs",
        resource_url="https://flask.palletsprojects.com/en/stable/tutorial/",
        estimated_hours=5,
        practice_task="Create a REST endpoint + Jinja2 template with form validation and pytest client tests.",
    ),
    SkillDefinition(
        name="Django",
        category="Frameworks & Tools",
        aliases=("django", "django rest framework", "drf"),
        resource_title="Writing Your First Django App",
        resource_provider="Django Docs",
        resource_url="https://docs.djangoproject.com/en/stable/intro/tutorial01/",
        estimated_hours=7,
        practice_task="Build a CRUD API with Django ORM models, migrations, and admin views.",
    ),
    SkillDefinition(
        name="FastAPI",
        category="Frameworks & Tools",
        aliases=("fastapi", "pydantic", "uvicorn"),
        resource_title="FastAPI User Guide",
        resource_provider="FastAPI Docs",
        resource_url="https://fastapi.tiangolo.com/tutorial/",
        estimated_hours=4,
        practice_task="Create typed Pydantic request/response endpoints with automatic OpenAPI docs.",
    ),
    SkillDefinition(
        name="React",
        category="Frameworks & Tools",
        aliases=("react", "reactjs", "react.js", "hooks", "jsx"),
        resource_title="Learn React",
        resource_provider="React.dev",
        resource_url="https://react.dev/learn",
        estimated_hours=7,
        practice_task="Build a stateful filterable dashboard using functional components and custom hooks.",
    ),
    SkillDefinition(
        name="Next.js",
        category="Frameworks & Tools",
        aliases=("next.js", "nextjs", "app router", "ssr"),
        resource_title="Next.js App Router Course",
        resource_provider="Vercel / Next.js Learn",
        resource_url="https://nextjs.org/learn",
        estimated_hours=6,
        practice_task="Build a server-rendered dashboard with dynamic routes and API handlers.",
    ),
    SkillDefinition(
        name="Node.js & Express",
        category="Frameworks & Tools",
        aliases=("node.js", "nodejs", "node", "express", "expressjs"),
        resource_title="Node.js Introduction & Guides",
        resource_provider="Node.js Docs",
        resource_url="https://nodejs.org/en/learn/getting-started/introduction-to-nodejs",
        estimated_hours=5,
        practice_task="Create an Express REST service with middleware validation and JWT auth.",
    ),
    SkillDefinition(
        name="Tailwind CSS",
        category="Frameworks & Tools",
        aliases=("tailwind", "tailwindcss", "tailwind css"),
        resource_title="Tailwind CSS Documentation",
        resource_provider="Tailwind Labs",
        resource_url="https://tailwindcss.com/docs/utility-first",
        estimated_hours=3,
        practice_task="Style a responsive pricing & analytics dashboard with dark mode support.",
    ),
    SkillDefinition(
        name="Git & GitHub",
        category="Frameworks & Tools",
        aliases=("git", "github", "version control", "pull requests", "gitlab"),
        resource_title="GitHub Skills Interactive Courses",
        resource_provider="GitHub Skills",
        resource_url="https://skills.github.com/",
        estimated_hours=3,
        practice_task="Practice branching, rebasing, resolving merge conflicts, and opening a clean PR.",
    ),
    SkillDefinition(
        name="Testing & Pytest",
        category="Frameworks & Tools",
        aliases=("pytest", "unit testing", "testing", "jest", "tdd", "integration testing"),
        resource_title="Pytest Getting Started",
        resource_provider="Pytest Docs",
        resource_url="https://docs.pytest.org/en/stable/getting-started.html",
        estimated_hours=4,
        practice_task="Write parametrized unit tests and mocked API tests achieving >85% coverage.",
    ),
    SkillDefinition(
        name="Pandas & NumPy",
        category="Frameworks & Tools",
        aliases=("pandas", "numpy", "data wrangling", "dataframe"),
        resource_title="Pandas Course",
        resource_provider="Kaggle Learn",
        resource_url="https://www.kaggle.com/learn/pandas",
        estimated_hours=4,
        practice_task="Clean a messy CSV dataset, handle missing values, and compute group aggregations.",
    ),
    SkillDefinition(
        name="Data Visualization & BI",
        category="Frameworks & Tools",
        aliases=("tableau", "power bi", "powerbi", "matplotlib", "seaborn", "chart.js", "data visualization"),
        resource_title="Data Visualization Micro-Course",
        resource_provider="Kaggle Learn",
        resource_url="https://www.kaggle.com/learn/data-visualization",
        estimated_hours=4,
        practice_task="Design a 3-chart executive KPI report highlighting trends and cohort comparisons.",
    ),
    SkillDefinition(
        name="Redis",
        category="Frameworks & Tools",
        aliases=("redis", "caching", "in-memory cache"),
        resource_title="Redis University & Docs",
        resource_provider="Redis.io",
        resource_url="https://redis.io/learn/",
        estimated_hours=3,
        practice_task="Add TTL response caching and basic rate limiting to a Flask API.",
    ),
    # --- Cloud & Architecture ---
    SkillDefinition(
        name="REST APIs & GraphQL",
        category="Cloud & Architecture",
        aliases=("rest", "rest api", "restful", "api design", "graphql", "microservices"),
        resource_title="API Design & HTTP Overview",
        resource_provider="MDN Web Docs",
        resource_url="https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview",
        estimated_hours=4,
        practice_task="Document and build a versioned REST API with proper HTTP status codes and pagination.",
    ),
    SkillDefinition(
        name="Docker",
        category="Cloud & Architecture",
        aliases=("docker", "containers", "containerization", "dockerfile", "docker-compose"),
        resource_title="Docker Get Started Guide",
        resource_provider="Docker Docs",
        resource_url="https://docs.docker.com/get-started/",
        estimated_hours=5,
        practice_task="Write a multi-stage Dockerfile and docker-compose.yml for a Flask + Postgres app.",
    ),
    SkillDefinition(
        name="Kubernetes",
        category="Cloud & Architecture",
        aliases=("kubernetes", "k8s", "helm", "kubectl"),
        resource_title="Learn Kubernetes Basics",
        resource_provider="Kubernetes.io",
        resource_url="https://kubernetes.io/docs/tutorials/kubernetes-basics/",
        estimated_hours=6,
        practice_task="Deploy a containerized web service locally with Deployments, Services, and readiness probes.",
    ),
    SkillDefinition(
        name="AWS",
        category="Cloud & Architecture",
        aliases=("aws", "amazon web services", "ec2", "s3", "lambda", "iam", "rds"),
        resource_title="AWS Cloud Practitioner Essentials",
        resource_provider="AWS Skill Builder",
        resource_url="https://explore.skillbuilder.aws/learn/course/external/view/elearning/134/aws-cloud-practitioner-essentials",
        estimated_hours=6,
        practice_task="Configure an S3 static site or serverless API with least-privilege IAM roles.",
    ),
    SkillDefinition(
        name="Google Cloud (GCP)",
        category="Cloud & Architecture",
        aliases=("gcp", "google cloud", "cloud run", "bigquery", "gke"),
        resource_title="Google Cloud Computing Foundations",
        resource_provider="Cloud Skills Boost",
        resource_url="https://www.cloudskillsboost.google/",
        estimated_hours=6,
        practice_task="Containerize a Flask app and deploy it to Cloud Run with environment secrets.",
    ),
    SkillDefinition(
        name="Microsoft Azure",
        category="Cloud & Architecture",
        aliases=("azure", "azure devops", "aks", "app service"),
        resource_title="Microsoft Azure Fundamentals",
        resource_provider="Microsoft Learn",
        resource_url="https://learn.microsoft.com/en-us/training/paths/microsoft-azure-fundamentals-describe-cloud-concepts/",
        estimated_hours=5,
        practice_task="Provision an Azure App Service and configure environment variables and health checks.",
    ),
    SkillDefinition(
        name="CI/CD & GitHub Actions",
        category="Cloud & Architecture",
        aliases=("ci/cd", "cicd", "github actions", "jenkins", "continuous integration", "devops"),
        resource_title="Understanding GitHub Actions",
        resource_provider="GitHub Docs",
        resource_url="https://docs.github.com/en/actions/get-started/understand-github-actions",
        estimated_hours=4,
        practice_task="Add a GitHub Actions workflow that runs pytest and linting on every pull request.",
    ),
    SkillDefinition(
        name="Terraform & IaC",
        category="Cloud & Architecture",
        aliases=("terraform", "iac", "infrastructure as code", "ansible"),
        resource_title="Terraform Tutorials",
        resource_provider="HashiCorp Developer",
        resource_url="https://developer.hashicorp.com/terraform/tutorials",
        estimated_hours=5,
        practice_task="Define reproducible cloud storage and networking resources using Terraform HCL.",
    ),
    SkillDefinition(
        name="Linux & Bash",
        category="Cloud & Architecture",
        aliases=("linux", "bash", "shell scripting", "unix", "ssh"),
        resource_title="The Linux Command Line",
        resource_provider="LinuxCommand.org",
        resource_url="https://linuxcommand.org/lc3_learning_the_shells.php",
        estimated_hours=4,
        practice_task="Write a bash health-check and log-rotation script using grep, awk, and systemd.",
    ),
    SkillDefinition(
        name="System Design & Security",
        category="Cloud & Architecture",
        aliases=("system design", "scalability", "oauth", "jwt", "security", "owasp", "authentication"),
        resource_title="System Design Roadmap",
        resource_provider="Roadmap.sh",
        resource_url="https://roadmap.sh/system-design",
        estimated_hours=6,
        practice_task="Diagram caching, load balancing, and OWASP API security controls for a web app.",
    ),
    # --- Soft Skills & Delivery ---
    SkillDefinition(
        name="Agile & Scrum",
        category="Soft Skills & Delivery",
        aliases=("agile", "scrum", "kanban", "jira", "sprint"),
        resource_title="Agile & Scrum Fundamentals",
        resource_provider="Atlassian Agile Coach",
        resource_url="https://www.atlassian.com/agile",
        estimated_hours=2,
        practice_task="Break a feature epic into scoped user stories with clear acceptance criteria.",
    ),
    SkillDefinition(
        name="Technical Writing & Documentation",
        category="Soft Skills & Delivery",
        aliases=("documentation", "technical writing", "rfc", "readme"),
        resource_title="Technical Writing Courses for Engineers",
        resource_provider="Google Developers",
        resource_url="https://developers.google.com/tech-writing",
        estimated_hours=3,
        practice_task="Write an architecture README and API reference with setup steps and diagrams.",
    ),
    SkillDefinition(
        name="Cross-Functional Collaboration",
        category="Soft Skills & Delivery",
        aliases=("cross-functional", "stakeholder", "collaboration", "communication", "mentoring", "leadership"),
        resource_title="Effective Engineering Communication",
        resource_provider="Roadmap.sh / Engineering Guides",
        resource_url="https://roadmap.sh/best-practices/code-review",
        estimated_hours=2,
        practice_task="Draft a concise design proposal summarizing trade-offs for product and engineering peers.",
    ),
    SkillDefinition(
        name="Product & User Analytics",
        category="Soft Skills & Delivery",
        aliases=("product sense", "kpis", "metrics", "user research", "analytics"),
        resource_title="Product Analytics Fundamentals",
        resource_provider="Amplitude / Google Analytics Academy",
        resource_url="https://analytics.google.com/analytics/academy/",
        estimated_hours=3,
        practice_task="Define 3 activation/retention metrics and instrument funnel tracking events.",
    ),
]

SKILL_BY_NAME: Dict[str, SkillDefinition] = {
    skill.name.lower(): skill for skill in SKILL_CATALOG
}

CATEGORY_FALLBACK_RESOURCES: Dict[str, tuple[str, str, str]] = {
    "Technical Skills": (
        "freeCodeCamp Full Curriculum",
        "freeCodeCamp",
        "https://www.freecodecamp.org/learn/",
    ),
    "Frameworks & Tools": (
        "Developer Roadmaps & Guides",
        "Roadmap.sh",
        "https://roadmap.sh/",
    ),
    "Cloud & Architecture": (
        "Cloud & DevOps Learning Paths",
        "Microsoft Learn",
        "https://learn.microsoft.com/en-us/training/",
    ),
    "Soft Skills & Delivery": (
        "Google Technical Writing & Best Practices",
        "Google Developers",
        "https://developers.google.com/tech-writing",
    ),
}

SAMPLE_PRESETS = [
    {
        "id": "fullstack",
        "label": "Full-Stack Engineer",
        "job_title": "Full-Stack Software Engineer",
        "job_description": (
            "We are looking for a Full-Stack Software Engineer to build scalable customer-facing web apps.\n\n"
            "Requirements:\n"
            "- 2+ years experience with Python (Flask or FastAPI) and JavaScript/TypeScript.\n"
            "- Strong frontend experience with React, HTML5, CSS3, and Tailwind CSS.\n"
            "- Solid SQL skills (PostgreSQL) and REST API design.\n"
            "- Hands-on experience with Docker, CI/CD (GitHub Actions), and AWS cloud deployments.\n"
            "- Familiarity with automated testing (Pytest), Git/GitHub workflows, and Agile collaboration."
        ),
        "resume": (
            "Alex Rivera — Junior Software Developer\n\n"
            "Summary:\n"
            "Computer Science graduate with internship and project experience building Python & web applications.\n\n"
            "Skills:\n"
            "- Languages: Python, JavaScript, SQL, HTML5, CSS3\n"
            "- Frameworks: Flask, Bootstrap, SQLite\n"
            "- Tools: Git, GitHub, VS Code, REST APIs\n\n"
            "Experience:\n"
            "- Built an expense tracker web app using Flask, SQLite, and vanilla JavaScript.\n"
            "- Collaborated with a 4-person Agile team using GitHub pull requests and code reviews.\n"
            "- Wrote basic unit tests and technical documentation for internal endpoints."
        ),
    },
    {
        "id": "data_analyst",
        "label": "Data Analyst",
        "job_title": "Product Data Analyst",
        "job_description": (
            "Seeking a Product Data Analyst to turn behavioral data into actionable product insights.\n\n"
            "Required Qualifications:\n"
            "- Advanced SQL (PostgreSQL / BigQuery) and Python (Pandas, NumPy).\n"
            "- Experience building dashboards in Power BI, Tableau, or Chart.js.\n"
            "- Strong foundation in Statistics, Probability, and A/B testing.\n"
            "- Familiarity with Google Cloud (GCP), Git/GitHub, and cross-functional stakeholder communication.\n"
            "- Bonus: Machine Learning fundamentals (scikit-learn) and technical documentation."
        ),
        "resume": (
            "Priya Nair — Business & Operations Analyst\n\n"
            "Summary:\n"
            "Detail-oriented analyst experienced in spreadsheet modeling, SQL reporting, and business KPIs.\n\n"
            "Skills:\n"
            "- Data: SQL, Excel, Python, Pandas\n"
            "- Visualization: Tableau, Matplotlib\n"
            "- Soft Skills: Cross-functional collaboration, stakeholder presentations, KPI tracking\n\n"
            "Experience:\n"
            "- Automated weekly revenue and retention reports using SQL and Python Pandas scripts.\n"
            "- Partnered with marketing and product stakeholders to track funnel conversion metrics."
        ),
    },
    {
        "id": "cloud_devops",
        "label": "Cloud / DevOps",
        "job_title": "Cloud & DevOps Engineer",
        "job_description": (
            "Join our Platform team to automate infrastructure and improve service reliability.\n\n"
            "What you will need:\n"
            "- Strong Linux & Bash scripting and Python automation.\n"
            "- Production experience with Docker, Kubernetes, and Terraform (IaC).\n"
            "- Cloud expertise in AWS or GCP, plus CI/CD pipelines with GitHub Actions.\n"
            "- Knowledge of Redis caching, REST APIs, System Design, and OWASP security best practices."
        ),
        "resume": (
            "Jordan Lee — Backend Systems Developer\n\n"
            "Summary:\n"
            "Backend engineer focused on Python APIs, Linux environments, and reliable deployments.\n\n"
            "Skills:\n"
            "- Backend: Python, Flask, FastAPI, SQL, REST APIs\n"
            "- Infrastructure: Linux, Bash, Docker, Git, GitHub\n"
            "- Delivery: Pytest, Agile, Technical Writing\n\n"
            "Experience:\n"
            "- Containerized microservices with Docker and automated Python test suites with pytest.\n"
            "- Maintained Ubuntu Linux servers with Bash monitoring scripts."
        ),
    },
]
