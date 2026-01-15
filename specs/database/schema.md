# Database Schema Specification: AI-Powered Todo Chatbot

## Overview
This document outlines the updated database schema to support the AI-powered Todo Chatbot, including new tables for storing conversation history and messages to enable stateless server operations.

## Updated Schema

### 1. Existing Tables (Updated)

#### todos table
```sql
CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    task TEXT NOT NULL,
    completed BOOLEAN DEFAULT FALSE,
    due_date DATE,
    priority VARCHAR(20) DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
    category VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

**Changes from previous schema:**
- Added `user_id` column to associate todos with specific users
- Added `category` column for better organization
- Added `updated_at` timestamp for tracking changes

### 2. New Tables

#### conversations table
```sql
CREATE TABLE conversations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    title VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);
```

**Columns:**
- `id`: Unique identifier for the conversation
- `user_id`: Reference to the user who owns the conversation
- `title`: Auto-generated or user-defined title for the conversation
- `created_at`: Timestamp when the conversation was started
- `updated_at`: Timestamp when the conversation was last updated
- `is_active`: Flag indicating if the conversation is currently active

#### messages table
```sql
CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);
```

**Columns:**
- `id`: Unique identifier for the message
- `conversation_id`: Reference to the conversation this message belongs to
- `user_id`: Reference to the user who sent the message (or system user for AI responses)
- `role`: Role of the message sender (user, assistant, or system)
- `content`: The actual message content
- `timestamp`: When the message was created
- `metadata`: Additional data in JSON format (e.g., tool calls, AI model info, etc.)

## Indexes

### 1. Performance Indexes
```sql
-- Index for efficient todo retrieval by user
CREATE INDEX idx_todos_user_id ON todos(user_id);

-- Index for efficient todo retrieval by status
CREATE INDEX idx_todos_completed ON todos(completed);

-- Index for efficient todo retrieval by due date
CREATE INDEX idx_todos_due_date ON todos(due_date);

-- Index for efficient todo retrieval by priority
CREATE INDEX idx_todos_priority ON todos(priority);

-- Index for efficient conversation retrieval by user
CREATE INDEX idx_conversations_user_id ON conversations(user_id);

-- Index for efficient conversation retrieval by active status
CREATE INDEX idx_conversations_is_active ON conversations(is_active);

-- Index for efficient message retrieval by conversation
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);

-- Index for efficient message retrieval by user
CREATE INDEX idx_messages_user_id ON messages(user_id);

-- Index for chronological message retrieval
CREATE INDEX idx_messages_timestamp ON messages(timestamp);
```

### 2. Composite Indexes
```sql
-- Index for retrieving user's active conversations
CREATE INDEX idx_conversations_user_active ON conversations(user_id, is_active);

-- Index for retrieving messages in chronological order within a conversation
CREATE INDEX idx_messages_conversation_time ON messages(conversation_id, timestamp);
```

## Constraints and Relationships

### 1. Foreign Key Constraints
- `todos.user_id` references `users.id`
- `conversations.user_id` references `users.id`
- `messages.conversation_id` references `conversations.id` with cascade delete
- `messages.user_id` references `users.id`

### 2. Check Constraints
- `todos.priority` must be one of ('low', 'medium', 'high')
- `messages.role` must be one of ('user', 'assistant', 'system')

## Data Integrity Considerations

### 1. Cascade Operations
- When a conversation is deleted, all associated messages are automatically deleted (CASCADE)
- When a user is deleted, their todos, conversations, and messages should be handled appropriately

### 2. Default Values
- `created_at` and `updated_at` timestamps are automatically set
- `completed` defaults to FALSE for new todos
- `priority` defaults to 'medium' for new todos
- `is_active` defaults to TRUE for new conversations
- `timestamp` defaults to current time for new messages

## Migration Strategy

### 1. From Previous Schema
```sql
-- Add user_id to existing todos table
ALTER TABLE todos ADD COLUMN user_id INTEGER;
UPDATE todos SET user_id = 1 WHERE user_id IS NULL; -- Assign default user
ALTER TABLE todos ALTER COLUMN user_id SET NOT NULL;
ALTER TABLE todos ADD CONSTRAINT fk_todos_user FOREIGN KEY (user_id) REFERENCES users(id);

-- Add category column to todos
ALTER TABLE todos ADD COLUMN category VARCHAR(50);

-- Add updated_at column to todos
ALTER TABLE todos ADD COLUMN updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;

-- Create conversations table
CREATE TABLE conversations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    title VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Create messages table
CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

-- Create indexes
-- (Execute all CREATE INDEX statements listed above)
```

### 2. Rollback Strategy
```sql
-- Drop indexes (execute in reverse order of creation)
DROP INDEX IF EXISTS idx_messages_conversation_time;
DROP INDEX IF EXISTS idx_conversations_user_active;
-- (Drop all other indexes...)

-- Drop messages table
DROP TABLE IF EXISTS messages;

-- Drop conversations table
DROP TABLE IF EXISTS conversations;

-- Remove added columns from todos
ALTER TABLE todos DROP COLUMN IF EXISTS updated_at;
ALTER TABLE todos DROP COLUMN IF EXISTS category;
ALTER TABLE todos DROP CONSTRAINT IF EXISTS fk_todos_user;
ALTER TABLE todos DROP COLUMN IF EXISTS user_id;
```

## Performance Considerations

### 1. Query Optimization
- Queries filtering by user_id, status, and priority will be efficient due to indexes
- Message retrieval within conversations will be fast with the composite index
- Timestamp-based queries will benefit from the timestamp index

### 2. Storage Optimization
- Use TEXT type for content fields to accommodate variable-length content
- Use JSONB for metadata to allow flexible storage of additional information
- Regular cleanup of inactive conversations may be needed to manage storage

## Security Considerations
- All tables reference user_id to ensure data isolation between users
- Proper access controls should be implemented at the application layer
- Sensitive information should be encrypted at rest if necessary