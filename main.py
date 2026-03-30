from fastapi import FastAPI, Depends, Request, Form
from fastapi.responses import HTMLResponse
from jinja2 import Environment, FileSystemLoader
from sqlalchemy.orm import Session
from db import SessionLocal, engine, Base
from model import Todo
from pydantic import BaseModel

import model
Base.metadata.create_all(bind=engine)

app = FastAPI()

env = Environment(loader=FileSystemLoader("templates"), autoescape=True)

class TodoCreate(BaseModel):
    title: str
    description: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def render(template_name: str, context: dict) -> HTMLResponse:
    template = env.get_template(template_name)
    return HTMLResponse(template.render(context))

@app.get("/todos", response_class=HTMLResponse)
def get_todos(request: Request, db: Session = Depends(get_db)):
    todos = db.query(Todo).all()
    return render("index.html", {"request": request, "todos": todos})

@app.post("/todos", response_class=HTMLResponse)
def create_todo(
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    db: Session = Depends(get_db)
):
    
    existing = db.query(Todo).filter(Todo.title == title).first()
    if existing:
        return render("index.html", {"request": request, "todos": db.query(Todo).all(), "error": "Todo with this title already exists."})

    todo = Todo(title=title, description=description)

    db.add(todo)
    db.commit()
    db.refresh(todo)
    all_todos = db.query(Todo).all()  # to brakowało
    return render("index.html", {"request": request, "todos": all_todos})

@app.post("/todos/{todo_id}/delete", response_class=HTMLResponse)
def delete_todo(request: Request, todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if todo:
        db.delete(todo)
        db.commit()
    return render("index.html", {"request": request, "todos": db.query(Todo).all()})
