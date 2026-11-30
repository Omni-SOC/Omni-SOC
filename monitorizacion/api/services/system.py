import os
import shutil
import time


def get_cpu_usage():
    def read_cpu():
        with open("/proc/stat", "r") as file:
            values = list(map(int, file.readline().split()[1:]))

        idle = values[3] + values[4]
        total = sum(values)

        return total, idle

    total1, idle1 = read_cpu()
    time.sleep(1)
    total2, idle2 = read_cpu()

    total = total2 - total1
    idle = idle2 - idle1

    if total == 0:
        return 0

    return round((1 - idle / total) * 100, 1)


def get_memory_usage():
    memory = {}

    with open("/proc/meminfo", "r") as file:
        for line in file:
            name, value = line.split(":", 1)
            memory[name] = int(value.strip().split()[0])

    total = memory["MemTotal"]
    available = memory["MemAvailable"]
    used = total - available

    return {
        "total_mb": round(total / 1024),
        "used_mb": round(used / 1024),
        "available_mb": round(available / 1024),
        "usage_percent": round(used / total * 100, 1)
    }


def get_disk_usage():
    disk = shutil.disk_usage("/")

    return {
        "total_gb": round(disk.total / (1024 ** 3), 1),
        "used_gb": round(disk.used / (1024 ** 3), 1),
        "free_gb": round(disk.free / (1024 ** 3), 1),
        "usage_percent": round(disk.used / disk.total * 100, 1)
    }


def get_system_info():
    return {
        "cpu": {
            "usage_percent": get_cpu_usage()
        },
        "memory": get_memory_usage(),
        "disk": get_disk_usage(),
        "processors": os.cpu_count()
    }
