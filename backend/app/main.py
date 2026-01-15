

# from fastapi import FastAPI, Depends, HTTPException, Body
# from fastapi.middleware.cors import CORSMiddleware
# from sqlmodel import Session, select, SQLModel  # SQLModel add kiya
# from typing import Optional, List
# from datetime import datetime, timezone
# from pydantic import BaseModel
# from uuid import UUID

# # Absolute Imports
# from backend.app.database import get_session, engine, create_db_and_tables # Import update kiya
# from backend.app.openai_agent import process_chat_request
# from backend.app.models import User, Message, Conversation, Todo 
# from backend.app import auth 

# app = FastAPI()

# # --- DATABASE STARTUP LOGIC ---
# # Ye server chalte hi missing tables bana dega
# @app.on_event("startup")
# def on_startup():
#     print("Checking and creating database tables...")
#     create_db_and_tables()

# # CORS Setup
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Auth Router
# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])

# # --- TODOS MODELS ---
# class TodoCreate(BaseModel):
#     title: str

# class TodoUpdate(BaseModel):
#     title: Optional[str] = None
#     completed: Optional[bool] = None

# # --- TODOS ROUTES ---

# @app.get("/todos", response_model=List[Todo])
# @app.get("/todos/", response_model=List[Todo])
# async def get_todos(
#     current_user: User = Depends(auth.get_current_user), 
#     session: Session = Depends(get_session)
# ):
#     statement = select(Todo).where(Todo.user_id == current_user.id)
#     return session.exec(statement).all()

# @app.post("/todos", response_model=Todo)
# @app.post("/todos/", response_model=Todo)
# async def create_todo(
#     todo_in: TodoCreate,
#     current_user: User = Depends(auth.get_current_user),
#     session: Session = Depends(get_session)
# ):
#     new_todo = Todo(title=todo_in.title, user_id=current_user.id)
#     session.add(new_todo)
#     session.commit()
#     session.refresh(new_todo)
#     return new_todo

# @app.put("/todos/{todo_id}")
# @app.put("/todos/{todo_id}/")
# async def update_todo(
#     todo_id: UUID,
#     todo_in: TodoUpdate,
#     current_user: User = Depends(auth.get_current_user),
#     session: Session = Depends(get_session)
# ):
#     todo = session.get(Todo, todo_id)
#     if not todo or todo.user_id != current_user.id:
#         raise HTTPException(status_code=404, detail="Todo not found")
    
#     todo_data = todo_in.dict(exclude_unset=True)
#     for key, value in todo_data.items():
#         setattr(todo, key, value)
    
#     session.add(todo)
#     session.commit()
#     session.refresh(todo)
#     return todo

# @app.delete("/todos/{todo_id}")
# @app.delete("/todos/{todo_id}/")
# async def delete_todo(
#     todo_id: UUID,
#     current_user: User = Depends(auth.get_current_user),
#     session: Session = Depends(get_session)
# ):
#     todo = session.get(Todo, todo_id)
#     if not todo or todo.user_id != current_user.id:
#         raise HTTPException(status_code=404, detail="Todo not found")
    
#     session.delete(todo)
#     session.commit()
#     return {"success": True, "message": "Todo deleted"}

# # --- AI CHAT SECTION ---
# class ChatRequest(BaseModel):
#     message: str
#     conversation_id: Optional[str] = None

# @app.get("/")
# def read_root():
#     return {"status": "online", "message": "AI Todo Backend is running"}

# @app.post("/api/chat")
# async def chat_endpoint(
#     request: ChatRequest = Body(...), 
#     current_user: User = Depends(auth.get_current_user), 
#     session: Session = Depends(get_session)
# ):
#     if not request.message.strip():
#         raise HTTPException(status_code=400, detail="Message cannot be empty")

#     # 1. Conversation Find or Create
#     conversation = None
#     if request.conversation_id and request.conversation_id not in ["null", "undefined", ""]:
#         try:
#             conversation = session.get(Conversation, request.conversation_id)
#         except Exception:
#             conversation = None

#     if not conversation or conversation.user_id != current_user.id:
#         conversation = Conversation(user_id=current_user.id)
#         session.add(conversation)
#         session.commit()
#         session.refresh(conversation)

#     # 2. Save User Message
#     user_msg = Message(
#         role="user",
#         content=request.message,
#         conversation_id=conversation.id,
#         user_id=current_user.id,
#         timestamp=datetime.now(timezone.utc)
#     )
#     session.add(user_msg)
    
#     # 3. Get History
#     statement = select(Message).where(Message.conversation_id == conversation.id).order_by(Message.timestamp.desc()).limit(10)
#     history_objs = session.exec(statement).all()
#     history = [{"role": m.role, "content": m.content} for m in reversed(history_objs)]

#     # 4. Get AI Response
#     try:
#         ai_content = process_chat_request(request.message, history)
#     except Exception as e:
#         print(f"AI ERROR: {e}")
#         ai_content = "I'm having trouble connecting to my AI brain. Please check your OpenAI API key."

#     # 5. Save AI Message
#     ai_msg = Message(
#         role="assistant",
#         content=ai_content,
#         conversation_id=conversation.id,
#         user_id=current_user.id,
#         timestamp=datetime.now(timezone.utc)
#     )
#     session.add(ai_msg)
#     session.commit()

