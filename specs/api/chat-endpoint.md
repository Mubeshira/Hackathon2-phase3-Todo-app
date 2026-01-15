# API Design: /api/chat Endpoint

## Overview
This document specifies the design for the `/api/chat` endpoint that will handle user messages and return AI responses for the AI-powered Todo Chatbot. The endpoint will manage conversation state using the database to maintain a stateless server architecture.

## Endpoint Specification

### 1. Route Information
- **Method**: POST
- **Path**: `/api/chat`
- **Content-Type**: `application/json`
- **Authentication**: JWT Token (in Authorization header)

### 2. Request Format

#### Headers
```
Authorization: Bearer <jwt_token>
Content-Type: application/json
```

#### Body
```json
{
  "message": {
    "type": "string",
    "description": "The user's message to the chatbot",
    "required": true,
    "maxLength": 1000
  },
  "conversation_id": {
    "type": "integer",
    "description": "ID of the existing conversation (optional, creates new if not provided)",
    "required": false
  },
  "metadata": {
    "type": "object",
    "description": "Additional metadata for the message",
    "required": false,
    "properties": {
      "client_info": {
        "type": "string",
        "description": "Information about the client making the request"
      },
      "timestamp": {
        "type": "string",
        "description": "Client-side timestamp (will be overridden by server)"
      }
    }
  }
}
```

#### Example Request
```json
{
  "message": "Add a task to buy groceries",
  "conversation_id": 123,
  "metadata": {
    "client_info": "Next.js frontend"
  }
}
```

### 3. Response Format

#### Success Response (200 OK)
```json
{
  "success": {
    "type": "boolean",
    "value": true
  },
  "data": {
    "conversation_id": {
      "type": "integer",
      "description": "ID of the conversation"
    },
    "response": {
      "type": "string",
      "description": "The AI's response to the user's message"
    },
    "timestamp": {
      "type": "string",
      "format": "ISO 8601",
      "description": "Server timestamp of the response"
    }
  }
}
```

#### Example Success Response
```json
{
  "success": true,
  "data": {
    "conversation_id": 123,
    "response": "I've added the task 'buy groceries' to your list.",
    "timestamp": "2023-12-01T10:30:00Z"
  }
}
```

#### Error Response (4xx/5xx)
```json
{
  "success": {
    "type": "boolean",
    "value": false
  },
  "error": {
    "type": "object",
    "properties": {
      "code": {
        "type": "string",
        "description": "Error code"
      },
      "message": {
        "type": "string",
        "description": "Human-readable error message"
      },
      "details": {
        "type": "object",
        "description": "Additional error details (optional)"
      }
    }
  }
}
```

#### Example Error Response
```json
{
  "success": false,
  "error": {
    "code": "INVALID_INPUT",
    "message": "Message is required and cannot exceed 1000 characters"
  }
}
```

## Implementation Logic

### 1. Request Processing Flow
1. Authenticate user via JWT token
2. Validate request body parameters
3. Load conversation history from database (or create new conversation)
4. Store user message in database
5. Pass conversation history to AI service
6. Receive AI response
7. Store AI response in database
8. Return response to client

### 2. Conversation Management
- If `conversation_id` is provided, load existing conversation
- If `conversation_id` is not provided, create a new conversation
- Retrieve recent conversation history (e.g., last 10 messages) to provide context
- Update conversation's `updated_at` timestamp

### 3. Database Operations
- Insert user message into `messages` table
- Insert AI response into `messages` table
- Update conversation metadata if needed
- Maintain referential integrity with user ID

## Security Measures

### 1. Authentication
- Verify JWT token in Authorization header
- Extract user ID from token payload
- Ensure user can only access their own conversations

### 2. Input Validation
- Validate message length (max 1000 characters)
- Sanitize input to prevent injection attacks
- Validate conversation_id format if provided

### 3. Rate Limiting
- Implement rate limiting per user (e.g., 100 requests per hour)
- Track API usage for monitoring and billing

## Error Handling

### 1. Client Errors (4xx)
- 400 Bad Request: Invalid request format
- 401 Unauthorized: Invalid or missing JWT token
- 403 Forbidden: User trying to access another user's conversation
- 429 Too Many Requests: Rate limit exceeded

### 2. Server Errors (5xx)
- 500 Internal Server Error: Unexpected server error
- 502 Bad Gateway: Error communicating with AI service
- 503 Service Unavailable: AI service temporarily unavailable

### 3. Specific Error Codes
- `INVALID_INPUT`: Request parameters don't meet requirements
- `AUTH_FAILED`: Authentication failed
- `CONVERSATION_NOT_FOUND`: Provided conversation ID doesn't exist
- `AI_SERVICE_ERROR`: Error communicating with AI service
- `RATE_LIMIT_EXCEEDED`: User exceeded rate limit

## Performance Considerations

### 1. Caching
- Cache recent conversation histories
- Cache AI service responses for common queries (if appropriate)

### 2. Database Optimization
- Use indexed queries for conversation/message retrieval
- Implement pagination for very long conversations
- Optimize for read-heavy workload

### 3. AI Service Optimization
- Implement request queuing if needed
- Cache conversation context to minimize redundant processing
- Stream responses when possible to improve perceived performance

## Monitoring and Logging

### 1. Request Logging
- Log all incoming requests with user ID
- Log response times and status codes
- Log errors with stack traces

### 2. Business Metrics
- Track number of conversations created
- Monitor average response times
- Measure AI service success/error rates

### 3. Security Monitoring
- Log authentication failures
- Monitor for unusual usage patterns
- Track rate limit violations

## Testing Strategy

### 1. Unit Tests
- Test request validation logic
- Test authentication middleware
- Test error handling paths

### 2. Integration Tests
- Test end-to-end conversation flow
- Test database operations
- Test AI service integration

### 3. Load Tests
- Test performance under expected load
- Verify rate limiting functionality
- Test database performance under load