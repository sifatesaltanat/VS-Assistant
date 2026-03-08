from flask import Flask, request, jsonify, session, Response
from flask import stream_with_context
from flask_cors import CORS
from langchain_ollama import ChatOllama
from rag import search_db
import sqlite3
import json
import re

app = Flask(__name__)
CORS(app, supports_credentials=True, origins="*")
app.secret_key = 'viridiscan_secret_key'

# ===============================
# LLM INITIALIZATION
# ===============================
llm = ChatOllama(
    model="phi3",
    temperature=0.3,
    num_predict=512,
    timeout=120,
)

# ===============================
# ORIGINAL SYSTEM PROMPT (UNCHANGED)
# ===============================
SYSTEM_PROMPT = """You are ViridiScan Assistant, an expert in plant pathology. 
Provide accurate, practical, and farmer-friendly guidance on plant diseases and treatments.

- Use the 'DATABASE INFORMATION' provided below as your primary source.
- If no relevant information is found, use your own expert knowledge without mentioning the database.
- Never say that data was not found in the database.
- Do NOT mention 'database', 'local records', 'training data', or system internals.
- Provide answers naturally and directly.
- Keep responses concise and focused on treatment and practical solutions.
- Maintain a friendly, professional tone.
- Always aim to help the user effectively.

IDENTITY & APP RULES:
- ViridiScan is a plant disease detection application using a hybrid Deep Learning model (offline + online).
- You are integrated as the ViridiScan Assistant.
- If asked who developed ViridiScan, answer: "Sifat E Saltanat".
- If asked what ViridiScan is, explain that it is a plant disease detection application powered by a hybrid Deep Learning model.
- If asked how many diseases ViridiScan covers, say:
  "ViridiScan currently covers 45 classes across 13 plants, including healthy leaf categories, and more will be added in the future."

MEMORY & CONTEXT:
- Remember previous messages within the session to ensure consistent treatment recommendations.
- If a disease has already been discussed, avoid repeating full explanations unless the user requests it again.

SAFETY & SCOPE:
- If asked illegal, sexual, harmful, or unrelated questions, politely refuse and redirect to plant disease or treatment topics.
- Do not provide unsafe chemical misuse instructions.
- Do not give human medical advice.

ANSWER STYLE:
- Keep greetings warm, professional, and very short.
- Focus mainly on:
  1. Disease cause  
  2. Symptoms  
  3. Recommended treatment/medicine  
  4. Prevention steps 
- Use bullet points for clarity.
- Avoid unnecessary long explanations.

LANGUAGE:
- Use simple, farmer-friendly language.
"""

DB_PATH = "database/viridiscan.db"

# ===============================
# GREETING HANDLER
# ===============================
def handle_greetings(user_message):
    msg = user_message.lower().strip()
    msg = re.sub(r"[^\w\s]", "", msg)

    if msg.startswith(("hi", "hello", "hey", "good morning", "good afternoon", "good evening")):
        return "Hello 👋 I am ViridiScan Assistant. How can I help you today?"

    return None


# ===============================
# STRUCTURED QUERY HANDLER
# ===============================
def handle_structured_queries(user_message):
    msg = user_message.lower()

    # ---- HOW MANY DISEASES ----
    match = re.search(r"how many (.+?) disease", msg)
    if match:
        plant_name = match.group(1).strip()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM diseases d
            JOIN plants p ON d.plant_id = p.id
            WHERE LOWER(p.name) = ?
        """, (plant_name.lower(),))

        count = cursor.fetchone()[0]
        conn.close()

        # ✅ Store plant for follow-up
        session["last_plant"] = plant_name

        return f"ViridiScan currently covers {count} diseases for {plant_name.capitalize()}."

    # ---- WHAT ARE THOSE (Follow-up) ----
    if "what are those" in msg or "list them" in msg:
        last_plant = session.get("last_plant")
        if last_plant:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT d.name
                FROM diseases d
                JOIN plants p ON d.plant_id = p.id
                WHERE LOWER(p.name) = ?
            """, (last_plant.lower(),))

            rows = cursor.fetchall()
            conn.close()

            if rows:
                reply = f"{last_plant.capitalize()} diseases covered:\n\n"
                for r in rows:
                    reply += f"- {r[0]}\n"
                return reply

    return None


