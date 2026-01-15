from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import Optional, Dict, Any
import uuid
from datetime import date
from ..database import get_session
from ..models import Todo, TodoCreate, User, Conversation, Message
from ..auth import get_current_user

router = APIRouter(prefix="/mcp/tools", tags=["mcp-tools"])

# Tool: add_todo
@router.post("/add_todo")
def add_todo(
    task: str,
    due_date: Optional[date] = None,
    priority: Optional[str] = "medium",
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new todo item.
    """
    # Validate priority
    if priority and priority not in ["low", "medium", "high"]:
        raise HTTPException(status_code=400, detail="Priority must be low, medium, or high")
    
    # Create new todo
    todo_data = {
        "title": task,
        "due_date": due_date,
        "priority": priority or "medium"
    }
    
    if category:
        todo_data["description"] = f"[{category}] {task}"
    else:
        todo_data["description"] = task
    
    new_todo = Todo(**todo_data, user_id=current_user.id)
    session.add(new_todo)
    session.commit()
    session.refresh(new_todo)
    
    return {
        "success": True,
        "todo_id": str(new_todo.id),
        "message": f"Task '{task}' added successfully"
    }


# Tool: get_todos
@router.post("/get_todos")
def get_todos(
    status: Optional[str] = "all",  # all, pending, completed
    priority: Optional[str] = "all",  # low, medium, high, all
    category: Optional[str] = None,
    limit: Optional[int] = 50,
    offset: Optional[int] = 0,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve a list of todo items with optional filtering.
    """
    # Validate parameters
    if status not in ["all", "pending", "completed"]:
        raise HTTPException(status_code=400, detail="Status must be all, pending, or completed")
    
    if priority not in ["all", "low", "medium", "high"]:
        raise HTTPException(status_code=400, detail="Priority must be all, low, medium, or high")
    
    # Build query
    query = select(Todo).where(Todo.user_id == current_user.id)
    
    # Apply status filter
    if status == "pending":
        query = query.where(Todo.completed == False)
    elif status == "completed":
        query = query.where(Todo.completed == True)
    
    # Apply priority filter
    if priority != "all":
        query = query.where(Todo.priority == priority)
    
    # Apply category filter (extracted from description)
    if category:
        query = query.where(Todo.description.contains(f"[{category}]"))
    
    # Apply pagination
    query = query.offset(offset).limit(limit)
    
    # Execute query
    results = session.exec(query).all()
    
    # Format response
    todos = []
    for todo in results:
        # Extract category from description if it exists
        category_extracted = None
        if todo.description and todo.description.startswith('['):
            # Extract category from format "[category] task"
            desc_parts = todo.description.split('] ', 1)
            if len(desc_parts) > 1:
                category_extracted = desc_parts[0][1:]  # Remove the opening bracket
        
        todos.append({
            "id": str(todo.id),
            "task": todo.title,
            "completed": todo.completed,
            "due_date": todo.due_date.isoformat() if todo.due_date else None,
            "priority": todo.priority,
            "category": category_extracted,
            "created_at": todo.created_at.isoformat(),
            "updated_at": todo.updated_at.isoformat()
        })
    
    return {
        "success": True,
        "todos": todos,
        "total_count": len(todos),
        "message": f"Retrieved {len(todos)} todos"
    }


# Tool: update_todo
@router.post("/update_todo")
def update_todo(
    todo_id: str,
    task: Optional[str] = None,
    completed: Optional[bool] = None,
    due_date: Optional[date] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update an existing todo item.
    """
    # Validate UUID
    try:
        todo_uuid = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid todo ID format")
    
    # Validate priority if provided
    if priority and priority not in ["low", "medium", "high"]:
        raise HTTPException(status_code=400, detail="Priority must be low, medium, or high")
    
    # Find the todo
    todo = session.get(Todo, todo_uuid)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    # Check if user owns the todo
    if todo.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this todo")
    
    # Update fields that are provided
    if task is not None:
        todo.title = task
    
    if completed is not None:
        todo.completed = completed
    
    if due_date is not None:
        todo.due_date = due_date
    
    if priority is not None:
        todo.priority = priority
    
    if category is not None:
        # Update description to include category
        todo.description = f"[{category}] {todo.title}"
    elif task is not None:
        # If task was updated but category wasn't provided, preserve existing category
        if todo.description and todo.description.startswith('['):
            # Extract existing category and update description
            desc_parts = todo.description.split('] ', 1)
            if len(desc_parts) > 1:
                existing_category = desc_parts[0][1:]
                todo.description = f"[{existing_category}] {task}"
        else:
            # No category in original description, just update task
            todo.description = task
    
    session.add(todo)
    session.commit()
    session.refresh(todo)
    
    # Extract category from description for response
    category_extracted = None
    if todo.description and todo.description.startswith('['):
        desc_parts = todo.description.split('] ', 1)
        if len(desc_parts) > 1:
            category_extracted = desc_parts[0][1:]
    
    return {
        "success": True,
        "todo": {
            "id": str(todo.id),
            "task": todo.title,
            "completed": todo.completed,
            "due_date": todo.due_date.isoformat() if todo.due_date else None,
            "priority": todo.priority,
            "category": category_extracted,
            "created_at": todo.created_at.isoformat(),
            "updated_at": todo.updated_at.isoformat()
        },
        "message": f"Todo '{todo.title}' updated successfully"
    }


# Tool: delete_todo
@router.post("/delete_todo")
def delete_todo(
    todo_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete an existing todo item.
    """
    # Validate UUID
    try:
        todo_uuid = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid todo ID format")
    
    # Find the todo
    todo = session.get(Todo, todo_uuid)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    # Check if user owns the todo
    if todo.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this todo")
    
    # Delete the todo
    session.delete(todo)
    session.commit()
    
    return {
        "success": True,
        "message": f"Todo '{todo.title}' deleted successfully"
    }