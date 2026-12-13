import os
import json
import base64
import urllib.request
import urllib.error

from pathlib import Path
from urllib.parse import quote
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parent.parent / ".env")


# Jenkins configuration

JENKINS_URL = os.getenv(
    "JENKINS_URL", "http://127.0.0.1:8090"
).rstrip("/")

JENKINS_USERNAME = os.getenv("JENKINS_USERNAME")

JENKINS_API_TOKEN = os.getenv("JENKINS_API_TOKEN")

JENKINS_JOB_NAME = os.getenv(
    "JENKINS_JOB_NAME", "Hybrid_cloud_pipeline"
)


# Communicate with Jenkins REST API

def jenkins_request(endpoint):

    if not JENKINS_USERNAME or not JENKINS_API_TOKEN:
        raise RuntimeError("Jenkins credentials are missing")

    credentials = (
        f"{JENKINS_USERNAME}:{JENKINS_API_TOKEN}"
    )

    encoded_credentials = base64.b64encode(
        credentials.encode()
    ).decode()

    request = urllib.request.Request(
        f"{JENKINS_URL}/{endpoint}",
        headers={
            "Authorization": f"Basic {encoded_credentials}",
            "Accept": "application/json"
        }
    )

    with urllib.request.urlopen(
        request, timeout=10
    ) as response:

        return json.load(response)


# Retrieve pipeline information

def get_jenkins_status():

    try:

        job_path = f"job/{quote(JENKINS_JOB_NAME, safe='')}"

        job = jenkins_request(
            f"{job_path}/api/json"
        )

        last_build = job.get("lastBuild") or {}

        last_successful = job.get(
            "lastSuccessfulBuild"
        ) or {}

        last_failed = job.get(
            "lastFailedBuild"
        ) or {}

        build_result = "No builds"

        if last_build:

            build = jenkins_request(
                f"{job_path}/{last_build['number']}/api/json"
            )

            build_result = (
                "BUILDING"
                if build.get("building")
                else build.get("result") or "UNKNOWN"
            )

        return {
            "success": True,
            "status": "Online",
            "job_name": job.get("name"),
            "latest_build": last_build.get("number"),
            "build_result": build_result,
            "last_successful_build": last_successful.get("number"),
            "last_failed_build": last_failed.get("number"),
            "next_build": job.get("nextBuildNumber"),
            "in_queue": job.get("inQueue", False),
            "job_url": f"{JENKINS_URL}/{job_path}/"
        }

    except urllib.error.HTTPError as error:

        return {
            "success": False,
            "status": "Unavailable",
            "error": f"Jenkins HTTP error: {error.code}"
        }

    except Exception as error:

        return {
            "success": False,
            "status": "Unavailable",
            "error": str(error)
        }