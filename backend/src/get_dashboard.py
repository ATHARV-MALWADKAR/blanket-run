import json
import os
from decimal import Decimal

import boto3


dynamodb = boto3.resource("dynamodb")
collection_points_table = dynamodb.Table(os.environ["COLLECTION_POINTS_TABLE"])
shelters_table = dynamodb.Table(os.environ["SHELTERS_TABLE"])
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


def _scan_all(table):
    items = []
    result = table.scan()
    items.extend(result.get("Items", []))
    while result.get("LastEvaluatedKey"):
        result = table.scan(ExclusiveStartKey=result["LastEvaluatedKey"])
        items.extend(result.get("Items", []))
    return items


def lambda_handler(event, context):
    return _response(
        200,
        {
            "collection_points": _scan_all(collection_points_table),
            "shelters": _scan_all(shelters_table),
            "deliveries": _scan_all(deliveries_table),
        },
    )
