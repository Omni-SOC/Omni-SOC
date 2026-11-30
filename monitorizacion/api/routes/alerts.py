from flask import Blueprint, jsonify

from services.alerts import get_alerts

alerts_bp = Blueprint("alerts", __name__)


@alerts_bp.route("/api/alerts")
def alerts():
    data = get_alerts()

    return jsonify({
        "total": len(data),
        "alerts": data
    })
