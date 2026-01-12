# src/utils/retrieve_solution.py

import json
import re
from typing import Dict, Any, List

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_huggingface.embeddings import HuggingFaceEmbeddings

load_dotenv()

# ------------------ Vector Store ------------------

_embeddings = HuggingFaceEmbeddings(
    model="sentence-transformers/all-MiniLM-L6-v2"
)

_vector_store = Chroma(
    embedding_function=_embeddings,
    persist_directory="Sw_vector_db",
    collection_name="changes_store",
)

# ------------------ Helpers ------------------

def extract_error_from_report_html(html: str) -> str:
    """
    Extract compiler/runtime errors embedded inside report.html
    """
    match = re.search(
        r"// begin-report-data\s*(\{.*?\})\s*// end-report-data",
        html,
        re.DOTALL,
    )

    if not match:
        raise ValueError("report.html does not contain embedded report-data")

    report_json = json.loads(match.group(1))
    diagnostics = report_json.get("diagnostics", [])

    errors: List[str] = []

    for diag in diagnostics:
        for detail in diag.get("problemDetails", []):
            text = detail.get("text")
            if text:
                errors.append(text.strip())

    if not errors:
        raise ValueError("No problemDetails.text found")

    return "\n\n".join(errors)


def _parse_solution_changes(page_content: str) -> List[Dict[str, Any]]:
    """
    Parse [SOLUTION_CHANGES] block into structured solution output
    """
    if "[SOLUTION_CHANGES]" not in page_content:
        return []

    block = page_content.split("[SOLUTION_CHANGES]", 1)[1]

    solutions: List[Dict[str, Any]] = []
    current_file = None
    current_changes: List[str] = []

    for line in block.splitlines():
        line = line.strip()

        if not line:
            continue

        if line.startswith("File:"):
            if current_file and current_changes:
                solutions.append(
                    {
                        "filename": current_file,
                        "changes": current_changes,
                    }
                )

            current_file = line.replace("File:", "").strip()
            current_changes = []

        elif line.startswith("- "):
            current_changes.append(line[2:])

    # flush last file
    if current_file and current_changes:
        solutions.append(
            {   
                "filename": current_file,
                "changes": current_changes,
            }
        )

    return solutions


# ------------------ Public API ------------------

def suggest_solution_from_report(html: str) -> Dict[str, Any]:
    """
    Retrieve top-k solutions from vector DB and return them
    as solution1, solution2, ...
    """
    error_text = extract_error_from_report_html(html)

    results = _vector_store.similarity_search_with_score(
        query=error_text,
        k=2,
    )

    if not results:
        return {
            "success": "done",
            "options": {},
        }

    options: Dict[str, List[Dict[str, Any]]] = {}
    solution_index = 1

    for doc, score in results:
        parsed_solution = _parse_solution_changes(doc.page_content)

        if not parsed_solution:
            continue

        options[f"solution{solution_index}"] = parsed_solution
        solution_index += 1

    return json.dumps(
        {
            "options": options,
        }
    )
