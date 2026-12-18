import json
import os
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from botocore.exceptions import ClientError


dynamodb = boto3.resource("dynamodb")
collection_points_table = dynamodb.Table(os.environ["COLLECTION_POINTS_TABLE"])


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

    point_id = body.get("point_id")
    item_type = body.get("item_type")
    qty = body.get("qty")
    if (
        not isinstance(point_id, str)
        or not point_id.strip()
        or item_type not in ("blankets", "jackets")
        or isinstance(qty, bool)
        or not isinstance(qty, int)
        or qty <= 0
    ):
        return _response(400, {"error": "point_id, item_type, and a positive integer qty are required."})

    inventory_attribute = f"{item_type}_available"
    try:
        result = collection_points_table.update_item(
            Key={"point_id": point_id},
            UpdateExpression="SET #updated_at = :updated_at ADD #inventory :qty",
            ConditionExpression="attribute_exists(#point_id)",
            ExpressionAttributeNames={
                "#point_id": "point_id",
                "#inventory": inventory_attribute,
                "#updated_at": "updated_at",
            },
            ExpressionAttributeValues={
                ":qty": qty,
                ":updated_at": datetime.now(timezone.utc).isoformat(),
            },
            ReturnValues="ALL_NEW",
        )
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
            return _response(404, {"error": "Collection point not found."})
        raise

    return _response(200, result["Attributes"])
