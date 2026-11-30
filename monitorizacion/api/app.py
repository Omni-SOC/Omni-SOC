from flask import Flask, jsonify
from datetime import datetime, timezone

from routes.services import services_bp
from routes.system import system_bp
from routes.alerts import alerts_bp

app = Flask(__name__)

app.register_blueprint(services_bp)
app.register_blueprint(system_bp)
app.register_blueprint(alerts_bp)


@app.route("/api/health")
def health():
    return jsonify({
        "project": "Omni-SOC",
        "component": "Monitoring API",
        "status": "online",
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


@app.route("/api")
def index():
    return jsonify({
        "name": "Omni-SOC Monitoring API",
        "version": "1.0.0",
        "endpoints": [
            "/api/health",
            "/api/services",
            "/api/system",
            "/api/alerts"
        ]
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
