import json
from collections import deque

LOG_FILE = "/var/log/suricata/eve.json"


def get_alerts(limit=20):
    alerts = []

    try:
        # Leemos solamente las últimas 500 líneas
        with open(LOG_FILE, "r", encoding="utf-8") as file:
            lines = deque(file, maxlen=500)

        # Procesamos primero los eventos más recientes
        for line in reversed(lines):
            try:
                event = json.loads(line)

                if event.get("event_type") != "alert":
                    continue

                alert = event.get("alert", {})

                alerts.append({
                    "timestamp": event.get("timestamp"),
                    "src_ip": event.get("src_ip"),
                    "dest_ip": event.get("dest_ip"),
                    "protocol": event.get("proto"),
                    "signature": alert.get("signature"),
                    "signature_id": alert.get("signature_id"),
                    "category": alert.get("category"),
                    "severity": alert.get("severity"),
                    "action": alert.get("action")
                })

                if len(alerts) >= limit:
                    break

            except (json.JSONDecodeError, TypeError):
                continue

    except (OSError, PermissionError):
        return []

    return alerts
