"""Esquemas JSON (contratos) de las respuestas de la API."""

USER = {
    "type": "object",
    "required": ["id", "email", "fullName", "role"],
    "properties": {
        "id": {"type": "integer"},
        "email": {"type": "string", "format": "email"},
        "fullName": {"type": "string"},
        "role": {"enum": ["USER", "AGENT", "ADMIN"]},
    },
    "additionalProperties": False,
}

AUTH = {
    "type": "object",
    "required": ["token", "tokenType", "expiresInSeconds", "user"],
    "properties": {
        "token": {"type": "string", "pattern": r"^[\w-]+\.[\w-]+\.[\w-]+$"},
        "tokenType": {"const": "Bearer"},
        "expiresInSeconds": {"type": "integer", "minimum": 1},
        "user": USER,
    },
}

TICKET = {
    "type": "object",
    "required": ["id", "title", "description", "priority", "status", "category", "reporter",
                 "assignee", "createdAt", "updatedAt", "dueAt", "resolvedAt", "slaBreached"],
    "properties": {
        "id": {"type": "integer"},
        "title": {"type": "string", "minLength": 5, "maxLength": 150},
        "description": {"type": "string"},
        "priority": {"enum": ["LOW", "MEDIUM", "HIGH", "CRITICAL"]},
        "status": {"enum": ["OPEN", "IN_PROGRESS", "ON_HOLD", "RESOLVED", "CLOSED", "CANCELLED"]},
        "category": {"type": "string"},
        "reporter": USER,
        "assignee": {"anyOf": [USER, {"type": "null"}]},
        "createdAt": {"type": "string", "format": "date-time"},
        "updatedAt": {"type": "string", "format": "date-time"},
        "dueAt": {"type": "string", "format": "date-time"},
        "resolvedAt": {"type": ["string", "null"]},
        "slaBreached": {"type": "boolean"},
    },
}

PAGE_OF_TICKETS = {
    "type": "object",
    "required": ["content", "page", "size", "totalElements", "totalPages"],
    "properties": {
        "content": {"type": "array", "items": TICKET},
        "page": {"type": "integer", "minimum": 0},
        "size": {"type": "integer", "minimum": 1},
        "totalElements": {"type": "integer", "minimum": 0},
        "totalPages": {"type": "integer", "minimum": 0},
    },
}

ERROR = {
    "type": "object",
    "required": ["timestamp", "status", "error", "message", "path"],
    "properties": {
        "status": {"type": "integer"},
        "message": {"type": "string"},
        "path": {"type": "string"},
        "fieldErrors": {"type": ["object", "null"]},
    },
}

DASHBOARD = {
    "type": "object",
    "required": ["total", "byStatus", "byPriority", "activeSlaBreached"],
    "properties": {
        "total": {"type": "integer"},
        "byStatus": {"type": "object", "required": ["OPEN", "IN_PROGRESS", "ON_HOLD", "RESOLVED", "CLOSED", "CANCELLED"]},
        "byPriority": {"type": "object", "required": ["LOW", "MEDIUM", "HIGH", "CRITICAL"]},
        "activeSlaBreached": {"type": "integer", "minimum": 0},
    },
}