#     return {
#         "success": True,
#         "data": {
#             "conversation_id": str(conversation.id),
#             "response": ai_content,
#             "timestamp": datetime.now(timezone.utc).isoformat()
#         }
#     }



# from fastapi import FastAPI, Depends, HTTPException, Body
# from fastapi.middleware.cors import CORSMiddleware
# from sqlmodel import Session, select, SQLModel
# from typing import Optional, List
# from datetime import datetime, timezone
# from pydantic import BaseModel
# from uuid import UUID

# # Absolute Imports
# from backend.app.database import get_session, engine, create_db_and_tables
# from backend.app.openai_agent import process_chat_request
# from backend.app.models import User, Message, Conversation, Todo 
# from backend.app import auth 

# app = FastAPI()

# # --- DATABASE STARTUP LOGIC ---
# @app.on_event("startup")
# def on_startup():
#     print("Checking and creating database tables...")
#     create_db_and_tables()

# # CORS Setup
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Auth Router
# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])

# # --- TODOS MODELS ---
# class TodoCreate(BaseModel):
#     title: str

# class TodoUpdate(BaseModel):
#     title: Optional[str] = None
#     completed: Optional[bool] = None

# # --- TODOS ROUTES ---

# @app.get("/todos", response_model=List[Todo])
# @app.get("/todos/", response_model=List[Todo])
# async def get_todos(
#     current_user: User = Depends(auth.get_current_user), 
#     session: Session = Depends(get_session)
# ):
#     statement = select(Todo).where(Todo.user_id == current_user.id)
#     return session.exec(statement).all()

# @app.post("/todos", response_model=Todo)
# @app.post("/todos/", response_model=Todo)
# async def create_todo(
#     todo_in: TodoCreate,
#     current_user: User = Depends(auth.get_current_user),
#     session: Session = Depends(get_session)
# ):
#     new_todo = Todo(title=todo_in.title, user_id=current_user.id)
#     session.add(new_todo)
#     session.commit()
#     session.refresh(new_todo)
#     return new_todo

# @app.put("/todos/{todo_id}")
# async def update_todo(
#     todo_id: UUID,
#     todo_in: TodoUpdate,
#     current_user: User = Depends(auth.get_current_user),
#     session: Session = Depends(get_session)
# ):
#     todo = session.get(Todo, todo_id)
#     if not todo or todo.user_id != current_user.id:
#         raise HTTPException(status_code=404, detail="Todo not found")
    
#     todo_data = todo_in.dict(exclude_unset=True)
#     for key, value in todo_data.items():
#         setattr(todo, key, value)
    
#     session.add(todo)
#     session.commit()
#     session.refresh(todo)
#     return todo

# @app.delete("/todos/{todo_id}")
# async def delete_todo(
#     todo_id: UUID,
#     current_user: User = Depends(auth.get_current_user),
#     session: Session = Depends(get_session)
# ):
#     todo = session.get(Todo, todo_id)
#     if not todo or todo.user_id != current_user.id:
#         raise HTTPException(status_code=404, detail="Todo not found")
    
#     session.delete(todo)
#     session.commit()
#     return {"success": True, "message": "Todo deleted"}

# # --- AI CHAT SECTION ---
# class ChatRequest(BaseModel):
#     message: str
#     conversation_id: Optional[str] = None

# @app.get("/")
# def read_root():
#     return {"status": "online", "message": "AI Todo Backend is running"}

# @app.post("/api/chat")
# async def chat_endpoint(
#     request: ChatRequest = Body(...), 
#     current_user: User = Depends(auth.get_current_user), 
#     session: Session = Depends(get_session)
# ):
#     if not request.message.strip():
#         raise HTTPException(status_code=400, detail="Message cannot be empty")

#     # 1. Conversation Handling
#     conversation = None
#     if request.conversation_id and request.conversation_id not in ["null", "undefined", ""]:
#         try:
#             conversation = session.get(Conversation, int(request.conversation_id))
#         except:
#             conversation = None

#     if not conversation or conversation.user_id != current_user.id:
#         conversation = Conversation(user_id=current_user.id)
#         session.add(conversation)
#         session.commit()
#         session.refresh(conversation)

#     # 2. Save User Message
#     user_msg = Message(
#         role="user",
#         content=request.message,
#         conversation_id=conversation.id,
#         user_id=current_user.id,
#         timestamp=datetime.now(timezone.utc)
#     )
#     session.add(user_msg)
#     session.commit() # Commit here so AI sees it in history
    
#     # 3. Get History for AI
#     statement = select(Message).where(Message.conversation_id == conversation.id).order_by(Message.timestamp.desc()).limit(10)
#     history_objs = session.exec(statement).all()
#     history = [{"role": m.role, "content": m.content} for m in reversed(history_objs)]

#     # 4. Get AI Response and Process Action
#     try:
#         raw_ai_response = process_chat_request(request.message, history)
        
#         # AGENT ACTION DETECTION
#         if raw_ai_response.startswith("ACTION_ADD_TASK:"):
#             task_title = raw_ai_response.replace("ACTION_ADD_TASK:", "").strip()
            
#             # Waqai database mein task save karna
#             new_todo = Todo(title=task_title, user_id=current_user.id)
#             session.add(new_todo)
#             session.commit()
            
#             ai_content = f"I have added '{task_title}' to your list. ✅"
#         else:
#             ai_content = raw_ai_response

#     except Exception as e:
#         print(f"AI ERROR: {e}")
#         ai_content = "I'm having trouble updating your tasks right now."

