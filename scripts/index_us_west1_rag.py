import vertexai
from vertexai.preview import rag

PROJECT_ID = "qwiklabs-gcp-04-6f9c26526ab4"
LOCATION = "us-west1"
CORPUS_NAME = "projects/113237758331/locations/us-west1/ragCorpora/4611686018427387904"
GCS_PATH = "gs://adk-code-bucket-qwiklabs-gcp-04-6f9c26526ab4/rag/master_resume.txt"

PARSING_PROMPT = (
    "Extract candidate resume information, skills, qualifications, and GitHub project details. "
    "Output clean, self-contained prose."
)

vertexai.init(project=PROJECT_ID, location=LOCATION)

print(f"Importing {GCS_PATH} into corpus {CORPUS_NAME}...")
resp = rag.import_files(
    corpus_name=CORPUS_NAME,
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