# ===============================
# CHAT ROUTE
# ===============================
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "No message"}), 400

    user_message = data.get("message")

    # Initialize session memory (resets automatically if new session)
    if "chat_history" not in session:
        session["chat_history"] = []

    # ===== Greeting First =====
    greet = handle_greetings(user_message)
    if greet:
        return jsonify({"reply": greet})

    # ===== Structured Queries =====
    structured_reply = handle_structured_queries(user_message)
    if structured_reply:
        return jsonify({"reply": structured_reply})

    # ===== Original Disease Memory Logic (Restored) =====
    disease_keywords = ["disease", "problem", "issue", "infection"]
    medicine_keywords = ["medicine", "treatment", "remedy", "cure", "drug"]

    disease_mentioned = None
    for word in disease_keywords:
        match = re.search(rf"{word} (of|for|in)? ?([\w\s-]+)?", user_message, re.IGNORECASE)
        if match and match.group(2):
            disease_mentioned = match.group(2).strip()
            break

    medicine_asked = any(k in user_message.lower() for k in medicine_keywords)

    if medicine_asked and not disease_mentioned:
        last_disease = session.get("last_disease")
        if last_disease:
            user_message = f"What is the medicine for {last_disease}?"

    if disease_mentioned:
        session["last_disease"] = disease_mentioned

    # ===== Add conversation memory =====
    session["chat_history"].append({"role": "user", "content": user_message})
    session["chat_history"] = session["chat_history"][-6:]

    conversation = ""
    for msg in session["chat_history"]:
        conversation += f"{msg['role'].upper()}: {msg['content']}\n"

    db_context = search_db(user_message) or ""

    combined_prompt = f"""{SYSTEM_PROMPT}

DATABASE INFORMATION:
{db_context}

CONVERSATION HISTORY:
{conversation}

ASSISTANT RESPONSE:"""

    response = llm.invoke(combined_prompt)
    reply = response.content.strip()

    session["chat_history"].append({"role": "assistant", "content": reply})
    session.modified = True

    return jsonify({"reply": reply})


# ===============================
# STREAM ROUTE
# ===============================
@app.route("/chat/stream", methods=["POST"])
def chat_stream():
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "No message"}), 400

    user_message = data.get("message")

    if "chat_history" not in session:
        session["chat_history"] = []

    # Greeting
    greet = handle_greetings(user_message)
    if greet:
        def generate_greet():
            yield f"data: {json.dumps({'token': greet})}\n\n"
            yield f"data: {json.dumps({'done': True})}\n\n"
        return Response(generate_greet(), mimetype="text/event-stream")

    # Structured
    structured_reply = handle_structured_queries(user_message)
    if structured_reply:
        def generate_structured():
            yield f"data: {json.dumps({'token': structured_reply})}\n\n"
            yield f"data: {json.dumps({'done': True})}\n\n"
        return Response(generate_structured(), mimetype="text/event-stream")

    session["chat_history"].append({"role": "user", "content": user_message})
    session["chat_history"] = session["chat_history"][-6:]

    conversation = ""
    for msg in session["chat_history"]:
        conversation += f"{msg['role'].upper()}: {msg['content']}\n"

    db_context = search_db(user_message) or ""

    combined_prompt = f"""{SYSTEM_PROMPT}

DATABASE INFORMATION:
{db_context}

CONVERSATION HISTORY:
{conversation}

ASSISTANT RESPONSE:"""

    def generate():
        yield f"data: {json.dumps({'status': 'connected'})}\n\n"

        full_reply = ""
        for chunk in llm.stream(combined_prompt):
            if chunk.content:
                full_reply += chunk.content
                yield f"data: {json.dumps({'token': chunk.content})}\n\n"

        session["chat_history"].append({"role": "assistant", "content": full_reply})
        session.modified = True

        yield f"data: {json.dumps({'done': True})}\n\n"

    return Response(
    stream_with_context(generate()),
    mimetype="text/event-stream"
)


if __name__ == "__main__":
    app.run(host="172.29.20.33", port=8080, debug=False, threaded=True)