#     # 5. Save AI Message
#     ai_msg = Message(
#         role="assistant",
#         content=ai_content,
#         conversation_id=conversation.id,
#         user_id=current_user.id,
#         timestamp=datetime.now(timezone.utc)
#     )
#     session.add(ai_msg)
#     session.commit()

#     return {
#         "success": True,
#         "data": {
#             "conversation_id": str(conversation.id),
#             "response": ai_content,
#             "timestamp": datetime.now(timezone.utc).isoformat()
#         }
#     }


# from fastapi import FastAPI, Depends, HTTPException, Body
# from fastapi.middleware.cors import CORSMiddleware
# from sqlmodel import Session, select, SQLModel
# from typing import Optional, List
# from datetime import datetime, timezone
# from pydantic import BaseModel
# from uuid import UUID

# # Absolute Imports
# from backend.app.database import get_session, engine, create_db_and_tables
# from backend.app.openai_agent import process_chat_request
# from backend.app.models import User, Message, Conversation, Todo 
# from backend.app import auth 

# app = FastAPI()

# @app.on_event("startup")
# def on_startup():
#     print("Checking and creating database tables...")
#     create_db_and_tables()

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])

# class TodoCreate(BaseModel):
#     title: str

# class TodoUpdate(BaseModel):
#     title: Optional[str] = None
#     completed: Optional[bool] = None

# # --- ROUTES ---

# @app.get("/todos", response_model=List[Todo])
# async def get_todos(current_user: User = Depends(auth.get_current_user), session: Session = Depends(get_session)):
#     return session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()

# @app.post("/api/chat")
# async def chat_endpoint(
#     request: ChatRequest = Body(...), 
#     current_user: User = Depends(auth.get_current_user), 
#     session: Session = Depends(get_session)
# ):
#     if not request.message.strip():
#         raise HTTPException(status_code=400, detail="Message cannot be empty")

#     # 1. Conversation Setup
#     conversation = None
#     if request.conversation_id and request.conversation_id not in ["null", "undefined", ""]:
#         try:
#             conversation = session.get(Conversation, int(request.conversation_id))
#         except:
#             conversation = None

#     if not conversation or conversation.user_id != current_user.id:
#         conversation = Conversation(user_id=current_user.id)
#         session.add(conversation)
#         session.commit()
#         session.refresh(conversation)

#     # 2. Context Building (AI ko batana ke current tasks kya hain)
#     user_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
#     todo_list_str = ", ".join([t.title for t in user_todos]) if user_todos else "No tasks currently."
    
#     enriched_user_message = f"USER_TASKS_CONTEXT: [{todo_list_str}]\n\nUSER_MESSAGE: {request.message}"

#     # 3. Save User Message
#     user_msg = Message(
#         role="user", content=request.message, conversation_id=conversation.id,
#         user_id=current_user.id, timestamp=datetime.now(timezone.utc)
#     )
#     session.add(user_msg)
#     session.commit()
    
#     # 4. Get History
#     statement = select(Message).where(Message.conversation_id == conversation.id).order_by(Message.timestamp.desc()).limit(10)
#     history = [{"role": m.role, "content": m.content} for m in reversed(session.exec(statement).all())]

#     # 5. Process AI Response
#     try:
#         raw_ai_response = process_chat_request(enriched_user_message, history)
        
#         # --- ACTION: ADD ---
#         if raw_ai_response.startswith("ACTION_ADD_TASK:"):
#             task_title = raw_ai_response.replace("ACTION_ADD_TASK:", "").strip()
#             new_todo = Todo(title=task_title, user_id=current_user.id)
#             session.add(new_todo)
#             session.commit()
#             ai_content = f"Added '{task_title}' to your list! ✅"

#         # --- ACTION: DELETE ---
#         elif raw_ai_response.startswith("ACTION_DELETE_TASK:"):
#             task_title = raw_ai_response.replace("ACTION_DELETE_TASK:", "").strip()
#             # Database mein search (Case insensitive)
#             statement = select(Todo).where(Todo.user_id == current_user.id)
#             all_todos = session.exec(statement).all()
            
#             # Find matching task
#             target_todo = next((t for t in all_todos if t.title.lower() == task_title.lower()), None)
            
#             if target_todo:
#                 session.delete(target_todo)
#                 session.commit()
#                 ai_content = f"Deleted '{task_title}' for you. 🗑️"
#             else:
#                 ai_content = f"I couldn't find a task named '{task_title}' in your list."
        
#         else:
#             ai_content = raw_ai_response

#     except Exception as e:
#         print(f"AI ERROR: {e}")
#         ai_content = "I'm having a bit of trouble managing your tasks right now."

#     # 6. Save & Return
#     ai_msg = Message(
#         role="assistant", content=ai_content, conversation_id=conversation.id,
#         user_id=current_user.id, timestamp=datetime.now(timezone.utc)
#     )
#     session.add(ai_msg)
#     session.commit()

#     return {
#         "success": True,
#         "data": {
#             "conversation_id": str(conversation.id),
#             "response": ai_content,
#             "timestamp": datetime.now(timezone.utc).isoformat()
#         }
#     }


# from fastapi import FastAPI, Depends, HTTPException, Body
# from fastapi.middleware.cors import CORSMiddleware
# from sqlmodel import Session, select, SQLModel
# from typing import Optional, List
# from datetime import datetime, timezone
# from pydantic import BaseModel
# from uuid import UUID

