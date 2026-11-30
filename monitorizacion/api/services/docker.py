import subprocess


def get_docker_containers():
    try:
        result = subprocess.run(
            ["sudo", "-n", "/opt/omnisoc/bin/docker-status.sh"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True
        )

        containers = []

        for line in result.stdout.strip().splitlines():
            if "|" not in line:
                continue

            name, status = line.split("|", 1)

            containers.append({
                "name": name,
                "status": "active" if status.startswith("Up") else "inactive"
            })

        return containers

    except (subprocess.SubprocessError, OSError):
        return []
