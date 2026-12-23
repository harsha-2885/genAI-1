import json
from pathlib import Path

# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Identified bargains file
BARGAINS_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "identified_bargains.json"
)


# Load identified bargains
def load_bargains():

    if not BARGAINS_FILE.exists():
        print("No identified bargains file found.")
        return []

    with open(BARGAINS_FILE, "r", encoding="utf-8") as file:
        bargains = json.load(file)

    print(f"Loaded {len(bargains)} identified bargains.")

    return bargains


# Generate a notification message for a bargain
def generate_notification(deal):

    title = deal.get("title", "Unknown Product")
    advertised_price = deal.get("price", 0)
    market_price = deal.get("predicted_market_price", 0)
    savings = deal.get("potential_savings", 0)
    discount = deal.get("discount_percentage", 0)
    link = deal.get("link", "")

    message = f"""
🔥 GREAT DEAL FOUND!

Product: {title}

Deal Price: ${advertised_price:.2f}
Estimated Market Value: ${market_price:.2f}

Potential Savings: ${savings:.2f}
Estimated Discount: {discount:.1f}%

Check out this deal:
{link}
"""

    return message.strip()



# Display notifications for all bargains
def send_notifications(bargains):

    if not bargains:
        print("\nNo bargains available for notifications.")
        return

    print("\n========== DEAL NOTIFICATIONS ==========")

    for index, deal in enumerate(bargains, start=1):

        notification = generate_notification(deal)

        print(f"\nNotification {index}")
        print("-" * 50)
        print(notification)
        print("-" * 50)

    print("\nAll notifications generated successfully!")


    # Main execution
def main():

    print("\n========== MESSAGING AGENT STARTED ==========")

    # Step 1: Load identified bargains
    bargains = load_bargains()

    # Step 2: Generate and display notifications
    send_notifications(bargains)

    print("\n========== MESSAGING AGENT COMPLETED ==========")


if __name__ == "__main__":
    main()