from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import pandas as pd
import os
import threading
from datetime import datetime

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(__file__)
CSV_PATH = os.path.join(BASE_DIR, "data.csv")
csv_lock = threading.Lock()

# Mini HTML form for testing
HTML_FORM = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Test Form</title>
</head>
<body>
<h2>Submit Your Details</h2>
<form id="testForm">
  Name: <input type="text" id="name" required><br><br>
  Email: <input type="email" id="email" required><br><br>
  Age: <input type="number" id="age" required><br><br>
  <button type="submit">Submit</button>
</form>
<p id="result"></p>

<script>
document.getElementById("testForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    name: document.getElementById("name").value,
    email: document.getElementById("email").value,
    age: parseInt(document.getElementById("age").value)
  };
  const res = await fetch("/submit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  document.getElementById("result").innerText = JSON.stringify(data, null, 2);
});
</script>
</body>
</html>
"""

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200

@app.route("/submit", methods=["POST"])
def submit():
    payload = request.get_json(force=True, silent=True)
    if not payload:
        return jsonify({"error": "Invalid JSON"}), 400

    name = (payload.get("name") or "").strip()
    email = (payload.get("email") or "").strip()
    age = payload.get("age", None)

    if not name or not email or age is None:
        return jsonify({"error": "name, email and age are required"}), 400

    try:
        age_val = int(age)
    except Exception:
        return jsonify({"error": "age must be a number"}), 400

    row = {
        "timestamp": datetime.utcnow().isoformat(),
        "name": name,
        "email": email,
        "age": age_val
    }

    try:
        with csv_lock:
            df = pd.DataFrame([row])
            if os.path.exists(CSV_PATH):
                df.to_csv(CSV_PATH, mode="a", header=False, index=False)
            else:
                df.to_csv(CSV_PATH, index=False)
    except Exception as e:
        return jsonify({"error": "failed to save", "details": str(e)}), 500

    return jsonify({"message": "Data saved", "row": row}), 201

from flask import send_from_directory

@app.route("/", methods=["GET"])
def index():
    return send_from_directory(".", "index.html")


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
