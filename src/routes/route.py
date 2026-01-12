# src/routes/route.py

from flask import Blueprint, request, jsonify
from src.utils.vector_store import store_solution_vector
from src.utils.retrieve_solution import suggest_solution_from_report
import traceback
from src.core.solution_service import get_solution_options_from_html

router = Blueprint("error_changes", __name__, url_prefix="/api")


@router.route("/save-solution-changes", methods=["POST"])
def save_solution_changes():
    try:
        raw = request.get_json()

        if not isinstance(raw, list):
            return jsonify({
                "status": "error",
                "message": "Expected a list of payload objects"
            }), 400

        # -----------------------------
        # 1️⃣ Aggregate ALL error messages (verbatim)
        # -----------------------------
        error_messages: list[str] = []

        for obj in raw:
            for err in obj.get("errorDetails", []):
                msg = err.get("message")
                if msg and msg.strip():
                    error_messages.append(msg)

        # -----------------------------
        # 2️⃣ Aggregate ALL solutions
        # -----------------------------
        solution_blocks: list[dict] = []

        for obj in raw:
            file_name = obj.get("fileName")
            modified_functions = obj.get("modifiedFunctions", [])

            for mf in modified_functions:
                after_lines = mf.get("linesAfterChanges")
                if after_lines:
                    solution_blocks.append({
                        "filename": file_name,
                        "changes": after_lines,
                    })

        if not solution_blocks:
            return jsonify({
                "status": "error",
                "message": "No solution changes found to store"
            }), 400

        # -----------------------------
        # 3️⃣ Build metadata (FILTERING ONLY)
        # -----------------------------
        project_names = set()
        languages = set()
        file_names = set()
        developer_ids = set()

        for obj in raw:
            if obj.get("projectName"):
                project_names.add(obj["projectName"])
            if obj.get("language"):
                languages.add(obj["language"])
            if obj.get("fileName"):
                file_names.add(obj["fileName"])
            if obj.get("developerId"):
                developer_ids.add(obj["developerId"])

        metadata = {
            "projectName": ",".join(sorted(project_names)),
            "languages": ",".join(sorted(languages)),
            "fileNames": ",".join(sorted(file_names)),
            "developerIds": ",".join(sorted(developer_ids)),
        }

        # -----------------------------
        # 4️⃣ Store ONE vector (atomic solution)
        # -----------------------------
        store_solution_vector(
            error_messages=error_messages,
            solutions=solution_blocks,
            metadata=metadata,
        )

        return jsonify({
            "status": "ok",
            "stored": 1,
            "errors_count": len(error_messages),
            "files_changed": len(solution_blocks),
        }), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "message": str(e),
        }), 500


@router.route("/get-solution-options", methods=["POST"])
def get_solution_options():
    try:
        html = request.get_data(as_text=True)

        if not html:
            return jsonify({"error": "Empty report.html"}), 400

        result = get_solution_options_from_html(html)

        return jsonify(result), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify(
            {
                "status": "error",
                "error": str(e),
            }
        ), 500
