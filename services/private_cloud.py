import os
import paramiko
from dotenv import load_dotenv

import re
import shlex

load_dotenv(
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        ".env"
    )
)


# 1. Establish SSH connection
def connect_private_cloud():
    ssh = paramiko.SSHClient()
    ssh.load_system_host_keys()
    ssh.set_missing_host_key_policy(paramiko.RejectPolicy())

    ssh.connect(
        hostname=os.getenv("PRIVATE_HOST"),
        port=int(os.getenv("PRIVATE_PORT", "2222")),
        username=os.getenv("PRIVATE_USERNAME"),
        password=os.getenv("PRIVATE_PASSWORD"),
        timeout=10,
        allow_agent=False,
        look_for_keys=False
    )

    return ssh


# 2. Execute remote commands
def execute_command(command):
    ssh = connect_private_cloud()

    try:
        stdin, stdout, stderr = ssh.exec_command(command)

        output = stdout.read().decode()
        error = stderr.read().decode()
        exit_code = stdout.channel.recv_exit_status()

        return {
            "success": exit_code == 0,
            "output": output.strip(),
            "error": error.strip()
        }

    finally:
        ssh.close()


# 3. Server monitoring
def get_server_status():
    return execute_command("hostname && uptime && free -h")


# 4. Docker monitoring
def get_docker_status():
    return execute_command("docker --version")


# 5. List containers
def get_containers():
    return execute_command("docker ps -a")



# 6. Deploy a test application
def deploy_test_container():
    return execute_command(
        "if docker container inspect hybrid-demo >/dev/null 2>&1; "
        "then docker start hybrid-demo; "
        "else docker run -d --name hybrid-demo "
        "-p 8080:80 nginx:alpine; fi"
    )


# Dynamic application deployment
def deploy_container(image, name, host_port, container_port):

    if not isinstance(image, str) or not re.fullmatch(
        r"[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,254}", image
    ):
        return {
            "success": False,
            "output": "",
            "error": "Invalid Docker image name"
        }

    if not isinstance(name, str) or not re.fullmatch(
        r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}", name
    ):
        return {
            "success": False,
            "output": "",
            "error": "Invalid container name"
        }

    try:
        host_port = int(str(host_port))
        container_port = int(str(container_port))

        if not (
            1 <= host_port <= 65535
            and 1 <= container_port <= 65535
        ):
            raise ValueError

    except (ValueError, TypeError):
        return {
            "success": False,
            "output": "",
            "error": "Invalid port number"
        }

    command = (
        f"docker run -d "
        f"--name {shlex.quote(name)} "
        f"-p {host_port}:{container_port} "
        f"{shlex.quote(image)}"
    )

    return execute_command(command)



# Container lifecycle management
def manage_container(name, action):

    allowed_actions = {
        "start": "start",
        "stop": "stop",
        "restart": "restart",
        "delete": "rm"
    }

    if not isinstance(action, str) or action not in allowed_actions:
        return {
            "success": False,
            "output": "",
            "error": "Invalid container action"
        }

    if not isinstance(name, str) or not re.fullmatch(
        r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}", name
    ):
        return {
            "success": False,
            "output": "",
            "error": "Invalid container name"
        }

    command = (
        f"docker {allowed_actions[action]} "
        f"{shlex.quote(name)}"
    )

    return execute_command(command)











# 7. Testing
# 7. Testing
if __name__ == "__main__":

    print("STOPPING CONTAINER:")
    print(manage_container("dashboad-test", "stop"))

    print("\nSTARTING CONTAINER:")
    print(manage_container("dashboad-test", "start"))

    print("\nRESTARTING CONTAINER:")
    print(manage_container("dashboad-test", "restart"))

    print("\nCONTAINERS:")
    print(get_containers())