# # Absolute Imports
# from backend.app.database import get_session, engine, create_db_and_tables
# from backend.app.openai_agent import process_chat_request
# from backend.app.models import User, Message, Conversation, Todo 
# from backend.app import auth 

# app = FastAPI()

# # --- DATABASE STARTUP ---
# @app.on_event("startup")
# def on_startup():
#     print("Checking and creating database tables...")
#     create_db_and_tables()

# # --- CORS SETUP ---
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])

# # --- SCHEMAS ---
# class TodoCreate(BaseModel):
#     title: str

# class TodoUpdate(BaseModel):
#     title: Optional[str] = None
#     completed: Optional[bool] = None

# class ChatRequest(BaseModel):
#     message: str
#     conversation_id: Optional[str] = None

# # --- TODO ROUTES ---
# @app.get("/todos", response_model=List[Todo])
# @app.get("/todos/", response_model=List[Todo])
# async def get_todos(current_user: User = Depends(auth.get_current_user), session: Session = Depends(get_session)):
#     statement = select(Todo).where(Todo.user_id == current_user.id)
#     return session.exec(statement).all()

# # --- AI CHAT ENDPOINT ---
# @app.post("/api/chat")
# async def chat_endpoint(
#     request: ChatRequest = Body(...), 
#     current_user: User = Depends(auth.get_current_user), 
#     session: Session = Depends(get_session)
# ):
#     if not request.message.strip():
#         raise HTTPException(status_code=400, detail="Message cannot be empty")

#     # 1. Conversation Handling (Improved)
#     conversation = None
#     if request.conversation_id and request.conversation_id not in ["null", "undefined", ""]:
#         try:
#             # Converting to int as per your DB logs
#             conv_id = int(request.conversation_id)
#             conversation = session.get(Conversation, conv_id)
#         except:
#             conversation = None

#     if not conversation or conversation.user_id != current_user.id:
#         conversation = Conversation(user_id=current_user.id)
#         session.add(conversation)
#         session.commit()
#         session.refresh(conversation)

#     # 2. Context Building (AI ko batana ke current tasks kya hain)
#     user_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
#     todo_list_str = ", ".join([t.title for t in user_todos]) if user_todos else "No tasks currently."
    
#     enriched_user_message = f"CURRENT_TASKS: [{todo_list_str}]\n\nUSER_MESSAGE: {request.message}"

#     # 3. Save User Message
#     user_msg = Message(
#         role="user", content=request.message, conversation_id=conversation.id,
#         user_id=current_user.id, timestamp=datetime.now(timezone.utc)
#     )
#     session.add(user_msg)
#     session.commit()
    
#     # 4. Get History
#     statement = select(Message).where(Message.conversation_id == conversation.id).order_by(Message.timestamp.desc()).limit(10)
#     history_objs = session.exec(statement).all()
#     history = [{"role": m.role, "content": m.content} for m in reversed(history_objs)]

#     # 5. Process AI Response
#     ai_content = ""
#     try:
#         raw_ai_response = process_chat_request(enriched_user_message, history)
        
#         # Action Detection logic
#         if "ACTION_ADD_TASK:" in raw_ai_response:
#             task_title = raw_ai_response.split("ACTION_ADD_TASK:")[1].strip()
#             new_todo = Todo(title=task_title, user_id=current_user.id)
#             session.add(new_todo)
#             session.commit()
#             ai_content = f"Added '{task_title}' to your list! ✅"

#         elif "ACTION_DELETE_TASK:" in raw_ai_response:
#             task_title = raw_ai_response.split("ACTION_DELETE_TASK:")[1].strip().lower()
#             # Sab todos mangwao check karne ke liye
#             all_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
#             target_todo = next((t for t in all_todos if t.title.lower() == task_title), None)
            
#             if target_todo:
#                 session.delete(target_todo)
#                 session.commit()
#                 ai_content = f"Deleted '{target_todo.title}' for you. 🗑️"
#             else:
#                 ai_content = f"I couldn't find a task named '{task_title}' to delete."
        
#         else:
#             ai_content = raw_ai_response

#     except Exception as e:
#         print(f"AI ERROR: {e}")
#         ai_content = "I'm having a bit of trouble connecting to my brain. Please try again."

#     # 6. Save AI Response
#     ai_msg = Message(
#         role="assistant", content=ai_content, conversation_id=conversation.id,
#         user_id=current_user.id, timestamp=datetime.now(timezone.utc)
#     )
#     session.add(ai_msg)
#     session.commit()

#     return {
#         "success": True,
#         "data": {
#             "conversation_id": str(conversation.id),
#             "response": ai_content,
#             "timestamp": datetime.now(timezone.utc).isoformat()
#         }
#     }

# @app.get("/")
# def read_root():
#     return {"status": "online", "message": "AI Todo Backend is running"}


# from fastapi import FastAPI, Depends, HTTPException, Body
# from fastapi.middleware.cors import CORSMiddleware
# from sqlmodel import Session, select, SQLModel
# from typing import Optional, List
# from datetime import datetime, timezone
# from pydantic import BaseModel
# from uuid import UUID

# # Absolute Imports
# from backend.app.database import get_session, engine, create_db_and_tables
# from backend.app.openai_agent import process_chat_request
# from backend.app.models import User, Message, Conversation, Todo 
# from backend.app import auth 

