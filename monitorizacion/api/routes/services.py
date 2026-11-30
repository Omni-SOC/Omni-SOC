from flask import Blueprint, jsonify

from services.systemd import get_services
from services.docker import get_docker_containers

services_bp = Blueprint("services", __name__)


@services_bp.route("/api/services")
def services():
    system_services = get_services()
    docker_containers = get_docker_containers()

    return jsonify({
        "services": system_services,
        "containers": docker_containers
    })
