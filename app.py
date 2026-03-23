from flask import Flask, request, jsonify
from flask_cors import CORS
from analyzer import analyze_contract
from extractor import extract_text
from rag_service import chunk_text, retrieve_relevant_chunks, answer_with_context
from session_store import SessionStore
from persistence import save_chunks, load_chunks, delete_chunks
from config import MAX_FILE_SIZE, SESSION_TTL

app = Flask(__name__)
CORS(app)

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "png", "jpg", "jpeg"}
session_store = SessionStore(ttl_seconds=SESSION_TTL)

def get_extension(filename: str) -> str:
    if not filename or "." not in filename:
        return ""
    return filename.rsplit(".", 1)[1].lower()

@app.route("/analyze", methods=["POST"])
def analyze():
    uploaded = request.files.get("file")
    if not uploaded:
        return jsonify({"error": "No file uploaded"}), 400

    filename = uploaded.filename or ""
    if not filename:
        return jsonify({"error": "Empty filename"}), 400

    ext = get_extension(filename)
    if ext not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        return jsonify({"error": f"Unsupported file type. Allowed: {allowed}"}), 400

    language = request.form.get("language", "English")
    file_bytes = uploaded.read()

    if len(file_bytes) > MAX_FILE_SIZE:
        return jsonify({"error": f"File too large. Maximum size is 50MB."}), 413

    extracted = extract_text(file_bytes, ext)
    if not extracted.get("success"):
        return jsonify({"error": extracted.get("error", "Extraction failed")}), 500

    result = analyze_contract(
        text=extracted.get("text"),
        image_bytes=extracted.get("image_bytes"),
        image_mime=extracted.get("mime_type"),
        language=language,
    )
    if not result.get("success"):
        return jsonify({"error": result.get("error", "Analysis failed")}), 500

    response_data = result["data"]

    if extracted.get("text"):
        session = session_store.create(filename=filename, text=extracted["text"])
        response_data["chat"] = {
            "enabled": True,
            "session_id": session.session_id,
            "contract_id": session.contract_id,
            "expires_in_seconds": session_store.ttl_seconds,
        }
    else:
        response_data["chat"] = {
            "enabled": False,
            "reason": "Chat is only available for text-extracted documents.",
        }

    return jsonify(response_data)

@app.route("/chat", methods=["POST"])
def chat():
    session_store.cleanup_expired()
    body = request.get_json(silent=True) or {}
    session_id = (body.get("session_id") or "").strip()
    contract_id = (body.get("contract_id") or "").strip()
    question = (body.get("question") or "").strip()
    top_k = int(body.get("top_k", 4))

    if not session_id or not contract_id or not question:
        return jsonify({"error": "session_id, contract_id, and question are required."}), 400

    if top_k < 1 or top_k > 10:
        return jsonify({"error": "top_k must be between 1 and 10."}), 400

    session = session_store.get(session_id)
    if not session:
        return jsonify({"error": "Session not found or expired."}), 404

    if session.contract_id != contract_id:
        return jsonify({"error": "contract_id does not match this session."}), 400

    # Load chunks from disk or create new ones
    chunks = load_chunks(session.session_id)
    if not chunks:
        chunks = chunk_text(session.text)
        save_chunks(session.session_id, chunks)

    selected = retrieve_relevant_chunks(question=question, chunks=chunks, top_k=top_k)

    rag_result = answer_with_context(question=question, chunks=selected)
    if not rag_result.get("success"):
        return jsonify({"error": rag_result.get("error", "RAG chat failed")}), 500

    return jsonify({
        "session_id": session.session_id,
        "contract_id": session.contract_id,
        "question": question,
        "answer": rag_result["data"]["answer"],
        "citations": rag_result["data"]["citations"],
    })

@app.route("/session/end", methods=["POST"])
def end_session():
    body = request.get_json(silent=True) or {}
    session_id = (body.get("session_id") or "").strip()

    if not session_id:
        return jsonify({"error": "session_id is required."}), 400

    delete_chunks(session_id)
    ended = session_store.end(session_id)
    if not ended:
        return jsonify({"error": "Session not found."}), 404

    return jsonify({"success": True, "message": "Session ended."})

if __name__ == "__main__":
    app.run(debug=True, port=5000)