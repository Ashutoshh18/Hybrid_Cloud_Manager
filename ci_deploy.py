import sys
import shlex
from pathlib import Path

sys.path.insert(0, r"C:\Cloud_Project")

from services.private_cloud import (
    connect_private_cloud,
    execute_command
)


REMOTE_DIR = "/home/cloudadmin/hybrid-ci"
IMAGE_NAME = "hybrid-ci-app"
CONTAINER_NAME = "jenkins-demo"


def run_command(command):
    result = execute_command(command)

    print(result["output"])
    print(result["error"])

    if not result["success"]:
        raise RuntimeError("Command failed: " + command)


def upload_files():
    run_command(f"mkdir -p {REMOTE_DIR}/demo")

    ssh = connect_private_cloud()

    try:
        with ssh.open_sftp() as sftp:
            sftp.put(
                str(Path("Dockerfile")),
                f"{REMOTE_DIR}/Dockerfile"
            )

            sftp.put(
                str(Path("demo/index.html")),
                f"{REMOTE_DIR}/demo/index.html"
            )
    finally:
        ssh.close()

    print("Application files uploaded successfully")


def build_image():
    run_command(
        f"docker build -t {IMAGE_NAME} {REMOTE_DIR}"
    )


def deploy_application():
    run_command(
        f"if docker container inspect {CONTAINER_NAME} "
        f">/dev/null 2>&1; then "
        f"docker rm -f {CONTAINER_NAME}; fi"
    )

    run_command(
        f"docker run -d "
        f"--name {CONTAINER_NAME} "
        f"-p 127.0.0.1:8083:80 {IMAGE_NAME}"
    )


def verify_deployment():
    run_command(
        "curl --fail --silent --show-error "
        "--retry 5 --retry-connrefused "
        "http://127.0.0.1:8083/ "
        "| grep -F 'Deployment Successful'"
    )

    print("Deployment verified successfully")


if __name__ == "__main__":
    upload_files()
    build_image()
    deploy_application()
    verify_deployment()