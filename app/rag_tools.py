import vertexai
from vertexai.preview import rag

CORPUS_NAME = "projects/113237758331/locations/us-west1/ragCorpora/4611686018427387904"


def consult_rag_corpus(query: str) -> str:
    """Searches the candidate master resume and GitHub projects corpus for matching qualifications and projects.

    Args:
        query: What to look up (e.g. 'Python FastAPI microservices' or 'BigQuery ELT data pipeline').

    Returns:
        Matched resume and GitHub project passages or a note if none was found.
    """
    try:
        vertexai.init(project="qwiklabs-gcp-04-6f9c26526ab4", location="us-west1")
        resp = rag.retrieval_query(
            text=query,
            rag_resources=[rag.RagResource(rag_corpus=CORPUS_NAME)],
            rag_retrieval_config=rag.RagRetrievalConfig(top_k=5),
        )
        contexts = getattr(resp.contexts, "contexts", [])
        passages = [c.text.strip() for c in contexts if getattr(c, "text", "").strip()]
        return "\n\n---\n\n".join(passages) or "No relevant passages found in RAG corpus."
    except Exception as e:
        return f"RAG corpus retrieval error: {e}"
