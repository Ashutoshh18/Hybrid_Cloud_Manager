function setText(id, value) {
    document.getElementById(id).textContent = value;
}


async function fetchData(url, options = {}) {

    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.error || `HTTP error: ${response.status}`
        );
    }

    return data;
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

    cell.colSpan = 6;
    cell.textContent = message;

    row.appendChild(cell);
    tbody.appendChild(row);
}


// Track ongoing container operations

const pendingActions = new Set();


// Container monitoring and management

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


            // Container ID, name and image

            [id, name, image].forEach(value => {

                const cell = document.createElement("td");

                cell.textContent = value;
                row.appendChild(cell);
            });


            // Container status

            const statusCell = document.createElement("td");
            const badge = document.createElement("span");

            badge.className = isRunning
                ? "status-badge status-running"
                : "status-badge status-stopped";

            badge.textContent = isRunning ? "Running" : status;

            statusCell.appendChild(badge);
            row.appendChild(statusCell);


            // Container ports

            const portCell = document.createElement("td");

            portCell.textContent = ports;
            row.appendChild(portCell);


            // Container action buttons

            const actionCell = document.createElement("td");
            const actionGroup = document.createElement("div");

            actionGroup.className = "action-group";

            ["start", "stop", "restart", "delete"].forEach(action => {

                const button = document.createElement("button");

                button.textContent =
                    action.charAt(0).toUpperCase() +
                    action.slice(1);

                button.className =
                    `action-btn action-${action}`;

                button.disabled =
                    pendingActions.has(id) ||
                    (action === "start" && isRunning) ||
                    (action === "stop" && !isRunning) ||
                    (action === "restart" && !isRunning) ||
                    (action === "delete" && isRunning);

                button.onclick = () =>
                    containerAction(id, name, action, button);

                actionGroup.appendChild(button);
            });

            actionCell.appendChild(actionGroup);
            row.appendChild(actionCell);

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


// Container lifecycle operations

async function containerAction(id, name, action, button) {

    if (pendingActions.has(id)) return;


    // Confirm before deleting a container

    if (action === "delete") {

        const confirmed = confirm(
            `Are you sure you want to delete "${name}"?\n` +
            "This action cannot be undone."
        );

        if (!confirmed) return;
    }

    pendingActions.add(id);

    const originalText = button.textContent;

    const actionGroup = button.parentElement;

    actionGroup.querySelectorAll("button").forEach(btn => {
        btn.disabled = true;
    });

    const loadingText = {
        start: "Starting...",
        stop: "Stopping...",
        restart: "Restarting...",
        delete: "Deleting..."
    };

    button.textContent = loadingText[action];

    try {

        const data = await fetchData("/api/container/action", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                name: id,
                action: action
            })
        });

        if (!data.success) {
            throw new Error(
                data.error || "Container operation failed."
            );
        }

    } catch (error) {

        alert(error.message);

    } finally {

        pendingActions.delete(id);

        button.textContent = originalText;

        await loadContainers();
    }
}


// Dynamic application deployment

async function deployApplication() {

    const result = document.getElementById("deployment-result");
    const button = document.getElementById("deploy-btn");

    const payload = {
        environment: document.getElementById("environment").value,
        image: document.getElementById("image").value.trim(),
        name: document.getElementById("container-name").value.trim(),
        host_port: document.getElementById("host-port").value,
        container_port: document.getElementById("container-port").value
    };


    // Check for empty fields

    if (!payload.image || !payload.name ||
        !payload.host_port || !payload.container_port) {

        result.textContent = "Please fill in all fields.";
        result.style.color = "#ef4444";

        return;
    }


    // Validate port numbers

    const hostPort = Number(payload.host_port);
    const containerPort = Number(payload.container_port);

    if (
        !Number.isInteger(hostPort) ||
        !Number.isInteger(containerPort) ||
        hostPort < 1 ||
        hostPort > 65535 ||
        containerPort < 1 ||
        containerPort > 65535
    ) {

        result.textContent =
            "Port numbers must be between 1 and 65535.";

        result.style.color = "#ef4444";

        return;
    }

    button.disabled = true;
    button.textContent = "Deploying...";

    result.textContent =
        "Deploying application. Please wait...";

    result.style.color = "#cbd5e1";

    try {

        const response = await fetch("/api/deploy", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (data.success) {

            result.textContent =
                "Deployment successful!\n" + data.output;

            result.style.color = "#4ade80";

        } else {

            result.textContent =
                "Deployment failed:\n" +
                (data.error || "Unknown deployment error");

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


// Firewall management

async function loadFirewallRules() {

    const status = document.getElementById("firewall-status");
    const rules = document.getElementById("firewall-rules");

    try {

        const data = await fetchData("/api/firewall/rules");

        if (!data.success) {
            throw new Error(
                data.error || "Unable to load rules"
            );
        }

        rules.textContent = data.output;

        const active = /^Status:\s*active\b/im.test(data.output);

        const inactive = /^Status:\s*inactive\b/im.test(data.output);

        status.textContent = active
            ? "Active"
            : inactive
                ? "Inactive"
                : "Unknown";

        status.className = active ? "online" : "offline";

    } catch (error) {

        status.textContent = "Unavailable";
        status.className = "offline";

        rules.textContent = error.message;
    }
}


// Track ongoing firewall operations

let firewallBusy = false;


// Add or remove firewall rules

async function updateFirewall(action) {

    if (firewallBusy || !["add", "delete"].includes(action)) {
        return;
    }

    const port = document.getElementById("firewall-port").value;

    const result = document.getElementById("firewall-result");

    const buttons = [
        document.getElementById("firewall-add-btn"),
        document.getElementById("firewall-delete-btn")
    ];


    // Validate permitted ports

    if (!["8080", "8081", "8082"].includes(port)) {

        result.textContent = "Port is not permitted.";
        result.style.color = "#ef4444";

        return;
    }


    // Confirm before removing a firewall rule

    if (
        action === "delete" &&
        !confirm(`Remove the allow rule for ${port}/tcp?`)
    ) {
        return;
    }

    firewallBusy = true;

    buttons.forEach(button => {
        button.disabled = true;
    });

    result.textContent = "Updating firewall...";
    result.style.color = "#cbd5e1";

    try {

        const data = await fetchData(`/api/firewall/${action}`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                port: port
            })
        });

        if (!data.success) {
            throw new Error(
                data.error || "Firewall operation failed"
            );
        }

        result.textContent =
            data.output || "Firewall rule updated.";

        result.style.color = "#4ade80";

    } catch (error) {

        result.textContent = error.message;
        result.style.color = "#ef4444";

    } finally {

        await loadFirewallRules();

        firewallBusy = false;

        buttons.forEach(button => {
            button.disabled = false;
        });
    }
}


// Refresh dashboard

async function refreshDashboard() {

    await Promise.all([
        loadServerStatus(),
        loadDockerStatus(),
        loadContainers(),
        loadFirewallRules()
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