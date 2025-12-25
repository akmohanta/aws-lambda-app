import os
import json
import uuid
import time
import boto3
import decimal

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["DYNAMODB_TABLE_NAME"])

def _json(o):
    if isinstance(o, decimal.Decimal):
        return float(o)
    return o

def _resp(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, default=_json),
    }

def lambda_handler(event, context):
    try:
        # HTTP API mode (API Gateway)
        if "requestContext" in event and "http" in event["requestContext"]:
            method = event["requestContext"]["http"]["method"]
            path = event.get("rawPath", "")
            if path == "/tasks" and method == "GET":
                items = table.scan(Limit=100).get("Items", [])
                return _resp(200, items)
            if path == "/tasks" and method == "POST":
                data = json.loads(event.get("body") or "{}")
                task_id = data.get("id") or str(uuid.uuid4())
                item = {
                    "id": task_id,
                    "title": data.get("title", ""),
                    "completed": bool(data.get("completed", False)),
                    "created_at": int(time.time()),
                }
                table.put_item(Item=item)
                return _resp(201, item)
            if path.startswith("/tasks/") and method in ("GET", "PUT", "DELETE"):
                task_id = path.split("/")[-1]
                if method == "GET":
                    res = table.get_item(Key={"id": task_id})
                    if "Item" in res:
                        return _resp(200, res["Item"])
                    return _resp(404, {"message": "Not found"})
                if method == "PUT":
                    data = json.loads(event.get("body") or "{}")
                    expr, names, values = [], {}, {}
                    for k in ("title", "completed"):
                        if k in data:
                            names[f"#{k}"] = k
                            values[f":{k}"] = data[k]
                            expr.append(f"#{k} = :{k}")
                    if not expr:
                        return _resp(400, {"message": "No fields to update"})
                    table.update_item(
                        Key={"id": task_id},
                        UpdateExpression="SET " + ", ".join(expr),
                        ExpressionAttributeNames=names,
                        ExpressionAttributeValues=values,
                        ReturnValues="ALL_NEW",
                    )
                    res = table.get_item(Key={"id": task_id})
                    return _resp(200, res.get("Item"))
                if method == "DELETE":
                    table.delete_item(Key={"id": task_id})
                    return _resp(204, {})
        # Direct invoke mode (for CLI testing)
        action = event.get("action")
        if action == "list":
            return table.scan(Limit=100).get("Items", [])
        if action == "create":
            data = event.get("item", {})
            task_id = data.get("id") or str(uuid.uuid4())
            item = {
                "id": task_id,
                "title": data.get("title", ""),
                "completed": bool(data.get("completed", False)),
            }
            table.put_item(Item=item)
            return item
        if action == "get":
            res = table.get_item(Key={"id": event["id"]})
            return res.get("Item")
        if action == "update":
            task_id = event["id"]
            data = event.get("item", {})
            expr, names, values = [], {}, {}
            for k in ("title", "completed"):
                if k in data:
                    names[f"#{k}"] = k
                    values[f":{k}"] = data[k]
                    expr.append(f"#{k} = :{k}")
            if not expr:
                return {"message": "No fields"}
            table.update_item(
                Key={"id": task_id},
                UpdateExpression="SET " + ", ".join(expr),
                ExpressionAttributeNames=names,
                ExpressionAttributeValues=values,
            )
            return table.get_item(Key={"id": task_id}).get("Item")
        if action == "delete":
            table.delete_item(Key={"id": event["id"]})
            return {"message": "deleted"}
        return _resp(400, {"message": "Unsupported request"})
    except Exception as e:
        return _resp(500, {"message": str(e)})
