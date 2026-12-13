from services.private_cloud import execute_command


ALLOWED_PORTS = {"8080", "8081", "8082"}


def get_firewall_status():
    return execute_command(
        "sudo -n /usr/sbin/ufw status verbose"
    )


def get_firewall_rules():
    return execute_command(
        "sudo -n /usr/sbin/ufw status numbered"
    )


def add_firewall_rule(port):
    port = str(port)

    if port not in ALLOWED_PORTS:
        return {
            "success": False,
            "output": "",
            "error": "Port is not permitted"
        }

    return execute_command(
        f"sudo -n /usr/sbin/ufw allow {port}/tcp"
    )


def delete_firewall_rule(port):
    port = str(port)

    if port not in ALLOWED_PORTS:
        return {
            "success": False,
            "output": "",
            "error": "Port is not permitted"
        }

    return execute_command(
        f"sudo -n /usr/sbin/ufw --force delete allow {port}/tcp"
    )