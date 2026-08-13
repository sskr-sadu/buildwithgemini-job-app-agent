import datetime
from google.cloud import firestore

# HARDCODED PROJECT ID (Required for Agent Platform deployment safety)
PROJECT_ID = "qwiklabs-gcp-04-6f9c26526ab4"


def _get_firestore_client():
    return firestore.Client(project=PROJECT_ID)


def get_job_applications(status: str | None = None) -> str:
    """Reads job applications from the Firestore database.

    Args:
        status: Optional filter by application status (e.g. 'Applied', 'Saved', 'Interviewing', 'Rejected').

    Returns:
        Formatted summary of job applications stored in Firestore.
    """
    try:
        db = _get_firestore_client()
        col_ref = db.collection("job_applications")
        if status:
            docs = col_ref.where(filter=firestore.FieldFilter("status", "==", status)).stream()
        else:
            docs = col_ref.stream()

        results = []
        for doc in docs:
            data = doc.to_dict()
            results.append(
                f"• ID: {data.get('job_id', doc.id)} | Title: {data.get('title')} | Company: {data.get('company')} | "
                f"Status: {data.get('status')} | Match Score: {data.get('match_score', 'N/A')}% | "
                f"Applied: {data.get('applied_date', 'N/A')} | Skills: {', '.join(data.get('key_skills', []))}"
            )

        if not results:
            return "No job applications found matching the criteria in Firestore."

        return "Job Applications in Firestore:\n" + "\n".join(results)
    except Exception as e:
        return f"Error reading job applications from Firestore: {e}"


def add_job_application(
    title: str,
    company: str,
    location: str,
    status: str = "Applied",
    key_skills: list[str] | None = None,
    notes: str = "",
) -> str:
    """Adds or records a new job application in the Firestore database.

    Args:
        title: The job title (e.g. 'Senior Python Backend Engineer').
        company: The hiring company name.
        location: Work location (e.g. 'Remote' or 'San Francisco, CA').
        status: Application status (e.g. 'Applied', 'Saved', 'Interviewing'). Defaults to 'Applied'.
        key_skills: List of key technologies/skills required by the job.
        notes: Optional notes or resume customization details.

    Returns:
        Confirmation message with the created job ID.
    """
    try:
        db = _get_firestore_client()
        job_id = f"job-{int(datetime.datetime.now().timestamp())}"
        doc_ref = db.collection("job_applications").document(job_id)

        data = {
            "job_id": job_id,
            "title": title,
            "company": company,
            "location": location,
            "status": status,
            "match_score": 90,
            "applied_date": datetime.date.today().isoformat() if status == "Applied" else "",
            "key_skills": key_skills or [],
            "tailored_projects": [],
            "notes": notes,
        }
        doc_ref.set(data)
        return f"Successfully recorded job application '{title}' at '{company}' (ID: {job_id}, Status: {status}) in Firestore."
    except Exception as e:
        return f"Error adding job application to Firestore: {e}"


def update_job_status(job_id: str, new_status: str, notes: str = "") -> str:
    """Updates the status of an existing job application in Firestore.

    Args:
        job_id: The unique job application ID (e.g. 'job-101').
        new_status: The new status (e.g. 'Interviewing', 'Offer', 'Rejected').
        notes: Optional updated notes or feedback.

    Returns:
        Confirmation message.
    """
    try:
        db = _get_firestore_client()
        doc_ref = db.collection("job_applications").document(job_id)
        doc = doc_ref.get()

        if not doc.exists:
            return f"Job application ID '{job_id}' not found in Firestore."

        update_data = {"status": new_status}
        if notes:
            update_data["notes"] = notes
        if new_status == "Applied" and not doc.to_dict().get("applied_date"):
            update_data["applied_date"] = datetime.date.today().isoformat()

        doc_ref.update(update_data)
        return f"Successfully updated job application '{job_id}' status to '{new_status}' in Firestore."
    except Exception as e:
        return f"Error updating job status in Firestore: {e}"
