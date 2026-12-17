import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import threading
import urllib.error
import urllib.request


def claim_bundle(api_url: str, delivery_id: str, volunteer_id: str, barrier: threading.Barrier):
    url = f"{api_url.rstrip('/')}/deliveries/{delivery_id}/claim"
    payload = json.dumps({"volunteer_id": volunteer_id}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    # Wait until both threads are ready so they fire simultaneously
    barrier.wait()

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return volunteer_id, resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return volunteer_id, e.code, e.read().decode("utf-8")
    except Exception as e:
        return volunteer_id, 0, str(e)


def run_test(api_url: str, delivery_id: str):
    volunteers = ["vol_alpha", "vol_beta"]
    barrier = threading.Barrier(len(volunteers))

    print(f"Firing {len(volunteers)} simultaneous claims on '{delivery_id}'...\n")

    results = []
    with ThreadPoolExecutor(max_workers=len(volunteers)) as executor:
        futures = [
            executor.submit(claim_bundle, api_url, delivery_id, vol, barrier)
            for vol in volunteers
        ]
        for f in as_completed(futures):
            vol, status, body = f.result()
            results.append((vol, status, body))
            print(f"[{vol}] HTTP {status} -> {body}")

    statuses = sorted(r[1] for r in results)
    print("\n--- Verdict ---")
    if statuses == [200, 409]:
        print("PASS: Exactly one volunteer claimed the bundle; the other was blocked (409 Conflict).")
    else:
        print(f"CHECK: Expected [200, 409], got {statuses}. (Make sure the delivery starts as OPEN.)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test Blanket Run atomic claim race condition")
    parser.add_argument("--api-url", required=True, help="Base API Gateway or local URL (e.g. https://xxxx.execute-api.ap-south-1.amazonaws.com)")
    parser.add_argument("--delivery-id", default="del_001", help="Open delivery_id to contest")
    args = parser.parse_args()

    run_test(args.api_url, args.delivery_id)