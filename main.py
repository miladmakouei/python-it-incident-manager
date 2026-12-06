
import json
from pathlib import Path
from datetime import datetime


DATA_FILE = Path("incidents.json")

PRIORITY_LEVELS = {
    ("High", "High"): "Critical",
    ("High", "Medium"): "High",
    ("High", "Low"): "Medium",
    ("Medium", "High"): "High",
    ("Medium", "Medium"): "Medium",
    ("Medium", "Low"): "Low",
    ("Low", "High"): "Medium",
    ("Low", "Medium"): "Low",
    ("Low", "Low"): "Low",
}

VALID_LEVELS = ["High", "Medium", "Low"]
VALID_STATUSES = ["Open", "In Progress", "Resolved"]


def load_incidents():
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            print("Warning: Invalid data format. Starting with an empty list.")
            return []

        return data

    except (json.JSONDecodeError, OSError):
        print("Warning: Could not read incident data.")
        return []


def save_incidents(incidents):
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(incidents, file, indent=4, ensure_ascii=False)


def get_priority(severity, impact):
    return PRIORITY_LEVELS[(severity, impact)]


def generate_id(incidents):
    if not incidents:
        return 1001

    return max(item["id"] for item in incidents) + 1


def add_incident(incidents):
    print("\n--- Register New Incident ---")

    title = input("Incident title: ").strip()
    description = input("Description: ").strip()

    if not title or not description:
        print("Title and description cannot be empty.")
        return

    print("\nSeverity: High / Medium / Low")
    severity = input("Severity: ").strip().capitalize()

    print("\nImpact: High / Medium / Low")
    impact = input("Impact: ").strip().capitalize()

    if severity not in VALID_LEVELS or impact not in VALID_LEVELS:
        print("Invalid severity or impact.")
        return

    priority = get_priority(severity, impact)

    incident = {
        "id": generate_id(incidents),
        "title": title,
        "description": description,
        "severity": severity,
        "impact": impact,
        "priority": priority,
        "status": "Open",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    incidents.append(incident)
    save_incidents(incidents)

    print(f"\nIncident #{incident['id']} registered successfully.")
    print(f"Assigned priority: {priority}")


def list_incidents(incidents):
    if not incidents:
        print("\nNo incidents found.")
        return

    priority_order = {
        "Critical": 1,
        "High": 2,
        "Medium": 3,
        "Low": 4
    }

    sorted_incidents = sorted(
        incidents,
        key=lambda item: (
            priority_order.get(item["priority"], 5),
            item["created_at"]
        )
    )

    print("\n--- Incident List ---")

    for item in sorted_incidents:
        print("-" * 45)
        print(f"ID: {item['id']}")
        print(f"Title: {item['title']}")
        print(f"Priority: {item['priority']}")
        print(f"Status: {item['status']}")
        print(f"Created: {item['created_at']}")


def update_status(incidents):
    try:
        incident_id = int(input("\nEnter incident ID: "))
    except ValueError:
        print("Please enter a valid numeric ID.")
        return

    incident = next(
        (item for item in incidents if item["id"] == incident_id),
        None
    )

    if incident is None:
        print("Incident not found.")
        return

    print("\nAvailable statuses:")
    for index, status in enumerate(VALID_STATUSES, start=1):
        print(f"{index}. {status}")

    try:
        choice = int(input("Choose status: "))

        if choice < 1 or choice > len(VALID_STATUSES):
            raise ValueError

    except ValueError:
        print("Invalid status selection.")
        return

    incident["status"] = VALID_STATUSES[choice - 1]
    incident["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    save_incidents(incidents)

    print("Incident status updated successfully.")


def show_report(incidents):
    total = len(incidents)

    if total == 0:
        print("\nNo data available for reporting.")
        return

    print("\n--- Incident Report ---")
    print(f"Total incidents: {total}")

    for priority in ["Critical", "High", "Medium", "Low"]:
        count = sum(
            item["priority"] == priority
            for item in incidents
        )
        print(f"{priority}: {count}")

    for status in VALID_STATUSES:
        count = sum(
            item["status"] == status
            for item in incidents
        )
        print(f"{status}: {count}")


def main():
    incidents = load_incidents()

    while True:
        print("\n========== IT INCIDENT MANAGER ==========")
        print("1. Register incident")
        print("2. View incidents")
        print("3. Update incident status")
        print("4. View report")
        print("5. Exit")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            add_incident(incidents)

        elif choice == "2":
            list_incidents(incidents)

        elif choice == "3":
            update_status(incidents)

        elif choice == "4":
            show_report(incidents)

        elif choice == "5":
            print("Goodbye!")
            break

        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
