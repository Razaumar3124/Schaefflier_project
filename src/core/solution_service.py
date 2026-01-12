from typing import Dict, Any
from src.utils.retrieve_solution import (
    extract_error_from_report_html,
    _parse_solution_changes,
)
from src.utils.vector_store import _vector_store


def get_solution_options_from_html(html: str) -> Dict[str, Any]:
    if not html or not isinstance(html, str):
        raise ValueError("Expected non-empty HTML string")

    error_text = extract_error_from_report_html(html)

    results = _vector_store.similarity_search_with_score(
        query=error_text,
        k=2,
    )

    options = {}
    idx = 1

    for doc, score in results:
        parsed = _parse_solution_changes(doc.page_content)
        if not parsed:
            continue

        options[f"solution{idx}"] = {
            "score": float(score),
            "files": parsed,
        }
        idx += 1

    return {"options": options}
    # return "hello"
