import datetime
from google.cloud import firestore

# HARDCODED PROJECT ID (Required for Agent Platform deployment safety)
PROJECT_ID = "qwiklabs-gcp-04-6f9c26526ab4"


def seed_database():
    """Seeds the Firestore database with initial job application records."""
    db = firestore.Client(project=PROJECT_ID)
    collection_ref = db.collection("job_applications")

    seed_jobs = [
        {
            "job_id": "job-101",
            "title": "Senior Python Backend Engineer",
            "company": "Acme Cloud Technologies",
            "location": "Remote / San Francisco, CA",
            "status": "Applied",
            "match_score": 94,
            "applied_date": "2026-08-10",
            "key_skills": ["Python", "FastAPI", "BigQuery", "Docker"],
            "tailored_projects": ["Microservice API Engine", "BigQuery Data Pipeline"],
            "notes": "Submitted tailored resume highlighting FastAPI & BigQuery experience.",
        },
        {
            "job_id": "job-102",
            "title": "AI & Agent Systems Architect",
            "company": "Nexus AI Labs",
            "location": "Hybrid / New York, NY",
            "status": "Interviewing",
            "match_score": 98,
            "applied_date": "2026-08-05",
            "key_skills": ["Google ADK", "Vertex AI", "RAG", "Python"],
            "tailored_projects": ["Vertex AI RAG Search Engine", "Agentic Automation Workflow"],
            "notes": "Passed initial screening call. Technical interview scheduled.",
        },
        {
            "job_id": "job-103",
            "title": "Lead Cloud Platform Engineer",
            "company": "Horizon Cloud Systems",
            "location": "Remote",
            "status": "Saved",
            "match_score": 88,
            "applied_date": "",
            "key_skills": ["GCP", "Kubernetes", "Terraform", "Python"],
            "tailored_projects": ["Cloud Infrastructure Automation"],
            "notes": "Target role saved for upcoming batch application.",
        },
    ]

    for job in seed_jobs:
        doc_ref = collection_ref.document(job["job_id"])
        doc_ref.set(job)
        print(f"Seeded document: job_applications/{job['job_id']} -> {job['title']} at {job['company']}")

    print("Firestore seeding completed successfully!")


if __name__ == "__main__":
    seed_database()