# app = FastAPI()

# @app.on_event("startup")
# def on_startup():
#     print("Checking and creating database tables...")
#     create_db_and_tables()

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])

# # --- SCHEMAS ---
# class TodoCreate(BaseModel):
#     title: str

# class TodoUpdate(BaseModel):
#     title: Optional[str] = None
#     completed: Optional[bool] = None

# class ChatRequest(BaseModel):
#     message: str
#     conversation_id: Optional[str] = None

# # --- TODO ROUTES ---

# @app.get("/todos", response_model=List[Todo])
# @app.get("/todos/", response_model=List[Todo])
# async def get_todos(current_user: User = Depends(auth.get_current_user), session: Session = Depends(get_session)):
#     statement = select(Todo).where(Todo.user_id == current_user.id)
#     return session.exec(statement).all()

# @app.post("/todos", response_model=Todo)
# @app.post("/todos/", response_model=Todo)
# async def create_todo(todo_in: TodoCreate, current_user: User = Depends(auth.get_current_user), session: Session = Depends(get_session)):
#     new_todo = Todo(title=todo_in.title, user_id=current_user.id)
#     session.add(new_todo)
#     session.commit()
#     session.refresh(new_todo)
#     return new_todo

# # Delete Route (Improved to stop 404 errors)
# @app.delete("/todos/{todo_id}")
# @app.delete("/todos/{todo_id}/")
# async def delete_todo(
#     todo_id: str, 
#     current_user: User = Depends(auth.get_current_user), 
#     session: Session = Depends(get_session)
# ):
#     try:
#         # Convert string to UUID object
#         uid = UUID(todo_id)
#         todo = session.get(Todo, uid)
        
#         if not todo or todo.user_id != current_user.id:
#             raise HTTPException(status_code=404, detail="Todo not found")
        
#         session.delete(todo)
#         session.commit()
#         return {"success": True, "message": "Todo deleted"}
#     except ValueError:
#         raise HTTPException(status_code=400, detail="Invalid UUID format")

# # Task ko Update ya Complete karne ka route
# @app.put("/todos/{todo_id}")
# @app.put("/todos/{todo_id}/")
# async def update_todo(
#     todo_id: str,
#     todo_update: TodoUpdate,
#     current_user: User = Depends(auth.get_current_user),
#     session: Session = Depends(get_session)
# ):
#     try:
#         # 1. ID ko check karna
#         uid = UUID(todo_id)
#         todo = session.get(Todo, uid)
        
#         # 2. Check karna ke task mojud hai aur isi user ka hai
#         if not todo or todo.user_id != current_user.id:
#             raise HTTPException(status_code=404, detail="Todo not found")
        
#         # 3. Status badalna (Completed true ya false)
#         if todo_update.completed is not None:
#             todo.completed = todo_update.completed
            
#         todo.updated_at = datetime.now(timezone.utc)
        
#         session.add(todo)
#         session.commit()
#         session.refresh(todo)
#         return todo
#     except ValueError:
#         raise HTTPException(status_code=400, detail="Invalid UUID format")
# # --- AI CHAT ENDPOINT ---
# @app.post("/api/chat")
# async def chat_endpoint(
#     request: ChatRequest = Body(...), 
#     current_user: User = Depends(auth.get_current_user), 
#     session: Session = Depends(get_session)
# ):
#     if not request.message.strip():
#         raise HTTPException(status_code=400, detail="Message cannot be empty")

#     # 1. Conversation Handling
#     conversation = None
#     if request.conversation_id and request.conversation_id not in ["null", "undefined", ""]:
#         try:
#             conv_id = int(request.conversation_id)
#             conversation = session.get(Conversation, conv_id)
#         except:
#             conversation = None

#     if not conversation or conversation.user_id != current_user.id:
#         conversation = Conversation(user_id=current_user.id)
#         session.add(conversation)
#         session.commit()
#         session.refresh(conversation)

#     # 2. Context Building
#     user_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
#     todo_list_str = ", ".join([t.title for t in user_todos]) if user_todos else "No tasks currently."
#     enriched_user_message = f"CURRENT_TASKS: [{todo_list_str}]\n\nUSER_MESSAGE: {request.message}"

#     # 3. Save User Message
#     user_msg = Message(
#         role="user", content=request.message, conversation_id=conversation.id,
#         user_id=current_user.id, timestamp=datetime.now(timezone.utc)
#     )
#     session.add(user_msg)
#     session.commit()
    
#     # 4. Get History
#     statement = select(Message).where(Message.conversation_id == conversation.id).order_by(Message.timestamp.desc()).limit(10)
#     history = [{"role": m.role, "content": m.content} for m in reversed(session.exec(statement).all())]

#     # 5. Process AI Response
#     try:
#         raw_ai_response = process_chat_request(enriched_user_message, history)
        
#         if "ACTION_ADD_TASK:" in raw_ai_response:
#             task_title = raw_ai_response.split("ACTION_ADD_TASK:")[1].strip()
#             new_todo = Todo(title=task_title, user_id=current_user.id)
#             session.add(new_todo)
#             session.commit()
#             ai_content = f"Added '{task_title}' to your list! ✅"

#         elif "ACTION_DELETE_TASK:" in raw_ai_response:
#             task_title = raw_ai_response.split("ACTION_DELETE_TASK:")[1].strip().lower()
#             all_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
#             target_todo = next((t for t in all_todos if t.title.lower() == task_title), None)
            
