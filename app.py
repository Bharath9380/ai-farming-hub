import os
import random
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, jsonify

# 1. INITIALIZE APP FIRST (Must be before any decorators)
app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Treatment Database for AI Advisory
TREATMENTS = {
    "Healthy": "Maintain current care. No treatment needed.",
    "Leaf Blight": "Apply copper-based fungicides. Remove and destroy infected leaves.",
    "Fungal Infection": "Apply organic Neem oil and improve air circulation.",
    "Rust": "Apply sulfur-based spray. Avoid watering leaves directly."
}

# ---------- DATABASE SETUP ----------
def init_db():
    conn = sqlite3.connect("farming_data.db")
    cursor = conn.cursor()
    # Create table if it doesn't exist [cite: 37, 38]
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            soil INTEGER,
            temperature INTEGER,
            humidity INTEGER,
            irrigation TEXT,
            disease TEXT,
            confidence INTEGER,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- DASHBOARD ROUTE ----------
@app.route('/')
def dashboard():
    soil = random.randint(20, 60)
    temperature = random.randint(25, 35)
    humidity = random.randint(40, 80)
    irrigation = "ON" if soil < 30 else "OFF"
    
    return render_template(
        "index.html",
        soil=soil,
        temperature=temperature,
        humidity=humidity,
        irrigation=irrigation,
        advice="Ready for scan...",
        disease="Healthy",
        confidence=100
    )

# ---------- AJAX SCANNING ROUTE ----------
@app.route('/analyze_leaf', methods=['POST'])
def analyze_leaf():
    if 'leaf_image' not in request.files:
        return jsonify({"error": "No image data"}), 400
    
    # Simulated AI Analysis [cite: 51, 60]
    disease = random.choice(["Leaf Blight", "Fungal Infection", "Rust", "Healthy"])
    confidence = random.randint(80, 99)
    treatment = TREATMENTS.get(disease, "No specific treatment found.")

    # Log results to Database
    conn = sqlite3.connect("farming_data.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO sensor_data (soil, temperature, humidity, irrigation, disease, confidence, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (random.randint(30, 50), random.randint(25, 32), random.randint(50, 70), 
          "OFF", disease, confidence, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

    return jsonify({
        "disease": disease,
        "confidence": confidence,
        "advice": f"DIAGNOSIS: {disease}. TREATMENT: {treatment}"
    })

@app.route('/history')
def history():
    conn = sqlite3.connect("farming_data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sensor_data ORDER BY id DESC LIMIT 20")
    rows = cursor.fetchall()
    conn.close()
    return render_template("history.html", rows=rows)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)