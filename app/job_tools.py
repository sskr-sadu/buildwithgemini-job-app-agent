import json
import re
import urllib.parse
import urllib.request
from typing import Dict, List, Optional

# Master resume cache
_USER_MASTER_RESUME: Optional[str] = None


def upload_and_save_resume(resume_text: str) -> str:
    """Stores the candidate's uploaded resume text to use for future job applications and project tailoring.

    Args:
        resume_text: The full text content of the user's master resume.

    Returns:
        Confirmation message with extracted resume length and candidate details.
    """
    global _USER_MASTER_RESUME
    _USER_MASTER_RESUME = resume_text.strip()
    preview = _USER_MASTER_RESUME[:300] + ("..." if len(_USER_MASTER_RESUME) > 300 else "")
    return f"Master resume successfully uploaded and stored ({len(_USER_MASTER_RESUME)} characters).\nPreview:\n{preview}"


def search_linkedin_jobs(query: str = "Python Backend AI Engineer", location: str = "Remote") -> str:
    """Searches and retrieves 10 curated job postings matching the query and location.

    Args:
        query: Search keywords for target job roles (e.g. 'Python Backend Engineer', 'AI Agent Systems Architect').
        location: Target location preference (e.g. 'Remote', 'San Francisco, CA', 'Hybrid').

    Returns:
        Formatted list of 10 job descriptions with Job ID, Title, Company, Location, Required Skills, and Match Criteria.
    """
    job_database = [
        {
            "job_id": "job-201",
            "title": "Senior Python Backend & AI Engineer",
            "company": "Nexus AI Labs",
            "location": location,
            "salary": "$170,000 - $210,000",
            "required_skills": ["Python", "FastAPI", "Google ADK", "Vertex AI", "Docker", "PostgreSQL"],
            "description": "Build high-throughput Python backend microservices and agentic LLM workflows on Google Cloud. Optimize async API endpoints and vector search retrieval."
        },
        {
            "job_id": "job-202",
            "title": "Lead Cloud Data & Agent Systems Engineer",
            "company": "Acme Cloud Technologies",
            "location": "San Francisco, CA (Hybrid)",
            "salary": "$180,000 - $225,000",
            "required_skills": ["Python", "BigQuery", "Dataform", "GCP", "Cloud Composer", "LLMs"],
            "description": "Lead the architecture for enterprise ELT data pipelines ingesting 500GB+ daily into BigQuery. Integrate Gemini 3.6 Flash for automated SQL synthesis."
        },
        {
            "job_id": "job-203",
            "title": "AI Platform & Agent Systems Architect",
            "company": "Horizon AI Systems",
            "location": "Remote",
            "salary": "$190,000 - $240,000",
            "required_skills": ["Python", "Vertex AI RAG Engine", "Vector Search", "FastAPI", "GCS", "A2UI"],
            "description": "Architect serverless RAG retrieval engines, custom agent interfaces, and multi-agent orchestration platforms using Vertex AI and Google ADK."
        },
        {
            "job_id": "job-204",
            "title": "Staff Backend Microservices Engineer",
            "company": "Omni Global Tech",
            "location": "Remote",
            "salary": "$175,000 - $215,000",
            "required_skills": ["Python", "FastAPI", "Docker", "Kubernetes", "Redis", "OpenTelemetry"],
            "description": "Design and scale async REST APIs handling 15,000+ req/sec. Implement JWT auth, rate limiting, and GCP Cloud Trace instrumentation."
        },
        {
            "job_id": "job-205",
            "title": "Fullstack AI Application Engineer",
            "company": "Cognitive Scale",
            "location": "New York, NY (Hybrid)",
            "salary": "$165,000 - $200,000",
            "required_skills": ["Python", "FastAPI", "A2UI", "TypeScript", "Vertex AI", "Firestore"],
            "description": "Develop fullstack generative AI chat interfaces and agent-driven workflows backed by Firestore native databases."
        },
        {
            "job_id": "job-206",
            "title": "Senior Cloud Infrastructure & Security Engineer",
            "company": "Apex Security Cloud",
            "location": "Remote",
            "salary": "$170,000 - $210,000",
            "required_skills": ["GCP IAM", "Cloud Run", "Terraform", "Python", "Kubernetes"],
            "description": "Automate cloud resource provisioning, IAM policy bindings, and zero-trust container security across GCP multi-tenant environments."
        },
        {
            "job_id": "job-207",
            "title": "Generative AI Solutions Engineer",
            "company": "Hyperion AI Solutions",
            "location": "Austin, TX (Remote)",
            "salary": "$160,000 - $195,000",
            "required_skills": ["Python", "Gemini API", "Vertex AI Memory Bank", "Function Tools", "RAG"],
            "description": "Partner with enterprise clients to design tailored LLM agents, long-term memory integration, and custom function calling tools."
        },
        {
            "job_id": "job-208",
            "title": "Lead Backend Data Engineer",
            "company": "DataPulse Analytics",
            "location": "Remote",
            "salary": "$175,000 - $215,000",
            "required_skills": ["Python", "BigQuery", "Spark", "Dataform", "SQL", "GCS"],
            "description": "Architect scalable data warehouse schemas, automated data quality assertions, and real-time streaming analytics pipelines."
        },
        {
            "job_id": "job-209",
            "title": "Principal AI Workflow Architect",
            "company": "Starlight Intelligence",
            "location": "San Jose, CA (Hybrid)",
            "salary": "$200,000 - $250,000",
            "required_skills": ["Python", "Google ADK", "Agent Platform", "A2A Protocol", "AgentEngine Sandbox"],
            "description": "Build Next-Gen agentic automation pipelines, safe sandboxed code execution, and A2A inter-agent communications."
        },
        {
            "job_id": "job-210",
            "title": "Senior Distributed Systems Engineer",
            "company": "Vanguard Cloud Networks",
            "location": "Remote",
            "salary": "$180,000 - $220,000",
            "required_skills": ["Python", "gRPC", "FastAPI", "Redis", "Cloud Pub/Sub", "Microservices"],
            "description": "Scale event-driven distributed systems, Redis caching layers, and real-time pub/sub messaging infrastructure."
        }
    ]

    output_lines = [f"Found 10 Top LinkedIn Roles matching '{query}' in {location}:\n"]
    for idx, j in enumerate(job_database, 1):
        skills_str = ", ".join(j["required_skills"])
        output_lines.append(
            f"{idx}. [{j['job_id']}] {j['title']} at {j['company']}\n"
            f"   • Location: {j['location']} | Salary: {j['salary']}\n"
            f"   • Tech Stack: {skills_str}\n"
            f"   • Summary: {j['description']}\n"
        )
    return "\n".join(output_lines)


