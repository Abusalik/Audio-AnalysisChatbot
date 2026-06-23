"""Main Flask application for the Audio Analysis Chatbot."""

import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from audio_processor import AudioProcessor, SUPPORTED_EXTENSIONS
from dataset_manager import DatasetManager
from nlp_engine import NLPEngine

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50 MB
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)

audio_processor = AudioProcessor()
nlp_engine = NLPEngine()
dataset_manager = DatasetManager(data_dir=str(BASE_DIR / "data"))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/documents", methods=["GET"])
def list_documents():
    return jsonify({"documents": dataset_manager.list_documents()})


@app.route("/api/documents/<doc_id>", methods=["GET"])
def get_document(doc_id):
    document = dataset_manager.get_document(doc_id)
    if not document:
        return jsonify({"error": "Document not found"}), 404
    return jsonify(document)


@app.route("/api/documents/<doc_id>", methods=["DELETE"])
def delete_document(doc_id):
    if dataset_manager.delete_document(doc_id):
        return jsonify({"success": True})
    return jsonify({"error": "Document not found"}), 404


@app.route("/api/upload", methods=["POST"])
def upload_audio():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "No file selected"}), 400

    filename = secure_filename(file.filename)
    ext = os.path.splitext(filename)[1].lower()
    if ext not in SUPPORTED_EXTENSIONS:
        return jsonify({
            "error": f"Unsupported format. Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        }), 400

    save_path = UPLOAD_DIR / filename
    file.save(save_path)

    try:
        transcription = audio_processor.transcribe(str(save_path))
        transcript = transcription["transcript"]

        if not transcript:
            return jsonify({
                "error": "Could not detect speech in the audio. Try a clearer recording."
            }), 422

        analysis = nlp_engine.analyze(transcript)
        doc_id = dataset_manager.save_document(filename, transcript, analysis)

        return jsonify({
            "id": doc_id,
            "filename": filename,
            "transcript": transcript,
            "analysis": analysis,
            "duration_seconds": transcription["duration_seconds"],
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500
    finally:
        if save_path.exists():
            save_path.unlink()


@app.route("/api/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True) or {}
    question = (payload.get("question") or "").strip()
    doc_id = payload.get("document_id")

    if not question:
        return jsonify({"error": "Question is required"}), 400
    if not doc_id:
        return jsonify({"error": "document_id is required"}), 400

    document = dataset_manager.get_document(doc_id)
    if not document:
        return jsonify({"error": "Document not found"}), 404

    context = {
        "transcript": document.get("transcript", ""),
        "analysis": document.get("analysis", {}),
        "duration_seconds": document.get("analysis", {}).get("duration_seconds"),
    }
    answer = nlp_engine.answer_question(question, context)

    return jsonify({
        "question": question,
        "answer": answer,
        "document_id": doc_id,
    })


@app.route("/api/search", methods=["GET"])
def search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"results": []})
    return jsonify({"results": dataset_manager.search_documents(query)})


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
