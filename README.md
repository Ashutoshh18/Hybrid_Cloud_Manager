
# Hybrid Cloud Manager

A centralized cloud infrastructure management platform for monitoring private cloud resources, deploying Docker applications, managing firewall rules, detecting hypervisors, and monitoring automated CI/CD pipelines.

## 1. Project Overview

Hybrid Cloud Manager is designed to provide a unified management interface for private and public cloud infrastructure.

The current implementation provides a functional private cloud environment using Oracle VirtualBox and Ubuntu Server, with automated application deployment through Jenkins and Docker.

Public cloud integration using AWS is planned but remains pending due to account access limitations.

## 2. Project Objectives

- Centralized cloud infrastructure management.
- Real-time private cloud resource monitoring.
- Dynamic containerized application deployment.
- Docker container lifecycle management.
- Dynamic host firewall management.
- Hypervisor detection and virtual machine monitoring.
- Automated CI/CD using Jenkins.
- Extensible architecture for future public cloud integration.

## 3. System Architecture

```text
                 User
                   |
             Web Dashboard
          HTML / CSS / JavaScript
                   |
              Flask REST API
                   |
     +-------------+-------------+
     |             |             |
  Paramiko     Hypervisor     Jenkins
     SSH        Service       REST API
     |             |             |
 Ubuntu VM     VirtualBox      Jenkins
     |          Hyper-V          |
     |         Detection       GitHub
     |
 +---+-----------+
 |               |
Docker          UFW
Engine        Firewall
 |
Applications
```

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web server and REST APIs |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| JavaScript | Dynamic frontend operations |
| Paramiko | SSH and SFTP communication |
| Oracle VirtualBox | Private cloud virtualization |
| Ubuntu Server | Private cloud operating system |
| Docker | Application containerization |
| Jenkins | CI/CD automation |
| Git | Version control |
| GitHub | Remote source code repository |
| UFW | Host firewall management |
| Hyper-V | Additional hypervisor adapter |
| Python-dotenv | Environment configuration |
| AWS | Planned public cloud integration |

## 5. Implemented Features

### Private Cloud Monitoring

- SSH connectivity to Ubuntu Server.
- Hostname monitoring.
- Server uptime monitoring.
- Memory usage and availability.
- CPU load average monitoring.
- Private cloud availability status.

### Dynamic Application Deployment

Users can specify:

- Docker image.
- Container name.
- Host port.
- Container port.
- Deployment environment.

The backend validates the inputs and executes Docker deployment commands on the configured private cloud server.

Public cloud deployment is currently disabled.

### Container Lifecycle Management

- List Docker containers.
- Monitor container status.
- Start containers.
- Stop containers.
- Restart containers.
- Delete stopped containers.
- Display running and total container counts.

### Firewall Management

- Monitor Ubuntu UFW firewall status.
- Display existing firewall rules.
- Allow permitted application ports.
- Remove permitted application port rules.
- Protect SSH access from dashboard modifications.

Currently permitted application ports:

- 8080/TCP
- 8081/TCP
- 8082/TCP

Firewall management uses restricted passwordless sudo permissions.

Docker-published traffic may require additional filtering because Docker networking can bypass conventional UFW rules.

### Hypervisor Management

- Detect Oracle VirtualBox availability.
- Detect Microsoft Hyper-V availability.
- Select a hypervisor for monitoring.
- Retrieve virtual machine names.
- Display virtual machine identifiers.
- Monitor virtual machine status.
- Display total and running VM counts.

VirtualBox monitoring has been tested successfully.

The Hyper-V adapter is implemented, but actual Hyper-V virtual machine monitoring remains untested because Hyper-V is unavailable on the development host.

Hypervisor selection currently supports monitoring rather than switching deployment destinations.

### Jenkins CI/CD Integration

- GitHub source code checkout.
- Application file validation.
- Private cloud connectivity verification.
- Application file transfer through SFTP.
- Automated Docker image creation.
- Automated container deployment.
- Application availability verification.
- Automatic pipeline execution through SCM polling.

