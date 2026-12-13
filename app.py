from services.firewall import (
    get_firewall_status,
    get_firewall_rules,
    add_firewall_rule,
    delete_firewall_rule
)
from services.jenkins import get_jenkins_status
from services.hypervisor import (
    detect_hypervisors,
    list_virtual_machines
)


from flask import Flask, render_template, jsonify, request

from services.private_cloud import (
    get_server_status,
    get_docker_status,
    get_containers,
    manage_container,
    deploy_container
)

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/server-status")
def server_status():
    return jsonify(get_server_status())


@app.route("/api/docker-status")
def docker_status():
    return jsonify(get_docker_status())


@app.route("/api/containers")
def containers():
    return jsonify(get_containers())


@app.route("/api/deploy", methods=["POST"])
def deploy():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Invalid request",
            "output": ""
        }), 400

    environment = data.get("environment")

    if environment != "private":
        return jsonify({
            "success": False,
            "error": "Only private cloud is currently supported",
            "output": ""
        }), 400

    result = deploy_container(
        image=data.get("image"),
        name=data.get("name"),
        host_port=data.get("host_port"),
        container_port=data.get("container_port")
    )

    return jsonify(result)


@app.route("/api/container/action", methods=["POST"])
def container_action():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "output": "",
            "error": "Invalid request"
        }), 400

    result = manage_container(
        name=data.get("name"),
        action=data.get("action")
    )

    return jsonify(result)




@app.route("/api/firewall/status")
def firewall_status():
    return jsonify(get_firewall_status())


@app.route("/api/firewall/rules")
def firewall_rules():
    return jsonify(get_firewall_rules())


@app.route("/api/firewall/add", methods=["POST"])
def firewall_add():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "Invalid request"}), 400

    return jsonify(add_firewall_rule(data.get("port")))


@app.route("/api/firewall/delete", methods=["POST"])
def firewall_delete():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "Invalid request"}), 400

    return jsonify(delete_firewall_rule(data.get("port")))


# Hypervisor management

@app.route("/api/hypervisors")
def hypervisors():
    return jsonify(detect_hypervisors())


@app.route("/api/hypervisor/vms")
def hypervisor_vms():

    hypervisor = request.args.get(
        "hypervisor", "virtualbox"
    )

    return jsonify(
        list_virtual_machines(hypervisor)
    )

# Jenkins CI/CD Management

@app.route("/api/jenkins/status")
def jenkins_status():
    return jsonify(get_jenkins_status())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)