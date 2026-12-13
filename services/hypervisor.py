import subprocess
import re
from pathlib import Path


VBOX_PATH = Path(
    r"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
)


def execute_vbox_command(arguments):

    if not VBOX_PATH.exists():
        return {
            "success": False,
            "output": "",
            "error": "VirtualBox is not installed"
        }

    try:

        result = subprocess.run(
            [str(VBOX_PATH)] + arguments,
            capture_output=True,
            text=True,
            timeout=30
        )

        return {
            "success": result.returncode == 0,
            "output": result.stdout.strip(),
            "error": result.stderr.strip()
        }

    except Exception as error:

        return {
            "success": False,
            "output": "",
            "error": str(error)
        }


def get_hypervisor_status():

    return execute_vbox_command(["--version"])


def get_virtual_machines():

    all_vms = execute_vbox_command(["list", "vms"])

    running_vms = execute_vbox_command(
        ["list", "runningvms"]
    )

    if not all_vms["success"]:
        return all_vms

    if not running_vms["success"]:
        return running_vms

    pattern = r'^"(.+)"\s+\{([^}]+)\}$'

    running_ids = set()

    for line in running_vms["output"].splitlines():

        match = re.match(pattern, line)

        if match:
            running_ids.add(match.group(2))

    machines = []

    for line in all_vms["output"].splitlines():

        match = re.match(pattern, line)

        if match:

            name = match.group(1)
            uuid = match.group(2)

            machines.append({
                "name": name,
                "uuid": uuid,
                "hypervisor": "VirtualBox",
                "status": (
                    "Running"
                    if uuid in running_ids
                    else "Not running"
                )
            })

    return {
        "success": True,
        "machines": machines
    }

def detect_hypervisors():

    virtualbox_available = VBOX_PATH.exists()

    hyperv_available = False

    try:

        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "if (Get-Command Get-VM -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }"
            ],
            capture_output=True,
            text=True,
            timeout=15
        )

        hyperv_available = result.returncode == 0

    except (OSError, subprocess.TimeoutExpired):
        pass

    return {
        "success": True,
        "hypervisors": [
            {
                "id": "virtualbox",
                "name": "Oracle VirtualBox",
                "available": virtualbox_available
            },
            {
                "id": "hyperv",
                "name": "Microsoft Hyper-V",
                "available": hyperv_available
            }
        ]
    }

import json


def get_hyperv_machines():

    try:

        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                """
                $ErrorActionPreference = 'Stop'

                if (-not (Get-Command Get-VM -ErrorAction SilentlyContinue)) {
                    throw 'Hyper-V is unavailable on this system'
                }

                Get-VM |
                Select-Object Name, Id,
                @{Name='Status';Expression={$_.State.ToString()}} |
                ConvertTo-Json -Compress
                """
            ],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode != 0:
            return {
                "success": False,
                "error": result.stderr.strip(),
                "machines": []
            }

        output = result.stdout.strip()

        machines = json.loads(output) if output else []

        if isinstance(machines, dict):
            machines = [machines]

        return {
            "success": True,
            "machines": [
                {
                    "name": vm["Name"],
                    "uuid": str(vm["Id"]),
                    "hypervisor": "Hyper-V",
                    "status": vm["Status"]
                }
                for vm in machines
            ]
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error),
            "machines": []
        }


def list_virtual_machines(hypervisor):

    if hypervisor == "virtualbox":
        return get_virtual_machines()

    elif hypervisor == "hyperv":
        return get_hyperv_machines()

    return {
        "success": False,
        "error": "Unsupported hypervisor",
        "machines": []
    }