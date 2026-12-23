import subprocess
import sys
import threading

from pathlib import Path
from datetime import datetime, timezone


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PLANNING_AGENT = (
    PROJECT_ROOT
    / "src"
    / "agents"
    / "planning_agent.py"
)


workflow_status = {
    "status": "idle",
    "message": "No workflow has been started.",
    "started_at": None,
    "completed_at": None,
    "return_code": None,
    "output": None,
    "error": None
}

status_lock = threading.Lock()


def current_time():
    return datetime.now(timezone.utc).isoformat()


def get_workflow_status():

    with status_lock:
        return workflow_status.copy()


def start_workflow():

    with status_lock:

        if workflow_status["status"] == "running":
            return False

        workflow_status.update({
            "status": "running",
            "message": "Agent workflow started.",
            "started_at": current_time(),
            "completed_at": None,
            "return_code": None,
            "output": None,
            "error": None
        })

        return True


def run_planning_agent():

    try:

        if not PLANNING_AGENT.exists():
            raise FileNotFoundError(
                f"Planning Agent not found: {PLANNING_AGENT}"
            )

        result = subprocess.run(
            [
                sys.executable,
                str(PLANNING_AGENT)
            ],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=900
        )

        with status_lock:

            workflow_status.update({
                "status": (
                    "completed"
                    if result.returncode == 0
                    else "failed"
                ),
                "message": (
                    "Agent workflow completed successfully."
                    if result.returncode == 0
                    else "Agent workflow failed."
                ),
                "completed_at": current_time(),
                "return_code": result.returncode,
                "output": (result.stdout or "")[-12000:],
                "error": (result.stderr or "")[-12000:] or None
            })

    except Exception as error:

        with status_lock:

            workflow_status.update({
                "status": "failed",
                "message": "Could not execute the agent workflow.",
                "completed_at": current_time(),
                "error": str(error)
            })