The dashboard retrieves live Jenkins information using authenticated REST API requests.

Displayed information includes:

- Jenkins availability.
- Latest build number.
- Build result.
- Last successful build.
- Last failed build.
- Next build number.
- Build queue status.

## 6. Project Structure

```text
Hybrid_Cloud_Manager/
|
|-- app.py
|-- main.py
|-- ci_deploy.py
|-- Dockerfile
|-- Jenkinsfile
|-- requirements.txt
|-- README.md
|-- .gitignore
|
|-- services/
|   |-- private_cloud.py
|   |-- firewall.py
|   |-- hypervisor.py
|   |-- jenkins.py
|
|-- templates/
|   |-- index.html
|
|-- static/
|   |-- style.css
|   |-- script.js
|
|-- demo/
|   |-- index.html
|
|-- docs/
    |-- private_cloud_setup.md
```

Local environment credentials and virtual environment files are excluded from version control.

## 7. Private Cloud Configuration

The private cloud environment consists of:

- Hypervisor: Oracle VirtualBox
- Operating system: Ubuntu Server
- Virtual machine: Hybrid-private-server
- Hostname: private-hybrid-server
- Network mode: NAT
- Host SSH port: 2222
- Guest SSH port: 22
- Application runtime: Docker

SSH port forwarding enables the Windows host to communicate with the Ubuntu virtual machine.

```text
Windows Host
127.0.0.1:2222
       |
VirtualBox NAT Port Forwarding
       |
Ubuntu Server
Port 22
```

## 8. Installation and Setup

### Prerequisites

- Python
- Git
- Oracle VirtualBox
- Ubuntu Server virtual machine
- OpenSSH Server
- Docker Engine
- UFW
- Java
- Jenkins

### Clone the repository

```bash
git clone https://github.com/Ashutoshh18/Hybrid_Cloud_Manager.git

cd Hybrid_Cloud_Manager
```

### Create a Python virtual environment

```powershell
python -m venv venv

.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### Configure environment variables

Create a local `.env` file:

```dotenv
PRIVATE_HOST=127.0.0.1
PRIVATE_PORT=2222
PRIVATE_USERNAME=your_username
PRIVATE_PASSWORD=your_password

JENKINS_URL=http://127.0.0.1:8090
JENKINS_USERNAME=your_jenkins_username
JENKINS_API_TOKEN=your_api_token
JENKINS_JOB_NAME=Hybrid_cloud_pipeline
```

Never commit the `.env` file or actual credentials.

### Start the private cloud server

Start the Ubuntu virtual machine in VirtualBox.

Verify SSH connectivity:

```powershell
ssh cloudadmin@127.0.0.1 -p 2222
```

Verify Docker inside Ubuntu:

```bash
docker --version

docker ps -a
```

### Start Jenkins

```powershell
java -jar jenkins.war --httpPort=8090 --httpListenAddress=127.0.0.1
```

Jenkins URL:

http://127.0.0.1:8090

Configure a Pipeline job using the GitHub repository and Jenkinsfile.

The current Jenkins pipeline uses local paths under C:\Cloud_Project and must be adjusted if the project is installed elsewhere.

### Start the Flask dashboard

```powershell
python -m flask --app app run --host 127.0.0.1 --port 5001
```

Dashboard URL:

http://127.0.0.1:5001

## 9. REST API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/server-status | Server monitoring |
| GET | /api/docker-status | Docker availability |
| GET | /api/containers | List containers |
| POST | /api/deploy | Deploy application |
| POST | /api/container/action | Container lifecycle operations |
| GET | /api/firewall/status | Firewall status |
| GET | /api/firewall/rules | List firewall rules |
| POST | /api/firewall/add | Allow application port |
| POST | /api/firewall/delete | Remove application port rule |
| GET | /api/hypervisors | Detect hypervisors |
| GET | /api/hypervisor/vms | List virtual machines |
| GET | /api/jenkins/status | Jenkins pipeline monitoring |

## 10. CI/CD Workflow

```text
Developer modifies source code
              |
           Git Push
              |
       GitHub Repository
              |
      Jenkins SCM Polling
              |
      Checkout Source Code
              |
      Validate Application
              |
   Verify Private Cloud Access
              |
    Upload Files through SFTP
              |
      Build Docker Image
              |
      Deploy Docker Container
              |
      Verify HTTP Response
              |
       Deployment Complete