#             if target_todo:
#                 session.delete(target_todo)
#                 session.commit()
#                 ai_content = f"Deleted '{target_todo.title}' for you. 🗑️"
#             else:
#                 ai_content = f"I couldn't find '{task_title}' in your list."
#         else:
#             ai_content = raw_ai_response

#     except Exception as e:
#         ai_content = "I'm having trouble connecting to the AI brain."

#     # 6. Save AI Response
#     ai_msg = Message(
#         role="assistant", content=ai_content, conversation_id=conversation.id,
#         user_id=current_user.id, timestamp=datetime.now(timezone.utc)
#     )
#     session.add(ai_msg)
#     session.commit()

#     return {
#         "success": True,
#         "data": {"conversation_id": str(conversation.id), "response": ai_content}
#     }

# @app.get("/")
# def read_root():
#     return {"status": "online"}


# from fastapi import FastAPI, Depends, HTTPException, Body
# from fastapi.middleware.cors import CORSMiddleware
# from sqlmodel import Session, select, SQLModel
# from typing import Optional, List
# from datetime import datetime, timezone
# from pydantic import BaseModel
# from uuid import UUID

# # Absolute Imports
# from backend.app.database import get_session, engine, create_db_and_tables
# from backend.app.openai_agent import process_chat_request
# from backend.app.models import User, Message, Conversation, Todo 
# from backend.app import auth 

# app = FastAPI()

# @app.on_event("startup")
# def on_startup():
#     print("Checking and creating database tables...")
#     create_db_and_tables()

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])

# # --- SCHEMAS ---
# class TodoCreate(BaseModel):
#     title: str

# class TodoUpdate(BaseModel):
#     title: Optional[str] = None
#     completed: Optional[bool] = None

# class ChatRequest(BaseModel):
#     message: str
#     conversation_id: Optional[str] = None

# # --- TODO ROUTES ---

# @app.get("/todos", response_model=List[Todo])
# @app.get("/todos/", response_model=List[Todo])
# async def get_todos(current_user: User = Depends(auth.get_current_user), session: Session = Depends(get_session)):
#     statement = select(Todo).where(Todo.user_id == current_user.id)
#     return session.exec(statement).all()

# @app.post("/todos", response_model=Todo)
# @app.post("/todos/", response_model=Todo)
# async def create_todo(todo_in: TodoCreate, current_user: User = Depends(auth.get_current_user), session: Session = Depends(get_session)):
#     new_todo = Todo(title=todo_in.title, user_id=current_user.id)
#     session.add(new_todo)
#     session.commit()
#     session.refresh(new_todo)
#     return new_todo

# @app.delete("/todos/{todo_id}")
# @app.delete("/todos/{todo_id}/")
# async def delete_todo(
#     todo_id: str, 
#     current_user: User = Depends(auth.get_current_user), 
#     session: Session = Depends(get_session)
# ):
#     try:
#         uid = UUID(todo_id)
#         todo = session.get(Todo, uid)
#         if not todo or todo.user_id != current_user.id:
#             raise HTTPException(status_code=404, detail="Todo not found")
#         session.delete(todo)
#         session.commit()
#         return {"success": True, "message": "Todo deleted"}
#     except ValueError:
#         raise HTTPException(status_code=400, detail="Invalid UUID format")

# @app.put("/todos/{todo_id}")
# @app.put("/todos/{todo_id}/")
# async def update_todo(
#     todo_id: str,
#     todo_update: TodoUpdate,
#     current_user: User = Depends(auth.get_current_user),
#     session: Session = Depends(get_session)
# ):
#     try:
#         uid = UUID(todo_id)
#         todo = session.get(Todo, uid)
#         if not todo or todo.user_id != current_user.id:
#             raise HTTPException(status_code=404, detail="Todo not found")
        
#         if todo_update.completed is not None:
#             todo.completed = todo_update.completed
#         if todo_update.title is not None:
#             todo.title = todo_update.title
            
#         todo.updated_at = datetime.now(timezone.utc)
#         session.add(todo)
#         session.commit()
#         session.refresh(todo)
#         return todo
#     except ValueError:
#         raise HTTPException(status_code=400, detail="Invalid UUID format")

# # --- AI CHAT ENDPOINT ---
# @app.post("/api/chat")
# async def chat_endpoint(
#     request: ChatRequest = Body(...), 
#     current_user: User = Depends(auth.get_current_user), 
#     session: Session = Depends(get_session)
# ):
#     if not request.message.strip():
#         raise HTTPException(status_code=400, detail="Message cannot be empty")

#     # 1. Conversation Handling
#     conversation = None
#     if request.conversation_id and request.conversation_id not in ["null", "undefined", ""]:
#         try:
#             conv_id = int(request.conversation_id)
#             conversation = session.get(Conversation, conv_id)
#         except:
#             conversation = None

#     if not conversation or conversation.user_id != current_user.id:
#         conversation = Conversation(user_id=current_user.id)
#         session.add(conversation)
#         session.commit()
#         session.refresh(conversation)

#     # 2. Context Building
#     user_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
#     todo_list_str = ", ".join([f"{t.title} ({'Done' if t.completed else 'Pending'})" for t in user_todos]) if user_todos else "No tasks currently."
#     enriched_user_message = f"CURRENT_TASKS: [{todo_list_str}]\n\nUSER_MESSAGE: {request.message}"

