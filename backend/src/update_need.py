import json
import os
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from botocore.exceptions import ClientError


dynamodb = boto3.resource("dynamodb")
shelters_table = dynamodb.Table(os.environ["SHELTERS_TABLE"])


def _json_default(value):
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    raise TypeError("Unsupported value for JSON serialization")


def _response(status_code, payload):
    return {
        "statusCode": status_code,
        "headers": {
            "Access-Control-Allow-Origin": "*",
            "Content-Type": "application/json",
        },
        "body": json.dumps(payload, default=_json_default),
    }


def _parse_body(event):
    try:
        body = event.get("body")
        if isinstance(body, str):
            body = json.loads(body)
        if not isinstance(body, dict):
            raise ValueError
        return body
    except (AttributeError, json.JSONDecodeError, TypeError, ValueError):
        return None


def lambda_handler(event, context):
    body = _parse_body(event)
    if body is None:
        return _response(400, {"error": "Request body must be valid JSON."})

    shelter_id = (event.get("pathParameters") or {}).get("id")
    blankets_needed = body.get("blankets_needed")
    jackets_needed = body.get("jackets_needed")
    urgency = body.get("urgency")
    if (
        not isinstance(shelter_id, str)
        or not shelter_id.strip()
        or isinstance(blankets_needed, bool)
        or not isinstance(blankets_needed, int)
        or blankets_needed < 0
        or isinstance(jackets_needed, bool)
        or not isinstance(jackets_needed, int)
        or jackets_needed < 0
        or urgency not in ("LOW", "MEDIUM", "HIGH")
    ):
        return _response(400, {"error": "A valid shelter id, non-negative need counts, and urgency are required."})

    try:
        result = shelters_table.update_item(
            Key={"shelter_id": shelter_id},
            UpdateExpression=(
                "SET blankets_needed = :blankets_needed, "
                "jackets_needed = :jackets_needed, urgency = :urgency, "
                "updated_at = :updated_at"
            ),
            ConditionExpression="attribute_exists(shelter_id)",
            ExpressionAttributeValues={
                ":blankets_needed": blankets_needed,
                ":jackets_needed": jackets_needed,
                ":urgency": urgency,
                ":updated_at": datetime.now(timezone.utc).isoformat(),
            },
            ReturnValues="ALL_NEW",
        )
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
            return _response(404, {"error": "Shelter not found."})
        raise

    return _response(200, result["Attributes"])
