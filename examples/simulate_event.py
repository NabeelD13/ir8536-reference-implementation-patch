import argparse
import requests
import datetime
import json

def generate_event(event_type, node_name, target_node=None):
    now = datetime.datetime.utcnow().isoformat() + "Z"
    base_event = {
        "timestamp": now,
        "source_node": node_name,
        "event_type": event_type,
        "metadata": {
            "product_id": "ABC-123",
            "batch": "Batch42",
            "unit_count": 100
        }
    }

    if target_node:
        base_event["target_node"] = target_node

    return base_event

def send_event(event, port):
    url = f"http://localhost:{port}/api/trace_event"
    headers = {"Content-Type": "application/json"}

    try:
        response = requests.post(url, data=json.dumps(event), headers=headers)
        response.raise_for_status()
        print("Success: Event submitted successfully:", response.json())
    except requests.exceptions.RequestException as e:
        print("Failure: Failed to submit event:", e)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate a traceability event to a node.")
    parser.add_argument("--node", required=True, help="Node name (e.g., supplier-node)")
    parser.add_argument("--port", type=int, required=True, help="API port for the node (e.g., 5052)")
    parser.add_argument("--type", choices=["shipment", "handoff", "transformation"], default="shipment")
    parser.add_argument("--target", help="Optional target node (e.g., distributor-node)")

    args = parser.parse_args()

    event = generate_event(args.type, args.node, args.target)
    send_event(event, args.port)
