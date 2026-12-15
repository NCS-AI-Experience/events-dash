from flask import Flask, render_template, request, jsonify, redirect
from database import init_db, create_event, get_events, track_event_visit
from database import register_external_event
from urllib.parse import urlparse
from database import track_external_event_visit
from database import get_external_events

app = Flask(__name__)
init_db()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/admin")
def admin():
    return render_template("admin.html")


@app.route("/api/events", methods=["POST"])
def add_event():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    required_fields = [
        "title",
        "organiser",
        "start_date",
        "format",
        "fee",
        "description"
    ]

    for field in required_fields:
        if not isinstance(data.get(field), str) or not data[field].strip():
            return jsonify({
                "error": f"{field} is required"
            }), 400

    event_id = create_event(data)

    return jsonify({
        "success": True,
        "message": "Event created successfully",
        "event_id": event_id
    }), 201

@app.route("/api/events", methods=["GET"])
def list_events():
    return jsonify(get_events())

@app.route("/qr/<int:event_id>")
def track_qr(event_id):
    registration_url = track_event_visit(event_id)

    if not registration_url:
        return jsonify({"error": "Event or registration URL not found"}), 404

    return redirect(registration_url, code=302)


@app.route("/api/external-events", methods=["POST"])
def add_external_event():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    title = data.get("title")
    category = data.get("category")
    registration_url = data.get("registration_url")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Title is required"}), 400

    if category not in ("local", "global"):
        return jsonify({"error": "Invalid category"}), 400

    if not isinstance(registration_url, str):
        return jsonify({"error": "Registration URL is required"}), 400

    parsed_url = urlparse(registration_url)

    if parsed_url.scheme not in ("http", "https") or not parsed_url.hostname:
        return jsonify({"error": "Invalid registration URL"}), 400

    event = register_external_event(
        title.strip(),
        category,
        registration_url
    )

    return jsonify(event), 200

@app.route("/qr/external/<int:event_id>")
def track_external_qr(event_id):
    registration_url = track_external_event_visit(event_id)

    if not registration_url:
        return jsonify({"error": "Event not found"}), 404

    return redirect(registration_url, code=302)


@app.route("/api/external-events", methods=["GET"])
def list_external_events():
    return jsonify(get_external_events())


@app.route("/admin/analytics")
def analytics():
    return render_template("analytics.html")

if __name__ == "__main__":
    app.run(debug=True, port=5001)
