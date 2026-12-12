function setText(id, value) {
    document.getElementById(id).textContent = value;
}


async function fetchData(url, options = {}) {

    const response = await fetch(url, options);

    if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
    }

    return await response.json();
}


// Convert memory values to MiB

function memoryToMiB(value) {

    const match = value.match(
        /^([\d.]+)(Gi|Mi|Ki|Ti|B)$/
    );

    if (!match) return 0;

    const number = parseFloat(match[1]);
    const unit = match[2];

    const multipliers = {
        Ti: 1048576,
        Gi: 1024,
        Mi: 1,
        Ki: 1 / 1024,
        B: 1 / 1048576
    };

    return number * multipliers[unit];
}


// Server monitoring

async function loadServerStatus() {

    const status = document.getElementById("private-status");
    const system = document.getElementById("system-status");

    try {

        const data = await fetchData("/api/server-status");

        if (!data.success) {
            throw new Error(data.error || "Server unavailable");
        }

        status.textContent = "Online";
        status.className = "online";

        system.textContent = "● Private Cloud Online";
        system.className = "system-status online";

        setText("ssh-status", "Connected");
        setText("server-info", data.output);

        const lines = data.output.split("\n");

        setText("hostname", lines[0] || "--");

        const uptimeLine = lines[1] || "";

        const uptimeMatch = uptimeLine.match(
            /\bup\s+(.+?),\s+\d+\s+users?/
        );

        const cpuMatch = uptimeLine.match(
            /load averages?:\s*([\d.]+)/
        );

        setText(
            "uptime",
            uptimeMatch ? uptimeMatch[1] : "--"
        );

        setText(
            "cpu-load",
            cpuMatch ? cpuMatch[1] : "--"
        );

        const memoryLine = lines.find(
            line => line.trim().startsWith("Mem:")
        );

        if (memoryLine) {

            const memory = memoryLine.trim().split(/\s+/);

            const total = memory[1];
            const used = memory[2];
            const available = memory[6];

            setText("memory-usage", used);
            setText("memory-total", `Total: ${total}`);
            setText("available-memory", available);

            const totalMiB = memoryToMiB(total);
            const usedMiB = memoryToMiB(used);

            const percentage = totalMiB
                ? Math.min(100, usedMiB / totalMiB * 100)
                : 0;

            document.getElementById("memory-bar").style.width =
                percentage + "%";
        }

    } catch (error) {

        status.textContent = "Offline";
        status.className = "offline";

        system.textContent = "● Private Cloud Unavailable";
        system.className = "system-status offline";

        setText("ssh-status", "Unavailable");
        setText("server-info", error.message);

        [
            "hostname",
            "uptime",
            "cpu-load",
            "memory-usage",
            "memory-total",
            "available-memory"
        ].forEach(id => setText(id, "--"));

        document.getElementById("memory-bar").style.width = "0%";
    }
}


// Docker monitoring

async function loadDockerStatus() {

    try {

        const data = await fetchData("/api/docker-status");

        if (!data.success) {
            throw new Error(data.error);
        }

        setText("docker-status", "Available");
        setText("docker-info", data.output);

        document.getElementById("docker-status").className =
            "online";

    } catch (error) {

        setText("docker-status", "Unavailable");
        setText("docker-info", error.message);

        document.getElementById("docker-status").className =
            "offline";
    }
}


// Create a table message safely

function showTableMessage(message) {

    const tbody = document.getElementById("containers-body");

    tbody.replaceChildren();

    const row = document.createElement("tr");
    const cell = document.createElement("td");

    cell.colSpan = 5;
    cell.textContent = message;

    row.appendChild(cell);
    tbody.appendChild(row);
}


// Container management

async function loadContainers() {

    const tbody = document.getElementById("containers-body");

    try {

        const data = await fetchData("/api/containers");

        if (!data.success) {
            throw new Error(data.error);
        }

        const lines = data.output.trim().split("\n");
        const containers = lines.slice(1).filter(
            line => line.trim()
        );

        tbody.replaceChildren();

        let running = 0;

        containers.forEach(container => {

            const columns = container.trim().split(/\s{2,}/);

            const id = columns[0] || "--";
            const image = columns[1] || "--";
            const status = columns[4] || "Unknown";
            const name = columns[columns.length - 1] || "--";

            const ports = columns.length >= 7
                ? columns[5]
                : "--";

            const isRunning = status.startsWith("Up");

            if (isRunning) running++;

            const row = document.createElement("tr");

            [id, name, image].forEach(value => {

                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            const statusCell = document.createElement("td");
            const badge = document.createElement("span");

            badge.className = isRunning
                ? "status-badge status-running"
                : "status-badge status-stopped";

            badge.textContent = isRunning ? "Running" : status;

            statusCell.appendChild(badge);
            row.appendChild(statusCell);

            const portCell = document.createElement("td");

            portCell.textContent = ports;
            row.appendChild(portCell);

            tbody.appendChild(row);
        });

        setText("running-containers", running);
        setText("total-containers", containers.length);

        if (containers.length === 0) {
            showTableMessage("No containers found.");
        }

    } catch (error) {

        showTableMessage(error.message);

        setText("running-containers", "--");
        setText("total-containers", "--");
    }
}


// Application deployment

async function deployApplication() {

    const result = document.getElementById("deployment-result");
    const button = document.getElementById("deploy-btn");

    button.disabled = true;
    button.textContent = "Deploying...";

    result.textContent = "Deploying application. Please wait...";

    try {

        const data = await fetchData("/api/deploy", {
            method: "POST"
        });

        if (data.success) {

            result.textContent =
                "Deployment successful!\n" + data.output;

            result.style.color = "#4ade80";

        } else {

            result.textContent =
                "Deployment failed:\n" + data.error;

            result.style.color = "#ef4444";
        }

        await loadContainers();

    } catch (error) {

        result.textContent = error.message;
        result.style.color = "#ef4444";

    } finally {

        button.disabled = false;
        button.textContent = "Deploy Application";
    }
}


// Refresh dashboard

async function refreshDashboard() {

    await Promise.all([
        loadServerStatus(),
        loadDockerStatus(),
        loadContainers()
    ]);
}


// Sidebar navigation

document.querySelectorAll("a.nav-link").forEach(link => {

    link.addEventListener("click", () => {

        document.querySelectorAll("a.nav-link").forEach(item => {
            item.classList.remove("active");
        });

        link.classList.add("active");
    });
});


// Initial load

refreshDashboard();


// Automatic refresh every 30 seconds

setInterval(refreshDashboard, 30000);