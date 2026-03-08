import sqlite3
import json
from pathlib import Path

DB_PATH = Path(r"C:/Users/Sifat/Desktop/VS_Chatbot/database/viridiscan.db")

def search_db(user_query: str):
    if not user_query:
        return None

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Better readability
    cursor = conn.cursor()

    # Performance optimization
    cursor.execute("PRAGMA foreign_keys = ON;")

    q = f"%{user_query.lower()}%"

    cursor.execute("""
        SELECT 
            p.name AS plant_name,
            d.id AS disease_id,
            d.name AS disease_name,
            d.cause,
            d.symptoms,
            d.treatment,
            d.prevention,
            d.severity,
            d.disease_type,
            m.name AS medicine_name,
            m.active_ingredient,
            m.category,
            m.dosage,
            m.frequency,
            m.application,
            m.safety_interval
        FROM diseases d
        JOIN plants p ON d.plant_id = p.id
        LEFT JOIN medicines m ON d.id = m.disease_id
        WHERE LOWER(p.name) LIKE ?
           OR LOWER(d.name) LIKE ?
           OR LOWER(m.name) LIKE ?
           OR LOWER(m.active_ingredient) LIKE ?
           OR LOWER(m.category) LIKE ?
        ORDER BY p.name, d.name
    """, (q, q, q, q, q))

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return None

    # Group by disease to avoid duplication
    diseases = {}

    for row in rows:
        disease_key = (row["plant_name"], row["disease_name"])

        if disease_key not in diseases:
            diseases[disease_key] = {
                "plant": row["plant_name"],
                "disease": row["disease_name"],
                "cause": row["cause"],
                "symptoms": safe_json(row["symptoms"]),
                "treatment": safe_json(row["treatment"]),
                "prevention": row["prevention"],
                "severity": row["severity"],
                "disease_type": row["disease_type"],
                "medicines": []
            }

        # Add medicine if exists
        if row["medicine_name"]:
            diseases[disease_key]["medicines"].append({
                "name": row["medicine_name"],
                "active_ingredient": row["active_ingredient"],
                "category": row["category"],
                "dosage": row["dosage"],
                "frequency": row["frequency"],
                "application": row["application"],
                "safety_interval": row["safety_interval"]
            })

    # Build clean context string
    context_parts = []

    for data in diseases.values():
        section = []
        section.append(f"Plant: {data['plant']}")
        section.append(f"Disease: {data['disease']}")

        if data["disease_type"]:
            section.append(f"Disease Type: {data['disease_type']}")

        if data["cause"]:
            section.append(f"Cause: {data['cause']}")

        if data["severity"]:
            section.append(f"Severity: {data['severity']}")

        if data["symptoms"]:
            section.append(f"Symptoms: {data['symptoms']}")

        if data["treatment"]:
            section.append(f"Treatment: {data['treatment']}")

        if data["prevention"]:
            section.append(f"Prevention: {data['prevention']}")

        if data["medicines"]:
            section.append("Medicines:")
            for med in data["medicines"]:
                med_info = (
                    f"- {med['name']} "
                    f"(Active: {med['active_ingredient']}, "
                    f"Category: {med['category']}, "
                    f"Dosage: {med['dosage']}, "
                    f"Frequency: {med['frequency']}, "
                    f"Application: {med['application']}, "
                    f"Safety Interval: {med['safety_interval']})"
                )
                section.append(med_info)

        section.append("-" * 40)
        context_parts.append("\n".join(section))

    return "\n\n".join(context_parts)


def safe_json(value):
    """Safely parse JSON fields stored as text."""
    if not value:
        return None
    try:
        return ", ".join(json.loads(value)) if value.startswith("[") else value
    except Exception:
        return value