# MCP (Model Context Protocol) Tools Specification

## Overview
This document defines the Model Context Protocol (MCP) tools that the AI Agent will use to perform CRUD operations on Todos. These tools provide a standardized interface between the AI agent and the backend todo management system.

## Security Requirements
- All MCP endpoints must be secured with appropriate authentication
- Follow OpenAI's domain allowlist requirements for secure communication
- Validate all inputs to prevent injection attacks
- Log all tool usage for audit purposes

## Tool Definitions

### 1. add_todo
**Purpose**: Create a new todo item

**Input Parameters**:
```json
{
  "task": {
    "type": "string",
    "description": "The task description",
    "required": true
  },
  "due_date": {
    "type": "string",
    "description": "Due date in ISO 8601 format (YYYY-MM-DD)",
    "required": false
  },
  "priority": {
    "type": "string",
    "description": "Priority level (low, medium, high)",
    "required": false,
    "default": "medium"
  },
  "category": {
    "type": "string",
    "description": "Category for the task",
    "required": false
  }
}
```

**Output**:
```json
{
  "success": {
    "type": "boolean",
    "description": "Indicates if the operation was successful"
  },
  "todo_id": {
    "type": "integer",
    "description": "ID of the newly created todo"
  },
  "message": {
    "type": "string",
    "description": "Status message"
  }
}
```

**Example Usage**:
```json
{
  "task": "Buy groceries",
  "due_date": "2023-12-25",
  "priority": "high",
  "category": "Personal"
}
```

### 2. get_todos
**Purpose**: Retrieve a list of todo items with optional filtering

**Input Parameters**:
```json
{
  "status": {
    "type": "string",
    "description": "Filter by status (all, pending, completed)",
    "required": false,
    "default": "all"
  },
  "priority": {
    "type": "string",
    "description": "Filter by priority (low, medium, high, all)",
    "required": false,
    "default": "all"
  },
  "category": {
    "type": "string",
    "description": "Filter by category",
    "required": false
  },
  "limit": {
    "type": "integer",
    "description": "Maximum number of results to return",
    "required": false,
    "default": 50
  },
  "offset": {
    "type": "integer",
    "description": "Number of results to skip (for pagination)",
    "required": false,
    "default": 0
  }
}
```

**Output**:
```json
{
  "success": {
    "type": "boolean",
    "description": "Indicates if the operation was successful"
  },
  "todos": {
    "type": "array",
    "items": {
      "type": "object",
      "properties": {
        "id": {"type": "integer"},
        "task": {"type": "string"},
        "completed": {"type": "boolean"},
        "due_date": {"type": "string"},
        "priority": {"type": "string"},
        "category": {"type": "string"},
        "created_at": {"type": "string"},
        "updated_at": {"type": "string"}
      }
    }
  },
  "total_count": {
    "type": "integer",
    "description": "Total number of todos matching the filter"
  },
  "message": {
    "type": "string",
    "description": "Status message"
  }
}
```

**Example Usage**:
```json
{
  "status": "pending",
  "priority": "high"
}
```

### 3. update_todo
**Purpose**: Update an existing todo item

**Input Parameters**:
```json
{
  "todo_id": {
    "type": "integer",
    "description": "ID of the todo to update",
    "required": true
  },
  "task": {
    "type": "string",
    "description": "New task description",
    "required": false
  },
  "completed": {
    "type": "boolean",
    "description": "Completion status",
    "required": false
  },
  "due_date": {
    "type": "string",
    "description": "New due date in ISO 8601 format",
    "required": false
  },
  "priority": {
    "type": "string",
    "description": "New priority level",
    "required": false
  },
  "category": {
    "type": "string",
    "description": "New category",
    "required": false
  }
}
```

**Output**:
```json
{
  "success": {
    "type": "boolean",
    "description": "Indicates if the operation was successful"
  },
  "todo": {
    "type": "object",
    "properties": {
      "id": {"type": "integer"},
      "task": {"type": "string"},
      "completed": {"type": "boolean"},
      "due_date": {"type": "string"},
      "priority": {"type": "string"},
      "category": {"type": "string"},
      "created_at": {"type": "string"},
      "updated_at": {"type": "string"}
    }
  },
  "message": {
    "type": "string",
    "description": "Status message"
  }
}
```

**Example Usage**:
```json
{
  "todo_id": 123,
  "completed": true
}
```

### 4. delete_todo
**Purpose**: Delete an existing todo item

**Input Parameters**:
```json
{
  "todo_id": {
    "type": "integer",
    "description": "ID of the todo to delete",
    "required": true
  }
}
```

**Output**:
```json
{
  "success": {
    "type": "boolean",
    "description": "Indicates if the operation was successful"
  },
  "message": {
    "type": "string",
    "description": "Status message"
  }
}
```

**Example Usage**:
```json
{
  "todo_id": 123
}
```

## MCP Server Configuration

### Endpoint Structure
```
POST /mcp/tools/add_todo
POST /mcp/tools/get_todos
POST /mcp/tools/update_todo
POST /mcp/tools/delete_todo
```

### Authentication
- Use JWT tokens for authentication
- Verify user identity before executing any tool
- Include user context in all operations

### Error Handling
- Return appropriate HTTP status codes (200 for success, 4xx for client errors, 5xx for server errors)
- Include detailed error messages in the response body
- Log all errors for debugging purposes

### Rate Limiting
- Implement rate limiting to prevent abuse
- Allow reasonable limits for legitimate usage
- Return 429 status code when limits are exceeded