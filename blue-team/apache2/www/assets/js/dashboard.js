const servicesList = {
    "apache2": "Apache2",
    "suricata": "Suricata IDS",
    "fail2ban": "Fail2ban",
    "single-node-wazuh.manager-1": "Wazuh Manager",
    "single-node-wazuh.indexer-1": "Wazuh Indexer",
    "single-node-wazuh.dashboard-1": "Wazuh Dashboard"
};

async function getData(endpoint) {
    const response = await fetch(endpoint, {
        cache: "no-store",
        signal: AbortSignal.timeout(8000)
    });

    if (!response.ok) {
        throw new Error("Error HTTP " + response.status);
    }

    return response.json();
}

function updateMetric(id, value) {
    document.getElementById(id).textContent =
        Number.isFinite(value) ? value.toFixed(1) + "%" : "--";

    document.getElementById(id + "-bar").value =
        Number.isFinite(value) ? value : 0;
}

async function updateSystem() {
    const data = await getData("/api/system");

    updateMetric("cpu", data.cpu.usage_percent);
    updateMetric("ram", data.memory.usage_percent);
    updateMetric("disk", data.disk.usage_percent);
}

function renderServices(data = []) {
    const container = document.getElementById("services");
    container.replaceChildren();

    for (const [name, label] of Object.entries(servicesList)) {
        const service = data.find(item => item.name === name);

        const card = document.createElement("article");
        card.className = "service";

        const title = document.createElement("span");
        title.textContent = label;

        const status = document.createElement("span");
        status.className = "status unknown";
        status.textContent = "Desconocido";

        if (service?.status === "active") {
            status.className = "status online";
            status.textContent = "Activo";
        } else if (service &&
            ["inactive", "failed"].includes(service.status)) {
            status.className = "status offline";
            status.textContent = "Inactivo";
        }

        card.append(title, status);
        container.appendChild(card);
    }
}

async function updateServices() {
    const data = await getData("/api/services");
    renderServices([...data.services, ...data.containers]);
}

function alertMessage(message) {
    const table = document.getElementById("alerts");
    table.replaceChildren();

    const row = table.insertRow();
    const cell = row.insertCell();

    cell.colSpan = 6;
    cell.textContent = message;
}

async function updateAlerts() {
    const data = await getData("/api/alerts");
    const table = document.getElementById("alerts");

    table.replaceChildren();

    if (!data.alerts.length) {
        alertMessage("No hay alertas recientes disponibles.");
        return;
    }

    for (const alert of data.alerts) {
        const row = table.insertRow();

        const date = new Date(alert.timestamp);

        const values = [
            isNaN(date.getTime()) ? "--" : date.toLocaleString("es-ES"),
            alert.src_ip,
            alert.dest_ip,
            alert.protocol,
            alert.signature
        ];

        for (const value of values) {
            row.insertCell().textContent = value ?? "--";
        }

        const priority = row.insertCell();
        priority.className = "priority";

        switch (Number(alert.severity)) {
            case 1:
                priority.textContent = "Alta";
                priority.classList.add("high");
                break;
            case 2:
                priority.textContent = "Media";
                priority.classList.add("medium");
                break;
            case 3:
                priority.textContent = "Baja";
                priority.classList.add("low");
                break;
            default:
                priority.textContent = "Desconocida";
        }
    }
}

async function refreshDashboard() {
    const status = document.getElementById("api-status");

    const results = await Promise.allSettled([
        updateSystem(),
        updateServices(),
        updateAlerts()
    ]);

    if (results[0].status === "rejected") {
        ["cpu", "ram", "disk"].forEach(id => updateMetric(id, null));
    }

    if (results[1].status === "rejected") {
        renderServices();
    }

    if (results[2].status === "rejected") {
        alertMessage("Error al consultar las alertas.");
    }

    const errors = results.filter(r => r.status === "rejected").length;

    status.className = "status " +
        (errors === 0 ? "online" : errors === 3 ? "offline" : "unknown");

    status.textContent =
        errors === 0 ? "API conectada" :
        errors === 3 ? "API desconectada" : "Conexión parcial";

    document.getElementById("last-update").textContent =
        "Última consulta: " + new Date().toLocaleString("es-ES");

    setTimeout(refreshDashboard, 5000);
}

document.getElementById("wazuh-link").href =
    "https://" + window.location.hostname + "/";

renderServices();
refreshDashboard();
