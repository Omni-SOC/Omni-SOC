import subprocess


def get_service_status(name):
    result = subprocess.run(
        ["systemctl", "is-active", name],
        capture_output=True,
        text=True,
        timeout=3
    )

    return result.stdout.strip()


def get_services():
    names = ["apache2", "suricata", "fail2ban"]

    services = []

    for name in names:
        services.append({
            "name": name,
            "status": get_service_status(name)
        })

    return services
