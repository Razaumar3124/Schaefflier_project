# src/utils/vector_store.py

from typing import List, Dict
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_huggingface.embeddings import HuggingFaceEmbeddings

_embeddings = HuggingFaceEmbeddings(
    model="sentence-transformers/all-MiniLM-L6-v2"
)

_vector_store = Chroma(
    embedding_function=_embeddings,
    persist_directory="Sw_vector_db",
    collection_name="changes_store",
)


def store_solution_vector(
    *,
    error_messages: List[str],
    solutions: List[Dict],
    metadata: Dict,
) -> None:
    """
    Stores ONE vector:
    - Full error context (verbatim)
    - Full multi-file solution
    """

    parts: list[str] = []

    # -----------------------------
    # ERROR CONTEXT
    # -----------------------------
    if error_messages:
        parts.append("[ERROR_CONTEXT]")
        for msg in error_messages:
            parts.append(msg)

    # -----------------------------
    # SOLUTION CONTEXT
    # -----------------------------
    parts.append("[SOLUTION_CHANGES]")

    for sol in solutions:
        parts.append(f"File: {sol['filename']}")
        for line in sol["changes"]:
            if line and line.strip():
                parts.append(f"- {line}")

    page_content = "\n".join(parts).strip()

    if not page_content:
        return  # nothing useful

    doc = Document(
        page_content=page_content,
        metadata=metadata,
    )

    _vector_store.add_documents([doc])
