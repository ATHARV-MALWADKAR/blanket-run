import json
import os
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from botocore.exceptions import ClientError


dynamodb = boto3.resource("dynamodb")
deliveries_table = dynamodb.Table(os.environ["DELIVERIES_TABLE"])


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

    delivery_id = (event.get("pathParameters") or {}).get("id")
    volunteer_id = body.get("volunteer_id")
    if (
        not isinstance(delivery_id, str)
        or not delivery_id.strip()
        or not isinstance(volunteer_id, str)
        or not volunteer_id.strip()
    ):
        return _response(400, {"error": "A delivery id and volunteer_id are required."})

    try:
        result = deliveries_table.update_item(
            Key={"delivery_id": delivery_id},
            UpdateExpression="SET #status = :claimed, volunteer_id = :volunteer_id, updated_at = :updated_at",
            ConditionExpression="#status = :open",
            ExpressionAttributeNames={"#status": "status"},
            ExpressionAttributeValues={
                ":open": "OPEN",
                ":claimed": "CLAIMED",
                ":volunteer_id": volunteer_id,
                ":updated_at": datetime.now(timezone.utc).isoformat(),
            },
            ReturnValues="ALL_NEW",
        )
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
            return _response(
                409,
                {"error": "Already claimed by another volunteer — stock protected."},
            )
        raise

    return _response(200, result["Attributes"])