#     # 3. Save User Message
#     user_msg = Message(
#         role="user", content=request.message, conversation_id=conversation.id,
#         user_id=current_user.id, timestamp=datetime.now(timezone.utc)
#     )
#     session.add(user_msg)
#     session.commit()
    
#     # 4. Get History
#     statement = select(Message).where(Message.conversation_id == conversation.id).order_by(Message.timestamp.desc()).limit(10)
#     history = [{"role": m.role, "content": m.content} for m in reversed(session.exec(statement).all())]

#     # 5. Process AI Response
#     try:
#         raw_ai_response = process_chat_request(enriched_user_message, history)
        
#         # --- ACTION: ADD ---
#         if "ACTION_ADD_TASK:" in raw_ai_response:
#             task_title = raw_ai_response.split("ACTION_ADD_TASK:")[1].strip()
#             new_todo = Todo(title=task_title, user_id=current_user.id)
#             session.add(new_todo)
#             session.commit()
#             ai_content = f"Added '{task_title}' to your list! ✅"

#         # --- ACTION: DELETE ---
#         elif "ACTION_DELETE_TASK:" in raw_ai_response:
#             task_title = raw_ai_response.split("ACTION_DELETE_TASK:")[1].strip().lower()
#             all_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
#             target_todo = next((t for t in all_todos if t.title.lower() == task_title), None)
#             if target_todo:
#                 session.delete(target_todo)
#                 session.commit()
#                 ai_content = f"Deleted '{target_todo.title}' for you. 🗑️"
#             else:
#                 ai_content = f"I couldn't find '{task_title}' in your list."

#         # --- ACTION: UPDATE (COMPLETE/PENDING) ---
#         elif "ACTION_UPDATE_TASK:" in raw_ai_response:
#             # Expected format: ACTION_UPDATE_TASK: Task Name | completed (OR pending)
#             parts = raw_ai_response.replace("ACTION_UPDATE_TASK:", "").split("|")
#             task_title_ai = parts[0].strip().lower()
#             new_status = parts[1].strip().lower() == "completed"
            
#             all_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
#             target_todo = next((t for t in all_todos if t.title.lower() == task_title_ai), None)
            
#             if target_todo:
#                 target_todo.completed = new_status
#                 session.add(target_todo)
#                 session.commit()
#                 status_text = "done ✅" if new_status else "pending ⏳"
#                 ai_content = f"I've marked '{target_todo.title}' as {status_text}."
#             else:
#                 ai_content = f"I couldn't find '{task_title_ai}' to update."
        
#         else:
#             ai_content = raw_ai_response

#     except Exception as e:
#         print(f"CHAT ERROR: {e}")
#         ai_content = "I'm having trouble connecting to the AI brain."

#     # 6. Save AI Response
#     ai_msg = Message(
#         role="assistant", content=ai_content, conversation_id=conversation.id,
#         user_id=current_user.id, timestamp=datetime.now(timezone.utc)
#     )
#     session.add(ai_msg)
#     session.commit()

#     return {
#         "success": True,
#         "data": {"conversation_id": str(conversation.id), "response": ai_content}
#     }

# @app.get("/")
# def read_root():
#     return {"status": "online"}


from fastapi import FastAPI, Depends, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select, SQLModel
from typing import Optional, List
from datetime import datetime, timezone
from pydantic import BaseModel
from uuid import UUID

# Absolute Imports
from backend.app.database import get_session, engine, create_db_and_tables
from backend.app.openai_agent import process_chat_request
from backend.app.models import User, Message, Conversation, Todo 
from backend.app import auth 

app = FastAPI()

# --- DATABASE STARTUP ---
@app.on_event("startup")
def on_startup():
    print("Checking and creating database tables...")
    create_db_and_tables()

# --- CORS SETUP ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])

# --- SCHEMAS ---
class TodoCreate(BaseModel):
    title: str

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    completed: Optional[bool] = None

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

# --- TODO ROUTES (DASHBOARD) ---

@app.get("/todos", response_model=List[Todo])
@app.get("/todos/", response_model=List[Todo])
async def get_todos(current_user: User = Depends(auth.get_current_user), session: Session = Depends(get_session)):
    statement = select(Todo).where(Todo.user_id == current_user.id)
    return session.exec(statement).all()

@app.post("/todos", response_model=Todo)
@app.post("/todos/", response_model=Todo)
async def create_todo(todo_in: TodoCreate, current_user: User = Depends(auth.get_current_user), session: Session = Depends(get_session)):
    new_todo = Todo(title=todo_in.title, user_id=current_user.id)
    session.add(new_todo)
    session.commit()
    session.refresh(new_todo)
    return new_todo

@app.delete("/todos/{todo_id}")
@app.delete("/todos/{todo_id}/")
async def delete_todo(
    todo_id: str, 
    current_user: User = Depends(auth.get_current_user), 
    session: Session = Depends(get_session)
):
    try:
        uid = UUID(todo_id)
        todo = session.get(Todo, uid)
        if not todo or todo.user_id != current_user.id:
            raise HTTPException(status_code=404, detail="Todo not found")
        session.delete(todo)
        session.commit()
        return {"success": True, "message": "Todo deleted"}
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")

