import argparse
import json
from datetime import datetime, timezone

try:
    import boto3  # type: ignore
    from decimal import Decimal
except ImportError:
    boto3 = None

NOW = datetime.now(timezone.utc).isoformat()

COLLECTION_POINTS = [
    {
        "point_id": "cp_kothrud",
        "name": "Kothrud Community Depot",
        "lat": 18.5074,
        "lng": 73.8077,
        "blankets_available": 25,
        "jackets_available": 12,
        "updated_at": NOW,
    },
    {
        "point_id": "cp_shivajinagar",
        "name": "Shivajinagar Central Hub",
        "lat": 18.5314,
        "lng": 73.8446,
        "blankets_available": 40,
        "jackets_available": 20,
        "updated_at": NOW,
    },
    {
        "point_id": "cp_deccan",
        "name": "Deccan Gymkhana Drop-off",
        "lat": 18.5167,
        "lng": 73.8415,
        "blankets_available": 18,
        "jackets_available": 8,
        "updated_at": NOW,
    },
    {
        "point_id": "cp_kondhwa",
        "name": "Kondhwa Relief Center",
        "lat": 18.4695,
        "lng": 73.8890,
        "blankets_available": 30,
        "jackets_available": 15,
        "updated_at": NOW,
    },
]

SHELTERS = [
    {
        "shelter_id": "sh_karvenagar",
        "name": "Karvenagar Night Shelter",
        "lat": 18.4910,
        "lng": 73.8165,
        "blankets_needed": 15,
        "jackets_needed": 6,
        "urgency": "HIGH",
        "updated_at": NOW,
    },
    {
        "shelter_id": "sh_swargate",
        "name": "Swargate Transit Shelter",
        "lat": 18.5018,
        "lng": 73.8636,
        "blankets_needed": 20,
        "jackets_needed": 10,
        "urgency": "HIGH",
        "updated_at": NOW,
    },
    {
        "shelter_id": "sh_wakad",
        "name": "Wakad Roadside Relief Camp",
        "lat": 18.5913,
        "lng": 73.7389,
        "blankets_needed": 10,
        "jackets_needed": 5,
        "urgency": "MEDIUM",
        "updated_at": NOW,
    },
    {
        "shelter_id": "sh_hadapsar",
        "name": "Hadapsar Winter Care Home",
        "lat": 18.5089,
        "lng": 73.9259,
        "blankets_needed": 8,
        "jackets_needed": 4,
        "urgency": "LOW",
        "updated_at": NOW,
    },
]

DELIVERIES = [
    {
        "delivery_id": "del_001",
        "point_id": "cp_kothrud",
        "shelter_id": "sh_karvenagar",
        "volunteer_id": None,
        "item_type": "blankets",
        "qty": 10,
        "status": "OPEN",
        "updated_at": NOW,
    },
    {
        "delivery_id": "del_002",
        "point_id": "cp_shivajinagar",
        "shelter_id": "sh_swargate",
        "volunteer_id": None,
        "item_type": "blankets",
        "qty": 15,
        "status": "OPEN",
        "updated_at": NOW,
    },
    {
        "delivery_id": "del_003",
        "point_id": "cp_deccan",
        "shelter_id": "sh_wakad",
        "volunteer_id": None,
        "item_type": "jackets",
        "qty": 5,
        "status": "OPEN",
        "updated_at": NOW,
    },
    {
        "delivery_id": "del_004",
        "point_id": "cp_kondhwa",
        "shelter_id": "sh_hadapsar",
        "volunteer_id": None,
        "item_type": "blankets",
        "qty": 8,
        "status": "OPEN",
        "updated_at": NOW,
    },
]


def export_json(output_path: str = "scripts/sample_dashboard.json"):
    payload = {
        "collection_points": COLLECTION_POINTS,
        "shelters": SHELTERS,
        "deliveries": DELIVERIES,
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Exported sample data to {output_path}")


def _to_dynamo(item: dict) -> dict:
    return json.loads(json.dumps(item), parse_float=Decimal)


def seed_dynamodb(region: str = "ap-south-1", endpoint_url: str | None = None):
    if boto3 is None:
        raise RuntimeError("Install boto3 first: pip install boto3")

    dynamodb = boto3.resource("dynamodb", region_name=region, endpoint_url=endpoint_url)

    tables = {
        "blanket-run-backend-CollectionPointsTable-1QH69L3DF01T2": COLLECTION_POINTS,
        "blanket-run-backend-SheltersTable-1POGUAFEBN7YU": SHELTERS,
        "blanket-run-backend-DeliveriesTable-1A0J1UQVZG838": DELIVERIES,
    }

    for table_name, items in tables.items():
        table = dynamodb.Table(table_name)
        with table.batch_writer() as batch:
            for item in items:
                batch.put_item(Item=_to_dynamo(item))
        print(f"Seeded {len(items)} items into {table_name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed Blanket Run Pune sample data")
    parser.add_argument(
        "--export-json",
        action="store_true",
        help="Write sample_dashboard.json for frontend testing",
    )
    parser.add_argument(
        "--dynamodb", action="store_true", help="Seed AWS DynamoDB tables"
    )
    parser.add_argument("--region", default="ap-south-1", help="AWS region")
    parser.add_argument(
        "--endpoint-url",
        default=None,
        help="Optional LocalStack/DynamoDB Local endpoint",
    )
    args = parser.parse_args()

    if args.export_json or (not args.export_json and not args.dynamodb):
        export_json()
    if args.dynamodb:
        seed_dynamodb(region=args.region, endpoint_url=args.endpoint_url)