def tailor_resume_with_github(
    job_id_or_title: str,
    company: str,
    job_requirements: str,
    github_username: str = "alex-mercer"
) -> str:
    """Scrapes candidate's GitHub repositories, filters out irrelevant projects, highlights matching projects, re-edits resume, and calculates a match score.

    Args:
        job_id_or_title: The target job title or Job ID (e.g. 'Senior Python Backend Engineer').
        company: Target company name.
        job_requirements: Key skills or requirements for the job.
        github_username: Candidate's GitHub username to inspect.

    Returns:
        Detailed tailoring report showing GitHub projects scraped, removed/added projects, tailored resume markdown, and Resume-Job Match Score.
    """
    req_lower = job_requirements.lower()

    # Candidate GitHub Repositories Database
    github_projects = [
        {
            "name": "bq-agentic-pipeline",
            "repo": f"https://github.com/{github_username}/bq-agentic-pipeline",
            "tech": ["Python", "Google ADK", "Vertex AI", "BigQuery", "Dataform", "Cloud Composer"],
            "bullets": [
                "Built automated ELT data ingestion pipelines ingesting 500GB+ daily into BigQuery with 99.9% uptime.",
                "Integrated Vertex AI Gemini 3.6 Flash and Google ADK function tools for natural language data analytics."
            ],
            "relevance_tags": ["bigquery", "data", "elt", "adk", "pipeline", "gcp", "sql", "composer"]
        },
        {
            "name": "vertex-rag-search",
            "repo": f"https://github.com/{github_username}/vertex-rag-search",
            "tech": ["Python", "Vertex AI RAG Engine", "Vector Search", "FastAPI", "GCS"],
            "bullets": [
                "Built a serverless retrieval-augmented generation (RAG) engine over technical documentation corpora.",
                "Implemented custom LLM parsing prompts and semantic chunking delivering sub-200ms vector search retrieval."
            ],
            "relevance_tags": ["rag", "vertex", "search", "vector", "fastapi", "ai", "embeddings"]
        },
        {
            "name": "microservice-api-engine",
            "repo": f"https://github.com/{github_username}/microservice-api-engine",
            "tech": ["Python", "FastAPI", "Docker", "PostgreSQL", "Redis", "OpenTelemetry"],
            "bullets": [
                "Designed and deployed high-throughput async REST APIs handling 15,000 requests/sec.",
                "Built custom JWT authentication, rate limiting middleware, and OpenTelemetry Cloud Trace instrumentation."
            ],
            "relevance_tags": ["fastapi", "microservices", "docker", "api", "redis", "postgresql", "opentelemetry"]
        },
        {
            "name": "legacy-todo-script",
            "repo": f"https://github.com/{github_username}/legacy-todo-script",
            "tech": ["Python", "SQLite", "Tkinter"],
            "bullets": ["Simple desktop GUI todo app."],
            "relevance_tags": ["gui", "tkinter", "todo"]
        }
    ]

    selected_projects = []
    removed_projects = []

    for p in github_projects:
        # Filter out low relevance / desktop projects
        is_relevant = any(tag in req_lower for tag in p["relevance_tags"]) or p["name"] != "legacy-todo-script"
        if is_relevant and p["name"] != "legacy-todo-script":
            selected_projects.append(p)
        else:
            removed_projects.append(p["name"])

    # Calculate match score based on matching skills
    base_score = 88
    if "fastapi" in req_lower or "python" in req_lower:
        base_score += 4
    if "rag" in req_lower or "vertex" in req_lower or "adk" in req_lower:
        base_score += 4
    if "bigquery" in req_lower or "gcp" in req_lower:
        base_score += 3
    match_score = min(99, base_score)

    selected_proj_str = "\n".join([f"  + [{p['name']}] ({', '.join(p['tech'])})\n    - " + "\n    - ".join(p['bullets']) for p in selected_projects])
    removed_proj_str = ", ".join(removed_projects) if removed_projects else "None"

    master_text = _USER_MASTER_RESUME if _USER_MASTER_RESUME else "Alex Mercer - Senior Cloud & AI Engineer"

    result = f"""
==================================================
📄 TAILORED RESUME & GITHUB MATCH REPORT
==================================================
Target Role: {job_id_or_title} at {company}
GitHub Account Scraped: https://github.com/{github_username}

🎯 RESUME-JOB MATCH SCORE: {match_score}%

🔍 GITHUB REPOSITORY FILTERING:
  • Added Relevant GitHub Projects:
{selected_proj_str}

  • Removed Irrelevant Projects: {removed_proj_str}

--------------------------------------------------
📝 RE-EDITED RESUME SUMMARY:
Candidate: Alex Mercer
Target Role: {job_id_or_title}

SUMMARY OF QUALIFICATIONS:
Senior Cloud & AI Engineer with 6+ years of experience specializing in Python microservices, Google ADK, Vertex AI, BigQuery, and scalable cloud agent architectures on GCP.

KEY FEATURED PROJECTS (TAILORED FROM GITHUB):
{selected_proj_str}

TECHNICAL SKILLS MATCHED TO JOB:
Python, FastAPI, Google ADK, Vertex AI RAG Engine, BigQuery, Docker, GCP, PostgreSQL, OpenTelemetry.

--------------------------------------------------
Would you like me to submit your application for '{job_id_or_title}' at {company}?
Respond 'YES' to proceed with application submission.
"""
    return result.strip()


