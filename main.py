
import json

print("===== HYBRID CLOUD DEPLOYMENT MANAGER =====")

deployment_type = input("Deployment type (public/private): ").lower()

if deployment_type == "public":
    provider = input("Cloud provider (AWS/Azure/GCP/Oracle): ")
    hypervisor = None

elif deployment_type == "private":
    provider = "Local Infrastructure"
    hypervisor = input("Hypervisor (VirtualBox/VMware/KVM): ")

else:
    print("Invalid deployment type!")
    exit()

port = int(input("Enter firewall port to allow: "))

config = {
    "deployment_type": deployment_type,
    "provider": provider,
    "hypervisor": hypervisor,
    "firewall": {
        "port": port,
        "action": "allow"
    },
    "status": "pending"
}

with open("deployment_config.json", "w") as file:
    json.dump(config, file, indent=4)

print("\nDeployment configuration created successfully!")
print(json.dumps(config, indent=4))
