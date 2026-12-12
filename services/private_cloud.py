import os
import paramiko
from dotenv import load_dotenv

load_dotenv()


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


# 7. Testing
if __name__ == "__main__":
    print("SERVER STATUS:")
    print(get_server_status())

    print("\nDOCKER STATUS:")
    print(get_docker_status())

    print("\nDEPLOYMENT:")
    print(deploy_test_container())

    print("\nCONTAINERS:")
    print(get_containers())