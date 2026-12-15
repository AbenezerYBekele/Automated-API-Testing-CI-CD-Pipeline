"""JSON Schemas for TaskFlow responses: the contract the tests hold the API to."""

DATETIME = {"type": "string", "format": "date-time"}
NULLABLE_STRING = {"type": ["string", "null"]}

PROJECT = {
    "type": "object",
    "required": ["id", "name", "description", "taskCount", "createdAt", "updatedAt"],
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "name": {"type": "string", "minLength": 1, "maxLength": 100},
        "description": NULLABLE_STRING,
        "taskCount": {"type": "integer", "minimum": 0},
        "createdAt": DATETIME,
        "updatedAt": DATETIME,
    },
}

TASK = {
    "type": "object",
    "required": [
        "id",
        "projectId",
        "title",
        "description",
        "status",
        "priority",
        "dueDate",
        "isOverdue",
        "createdAt",
        "updatedAt",
        "completedAt",
    ],
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "projectId": {"type": "integer", "minimum": 1},
        "title": {"type": "string", "minLength": 1, "maxLength": 200},
        "description": NULLABLE_STRING,
        "status": {"enum": ["Todo", "InProgress", "Done"]},
        "priority": {"enum": ["Low", "Medium", "High"]},
        "dueDate": {"type": ["string", "null"], "format": "date"},
        "isOverdue": {"type": "boolean"},
        "createdAt": DATETIME,
        "updatedAt": DATETIME,
        "completedAt": {"type": ["string", "null"], "format": "date-time"},
    },
}


def paged(item_schema: dict) -> dict:
    return {
        "type": "object",
        "required": ["items", "page", "pageSize", "totalCount", "totalPages"],
        "properties": {
            "items": {"type": "array", "items": item_schema},
            "page": {"type": "integer", "minimum": 1},
            "pageSize": {"type": "integer", "minimum": 1, "maximum": 100},
            "totalCount": {"type": "integer", "minimum": 0},
            "totalPages": {"type": "integer", "minimum": 0},
        },
    }


PROBLEM = {
    "type": "object",
    "required": ["status", "title"],
    "properties": {"status": {"type": "integer"}, "title": {"type": "string"}},
}
