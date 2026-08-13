import time
import vertexai
from vertexai.preview import rag
from vertexai.preview.rag.utils import resources as rr

PROJECT_ID = "qwiklabs-gcp-04-6f9c26526ab4"
LOCATION = "us-central1"  # Serverless RAG mode is us-central1 only
GCS_PATH = "gs://adk-code-bucket-qwiklabs-gcp-04-6f9c26526ab4/rag/master_resume.txt"

PARSING_PROMPT = (
    "Extract all candidate resume information, skills, qualifications, and GitHub project details. "
    "Output clean, structured prose."
)


def create_and_index_corpus():
    print(f"Initializing Vertex AI RAG Engine in project '{PROJECT_ID}', location '{LOCATION}'...")
    vertexai.init(project=PROJECT_ID, location=LOCATION)

    # 1. Enable serverless mode for ragEngineConfig in us-central1
    cfg_name = f"projects/{PROJECT_ID}/locations/{LOCATION}/ragEngineConfig"
    print("Setting RAG Engine configuration to Serverless mode...")
    try:
        rag.update_rag_engine_config(
            rag_engine_config=rag.RagEngineConfig(
                name=cfg_name,
                rag_managed_db_config=rag.RagManagedDbConfig(mode=rr.Serverless()),
            )
        )
    except Exception as e:
        print(f"Notice during ragEngineConfig update: {e}")

    # 2. Create serverless RAG corpus
    print("Creating Vertex AI RAG corpus...")
    corpus = rag.create_corpus(
        display_name="job-app-github-rag",
        embedding_model_config=rag.EmbeddingModelConfig(
            publisher_model="publishers/google/models/text-embedding-005"
        ),
    )
    corpus_name = corpus.name
    print(f"SUCCESS: RAG Corpus Created! Name: {corpus_name}")

    # 3. Import and index document
    print(f"Importing and indexing document from GCS ({GCS_PATH})...")
    resp = rag.import_files(
        corpus_name=corpus_name,
        paths=[GCS_PATH],
        transformation_config=rag.TransformationConfig(
            chunking_config=rag.ChunkingConfig(chunk_size=512, chunk_overlap=100)
        ),
        llm_parser=rag.LlmParserConfig(
            model_name="gemini-2.5-flash",
            custom_parsing_prompt=PARSING_PROMPT,
        ),
    )
    print(f"SUCCESS: Imported {resp.imported_rag_files_count} file(s) into RAG corpus!")

    return corpus_name


if __name__ == "__main__":
    create_and_index_corpus()
