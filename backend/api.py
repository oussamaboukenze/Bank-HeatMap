import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from backend import repository as repo

load_dotenv()

app = Flask(__name__)

@app.errorhandler(Exception)
def handle_exception(e):
    import traceback
    traceback.print_exc()
    return jsonify({"error": str(e)}), 500

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

@app.get("/cities")
def cities():
    return jsonify(repo.list_cities())

@app.get("/agencies")
def agencies():
    limit = int(request.args.get("limit", 200))
    return jsonify(repo.list_agencies(limit))

@app.get("/agencies/filter")
def agencies_filter():
    city = request.args.get("city")
    city = None if city in (None, "", "all") else city
    min_score = request.args.get("min_score")
    max_score = request.args.get("max_score")
    min_score = None if min_score in (None, "") else float(min_score)
    max_score = None if max_score in (None, "") else float(max_score)
    return jsonify(repo.filter_agencies(city, min_score, max_score))

@app.post("/agencies")
def create_agency():
    payload = request.json
    return jsonify(repo.create_agency(payload))

@app.put("/agencies/<agency_id>")
def update_agency(agency_id):
    payload = request.json
    return jsonify(repo.update_agency(agency_id, payload))

@app.delete("/agencies/<agency_id>")
def delete_agency(agency_id):
    return jsonify(repo.delete_agency(agency_id))

@app.get("/dashboard")
def dashboard():
    return jsonify(repo.dashboard_stats())

if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", "5000"))
    app.run(host=host, port=port, debug=True)
