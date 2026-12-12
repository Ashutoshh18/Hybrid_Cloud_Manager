from flask import Flask, render_template, jsonify

from services.private_cloud import (
    get_server_status,
    get_docker_status,
    get_containers,
    deploy_test_container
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
    return jsonify(deploy_test_container())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)