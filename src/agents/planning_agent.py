
import subprocess
import sys
import json
import logging
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FOLDER = PROJECT_ROOT / "data" / "processed"
MEMORY_FILE = DATA_FOLDER / "notified_deals.json"
BARGAINS_FILE = DATA_FOLDER / "identified_bargains.json"
SCANNED_FILE = DATA_FOLDER / "scanned_deals.json"

LOG_FOLDER = PROJECT_ROOT / "data" / "logs"
LOG_FILE = LOG_FOLDER / "agent_workflow.log"

LOG_FOLDER.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

logger = logging.getLogger(__name__)

AGENTS = [
    {
        "name": "Scanner Agent",
        "script": "src/agents/test_scanner.py"
    },
    {
        "name": "Bargain Finder Agent",
        "script": "src/agents/bargain_finder.py"
    }
]


def load_json(file_path, default):
    if not file_path.exists():
        return default

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read().strip()
            return json.loads(content) if content else default
    except (json.JSONDecodeError, OSError) as error:
        logger.error("Could not read %s: %s", file_path, error)
        return default


def save_memory(deal_links):
    DATA_FOLDER.mkdir(parents=True, exist_ok=True)

    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(sorted(deal_links), file, indent=4)

    logger.info("Saved %d deal links to memory.", len(deal_links))


def run_agent(agent):
    name = agent["name"]
    script_path = PROJECT_ROOT / agent["script"]

    print(f"\n========== {name} ==========")
    logger.info("%s started.", name)

    if not script_path.exists():
        logger.error("%s script not found: %s", name, script_path)
        print(f"ERROR: Script not found: {script_path}")
        return False

    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False
        )

        if result.stdout:
            print(result.stdout, end="")
            logger.info("%s output:\n%s", name, result.stdout)

        if result.stderr:
            print(result.stderr, end="", file=sys.stderr)
            logger.warning("%s errors/output:\n%s", name, result.stderr)

        if result.returncode == 0:
            logger.info("%s completed successfully.", name)
            print(f"\n{name} completed successfully.")
            return True

        logger.error(
            "%s failed with return code %s.",
            name,
            result.returncode
        )
        return False

    except Exception:
        logger.exception("Unexpected error while running %s.", name)
        return False


def filter_new_bargains():
    previous_links = set(load_json(MEMORY_FILE, []))
    bargains = load_json(BARGAINS_FILE, [])

    new_bargains = [
        deal for deal in bargains
        if deal.get("link") and deal.get("link") not in previous_links
    ]

    logger.info(
        "Bargains: total=%d, previously processed=%d, new=%d",
        len(bargains),
        len(previous_links),
        len(new_bargains)
    )

    print(f"\nTotal bargains: {len(bargains)}")
    print(f"Previously processed: {len(previous_links)}")
    print(f"New bargains: {len(new_bargains)}")

    return new_bargains, previous_links


def main():
    print("\n========== PLANNING AGENT STARTED ==========")
    logger.info("Planning Agent workflow started.")

    for agent in AGENTS:
        if not run_agent(agent):
            logger.error("Workflow stopped because %s failed.", agent["name"])
            print("\nWorkflow stopped because an agent failed.")
            return

    scanned_deals = load_json(SCANNED_FILE, [])
    logger.info("Scanner discovered %d deals.", len(scanned_deals))

    new_bargains, previous_links = filter_new_bargains()

    if new_bargains:
        print("\nNew bargains are ready for messaging.")

        from messaging_agent import send_notifications

        send_notifications(new_bargains)

        for deal in new_bargains:
            previous_links.add(deal["link"])

        save_memory(previous_links)
        logger.info("Terminal notifications generated for %d bargains.", len(new_bargains))

    else:
        print("\nNo new bargains available for notifications.")
        logger.info("No new bargains available for notifications.")

    logger.info("Planning Agent workflow completed.")
    print("\n========== PLANNING AGENT COMPLETED ==========")
    print(f"\nLog file: {LOG_FILE}")


if __name__ == "__main__":
    main()