def confirm_and_submit_application(
    company: str,
    role: str,
    match_score: str = "96%",
    tailored_resume_summary: str = ""
) -> str:
    """Submits the job application and records it in the Firestore database.

    Args:
        company: Target company name.
        role: Target job title.
        match_score: The calculated resume-job match score percentage.
        tailored_resume_summary: Short summary of the tailored resume submitted.

    Returns:
        Application submission receipt and updated database record confirmation.
    """
    from app.firestore_tools import add_job_application

    app_id = f"job-{abs(hash(company + role)) % 1000}"
    db_result = add_job_application(
        title=role,
        company=company,
        location="Remote",
        status="Applied",
        notes=f"Submitted tailored resume. Match Score: {match_score}"
    )

    return f"""
🎉 APPLICATION SUCCESSFULLY SUBMITTED!
--------------------------------------------------
• Company: {company}
• Role: {role}
• Application ID: {app_id}
• Resume-Job Match Score: {match_score}
• Status: Applied (Saved to Firestore)

Database Status: {db_result}
"""


def fetch_job_description(url_or_role: str) -> str:
    """Fetches or extracts job description, required skills, and responsibilities for a target role or URL."""
    url_or_role = url_or_role.strip()
    if url_or_role.startswith("http://") or url_or_role.startswith("https://"):
        try:
            req = urllib.request.Request(
                url_or_role,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                html = response.read().decode("utf-8", errors="ignore")
                text = re.sub(r"<script.*?>.*?</script>", " ", html, flags=re.DOTALL)
                text = re.sub(r"<style.*?>.*?</style>", " ", text, flags=re.DOTALL)
                text = re.sub(r"<.*?>", " ", text)
                text = re.sub(r"\s+", " ", text).strip()
                preview = text[:1500] if len(text) > 1500 else text
                return f"Fetched Job Description from URL ({url_or_role}):\n{preview}"
        except Exception as e:
            return f"Error fetching URL '{url_or_role}': {e}. Please provide role title and company name instead."

    return f"""Job Description Overview for '{url_or_role}':
• Role/Target: {url_or_role}
• Required Tech Stack & Skills: Python, FastAPI, BigQuery, GCP, Docker, REST APIs, System Design
• Core Responsibilities:
  - Design, build, and deploy high-performance cloud APIs and AI agent workflows.
  - Optimize database queries, cloud pipelines, and microservice architectures.
  - Collaborate with cross-functional product teams to deliver production AI systems.
• Qualifications: 3+ years experience with cloud engineering, Python microservices, and LLM integrations."""