```

Jenkins automatically checks the GitHub repository for changes.

The pipeline builds a Docker image on the private cloud server and deploys a demonstration web application.

The deployment is verified using an HTTP request.

The demonstration application is deployed using the container named `jenkins-demo` on Ubuntu loopback port 8083.

## 11. Security Measures

- Environment variables for sensitive credentials.
- Git exclusion of credentials and private keys.
- SSH-based remote communication.
- SSH host key verification.
- Authenticated Jenkins REST API requests.
- Docker image and container name validation.
- Port number validation.
- Restricted firewall modification permissions.
- Confirmation before container deletion.
- Protection of the SSH firewall rule.
- Localhost binding for management services.

This project is a local educational prototype.

Production use would require additional authentication, authorization, HTTPS, least-privilege service accounts, audit logging, and network security controls.

## 12. Development Phases

| Phase | Implementation |
|---|---|
| 1 | Private cloud infrastructure setup |
| 2 | Private cloud automation and dashboard |
| 3 | Dynamic Docker application deployment |
| 4 | Docker container lifecycle management |
| 5 | Jenkins pipeline configuration |
| 6 | Automated Docker build and deployment |
| 7 | Dynamic firewall management |
| 8 | Hypervisor detection and VM monitoring |
| 9 | Jenkins monitoring dashboard |

Development progress was maintained through incremental Git commits.

## 13. Testing Results

Final monitoring API integration tests:

| Test | Result |
|---|---|
| Private cloud server connectivity | PASS |
| Docker engine connectivity | PASS |
| Container monitoring | PASS |
| Firewall status | PASS |
| Firewall rules retrieval | PASS |
| Hypervisor detection | PASS |
| VirtualBox VM monitoring | PASS |
| Jenkins connectivity | PASS |

Total monitoring tests passed: 8/8.

Additional functional testing included:

- SSH connectivity.
- Docker application deployment.
- Container start, stop and restart.
- Firewall rule addition and removal.
- VirtualBox virtual machine detection.
- Jenkins automated application deployment.
- HTTP verification of the deployed application.
- Live Jenkins dashboard integration.

Jenkins Build #7 completed successfully during final verification.

These results represent functional prototype testing rather than exhaustive production security or regression testing.

## 14. Current Limitations

- AWS public cloud integration remains pending due to account access limitations.
- Public cloud deployment is not currently operational.
- Hyper-V operation has not been tested on a supported host.
- Hypervisor selection currently supports monitoring only.
- Deployment targets the configured Ubuntu private cloud server.
- Firewall modifications are restricted to permitted application ports.
- Jenkins configuration contains machine-specific paths.
- The management dashboard is intended for trusted local use.
- Production authentication and authorization are not implemented.
- Automated deployment currently uses a demonstration application.

## 15. Future Scope

- AWS EC2 integration.
- Public and private cloud deployment selection.
- Multi-hypervisor deployment orchestration.
- Virtual machine lifecycle management.
- Kubernetes integration.
- Automated scaling.
- Centralized logging and alerting.
- Role-based access control.
- Cloud cost monitoring.
- Deployment rollback mechanisms.
- Enhanced network security management.

## 16. Conclusion

Hybrid Cloud Manager demonstrates the integration of virtualization, private cloud infrastructure, remote server management, containerization, firewall management, REST APIs, and automated CI/CD within a centralized management platform.

The implemented private cloud prototype successfully demonstrates automated application deployment and infrastructure monitoring while providing an extensible foundation for future hybrid cloud capabilities.