@app.put("/todos/{todo_id}")
@app.put("/todos/{todo_id}/")
async def update_todo(
    todo_id: str,
    todo_update: TodoUpdate,
    current_user: User = Depends(auth.get_current_user),
    session: Session = Depends(get_session)
):
    try:
        uid = UUID(todo_id)
        todo = session.get(Todo, uid)
        if not todo or todo.user_id != current_user.id:
            raise HTTPException(status_code=404, detail="Todo not found")
        
        if todo_update.completed is not None:
            todo.completed = todo_update.completed
        if todo_update.title is not None:
            todo.title = todo_update.title
            
        todo.updated_at = datetime.now(timezone.utc)
        session.add(todo)
        session.commit()
        session.refresh(todo)
        return todo
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")

# --- AI CHAT ENDPOINT ---

@app.post("/api/chat")
async def chat_endpoint(
    request: ChatRequest = Body(...), 
    current_user: User = Depends(auth.get_current_user), 
    session: Session = Depends(get_session)
):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    # 1. Conversation Handling
    conversation = None
    if request.conversation_id and request.conversation_id not in ["null", "undefined", ""]:
        try:
            conv_id = int(request.conversation_id)
            conversation = session.get(Conversation, conv_id)
        except:
            conversation = None

    if not conversation or conversation.user_id != current_user.id:
        conversation = Conversation(user_id=current_user.id)
        session.add(conversation)
        session.commit()
        session.refresh(conversation)

    # 2. Context Building (AI knows what tasks exist)
    user_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
    todo_list_str = ", ".join([f"{t.title} ({'Done' if t.completed else 'Pending'})" for t in user_todos]) if user_todos else "No tasks currently."
    enriched_user_message = f"CURRENT_TASKS: [{todo_list_str}]\n\nUSER_MESSAGE: {request.message}"

    # 3. Save User Message to History
    user_msg = Message(
        role="user", content=request.message, conversation_id=conversation.id,
        user_id=current_user.id, timestamp=datetime.now(timezone.utc)
    )
    session.add(user_msg)
    session.commit()
    
    # 4. Get Chat History (Last 10 messages)
    statement = select(Message).where(Message.conversation_id == conversation.id).order_by(Message.timestamp.desc()).limit(10)
    history = [{"role": m.role, "content": m.content} for m in reversed(session.exec(statement).all())]

    # 5. Process AI Response & Actions
    ai_content = ""
    try:
        raw_ai_response = process_chat_request(enriched_user_message, history)
        
        # --- ACTION: ADD ---
        if "ACTION_ADD_TASK:" in raw_ai_response:
            task_title = raw_ai_response.split("ACTION_ADD_TASK:")[1].strip()
            new_todo = Todo(title=task_title, user_id=current_user.id)
            session.add(new_todo)
            session.commit()
            ai_content = f"Added '{task_title}' to your list! ✅"

        # --- ACTION: DELETE ---
        elif "ACTION_DELETE_TASK:" in raw_ai_response:
            task_title = raw_ai_response.split("ACTION_DELETE_TASK:")[1].strip().lower()
            all_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
            target_todo = next((t for t in all_todos if t.title.lower() == task_title), None)
            if target_todo:
                session.delete(target_todo)
                session.commit()
                ai_content = f"Deleted '{target_todo.title}' for you. 🗑️"
            else:
                ai_content = f"I couldn't find '{task_title}' to delete."

        # --- ACTION: UPDATE STATUS (COMPLETE/PENDING) ---
        elif "ACTION_UPDATE_TASK:" in raw_ai_response:
            parts = raw_ai_response.replace("ACTION_UPDATE_TASK:", "").split("|")
            task_title_ai = parts[0].strip().lower()
            new_status = parts[1].strip().lower() == "completed"
            
            all_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
            target_todo = next((t for t in all_todos if t.title.lower() == task_title_ai), None)
            
            if target_todo:
                target_todo.completed = new_status
                session.add(target_todo)
                session.commit()
                status_text = "done ✅" if new_status else "pending ⏳"
                ai_content = f"I've marked '{target_todo.title}' as {status_text}."
            else:
                ai_content = f"I couldn't find '{task_title_ai}' to update."

        # --- ACTION: RENAME (EDIT TITLE) ---
        elif "ACTION_RENAME_TASK:" in raw_ai_response:
            parts = raw_ai_response.replace("ACTION_RENAME_TASK:", "").split("|")
            old_name = parts[0].strip().lower()
            new_name = parts[1].strip()
            
            all_todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
            target_todo = next((t for t in all_todos if t.title.lower() == old_name), None)
            
            if target_todo:
                old_title_display = target_todo.title
                target_todo.title = new_name
                session.add(target_todo)
                session.commit()
                ai_content = f"Okay, I've renamed '{old_title_display}' to '{new_name}'. 📝"
            else:
                ai_content = f"I couldn't find a task named '{old_name}' to rename."
        
        else:
            ai_content = raw_ai_response

    except Exception as e:
        print(f"CHAT ERROR: {e}")
        ai_content = "I'm having trouble connecting to my AI brain."

    # 6. Save AI Response to Database
    ai_msg = Message(
        role="assistant", content=ai_content, conversation_id=conversation.id,
        user_id=current_user.id, timestamp=datetime.now(timezone.utc)
    )
    session.add(ai_msg)
    session.commit()

    return {
        "success": True,
        "data": {"conversation_id": str(conversation.id), "response": ai_content}
    }

@app.get("/")
def read_root():
    return {"status": "online", "message": "Backend is running"}