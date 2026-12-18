import json
import os
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from boto3.dynamodb.types import TypeSerializer
from botocore.exceptions import ClientError


dynamodb = boto3.resource("dynamodb")
deliveries_table = dynamodb.Table(os.environ["DELIVERIES_TABLE"])
shelters_table = dynamodb.Table(os.environ["SHELTERS_TABLE"])
serializer = TypeSerializer()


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


def _serialize_values(values):
    return {key: serializer.serialize(value) for key, value in values.items()}


def _optional_body_is_valid(event):
    body = event.get("body")
    if body in (None, ""):
        return True
    if isinstance(body, str):
        try:
            json.loads(body)
            return True
        except json.JSONDecodeError:
            return False
    return isinstance(body, dict)


def lambda_handler(event, context):
    if not _optional_body_is_valid(event):
        return _response(400, {"error": "Request body must be valid JSON."})

    delivery_id = (event.get("pathParameters") or {}).get("id")
    if not isinstance(delivery_id, str) or not delivery_id.strip():
        return _response(400, {"error": "A delivery id is required."})

    delivery = deliveries_table.get_item(Key={"delivery_id": delivery_id}).get("Item")
    if delivery is None:
        return _response(404, {"error": "Delivery not found."})

    shelter_id = delivery.get("shelter_id")
    item_type = delivery.get("item_type")
    qty = delivery.get("qty")
    if (
        not isinstance(shelter_id, str)
        or not shelter_id
        or item_type not in ("blankets", "jackets")
        or isinstance(qty, bool)
        or not isinstance(qty, (int, Decimal))
        or qty <= 0
        or (isinstance(qty, Decimal) and qty != qty.to_integral_value())
    ):
        return _response(400, {"error": "Delivery is missing valid shelter, item type, or quantity data."})

    shelter = shelters_table.get_item(Key={"shelter_id": shelter_id}).get("Item")
    if shelter is None:
        return _response(404, {"error": "Shelter not found."})

    need_attribute = f"{item_type}_needed"
    previous_need = shelter.get(need_attribute)
    if previous_need is None:
        updated_need = 0
        shelter_condition = "attribute_not_exists(#need)"
        expression_values = {
            ":updated_need": 0,
        }
    elif (
        isinstance(previous_need, (int, Decimal))
        and not isinstance(previous_need, bool)
        and (
            not isinstance(previous_need, Decimal)
            or previous_need == previous_need.to_integral_value()
        )
    ):
        updated_need = max(int(previous_need) - int(qty), 0)
        shelter_condition = "#need = :previous_need"
        expression_values = {
            ":updated_need": updated_need,
            ":previous_need": previous_need,
        }
    else:
        return _response(400, {"error": "Shelter need count is invalid."})

    updated_at = datetime.now(timezone.utc).isoformat()
    transaction = {
        "TransactItems": [
            {
                "Update": {
                    "TableName": os.environ["DELIVERIES_TABLE"],
                    "Key": _serialize_values({"delivery_id": delivery_id}),
                    "UpdateExpression": "SET #status = :delivered, #updated_at = :updated_at",
                    "ConditionExpression": "#status IN (:claimed, :in_transit)",
                    "ExpressionAttributeNames": {
                        "#status": "status",
                        "#updated_at": "updated_at",
                    },
                    "ExpressionAttributeValues": _serialize_values(
                        {
                            ":delivered": "DELIVERED",
                            ":claimed": "CLAIMED",
                            ":in_transit": "IN_TRANSIT",
                            ":updated_at": updated_at,
                        }
                    ),
                }
            },
            {
                "Update": {
                    "TableName": os.environ["SHELTERS_TABLE"],
                    "Key": _serialize_values({"shelter_id": shelter_id}),
                    "UpdateExpression": "SET #need = :updated_need, #updated_at = :updated_at",
                    "ConditionExpression": shelter_condition,
                    "ExpressionAttributeNames": {
                        "#need": need_attribute,
                        "#updated_at": "updated_at",
                    },
                    "ExpressionAttributeValues": _serialize_values(
                        {
                            **expression_values,
                            ":updated_at": updated_at,
                        }
                    ),
                }
            },
        ]
    }

    try:
        dynamodb.meta.client.transact_write_items(**transaction)
    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")
        if error_code == "TransactionCanceledException":
            return _response(
                409,
                {"error": "Delivery status or shelter need changed; completion was not applied."},
            )
        raise

    delivery["status"] = "DELIVERED"
    delivery["updated_at"] = updated_at
    return _response(200, delivery)
