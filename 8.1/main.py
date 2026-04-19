from fastapi import FastAPI, HTTPException
from database import get_db_connection, init_db
from models import UserRegister, TodoCreate, TodoUpdate, TodoResponse

app = FastAPI()

init_db()

@app.post("/register")
def register(user: UserRegister):
    with get_db_connection() as conn:
        existing = conn.execute("SELECT id FROM users WHERE username = ?", (user.username,)).fetchone()
        if existing:
            raise HTTPException(status_code=400, detail="User already exists")
        
        conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (user.username, user.password))
        conn.commit()
        return {"message": "User registered successfully!"}

@app.post("/todos", status_code=201)
def create_todo(todo: TodoCreate):
    with get_db_connection() as conn:
        cursor = conn.execute("INSERT INTO todos (title, description) VALUES (?, ?)", (todo.title, todo.description))
        conn.commit()
        row = conn.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return TodoResponse(id=row["id"], title=row["title"], description=row["description"], completed=bool(row["completed"]))

@app.get("/todos/{todo_id}")
def get_todo(todo_id: int):
    with get_db_connection() as conn:
        row = conn.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Todo not found")
        return TodoResponse(id=row["id"], title=row["title"], description=row["description"], completed=bool(row["completed"]))

@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, todo: TodoUpdate):
    with get_db_connection() as conn:
        existing = conn.execute("SELECT id FROM todos WHERE id = ?", (todo_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Todo not found")
        
        conn.execute("UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?", 
                     (todo.title, todo.description, int(todo.completed), todo_id))
        conn.commit()
        
        row = conn.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,)).fetchone()
        return TodoResponse(id=row["id"], title=row["title"], description=row["description"], completed=bool(row["completed"]))

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    with get_db_connection() as conn:
        existing = conn.execute("SELECT id FROM todos WHERE id = ?", (todo_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Todo not found")
        
        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        conn.commit()
        return {"message": "Todo deleted successfully"}