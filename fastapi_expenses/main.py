from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from . import schemas, crud
from .database import engine, Base, SessionLocal

Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Users
@app.post("/users", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    return crud.create_user(db, user)

@app.get("/users", response_model=list[schemas.UserResponse])
def list_users(db: Session = Depends(get_db)):
    return crud.get_users(db)

@app.get("/users/{id}", response_model=schemas.UserResponse)
def get_user(id: int, db: Session = Depends(get_db)):
    return crud.get_user(db, id)

# Groups
@app.post("/groups", response_model=schemas.GroupResponse)
def create_group(group: schemas.GroupCreate, db: Session = Depends(get_db)):
    return crud.create_group(db, group)

@app.post("/groups/{id}/members/add")
def add_member(id: int, user_id: int, db: Session = Depends(get_db)):
    return crud.add_member(db, id, user_id)

@app.post("/groups/{id}/members/remove")
def remove_member(id: int, user_id: int, db: Session = Depends(get_db)):
    return crud.remove_member(db, id, user_id)

# Bills & Settlements
@app.post("/groups/{id}/bills")
def add_bill(id: int, bill: schemas.BillCreate, db: Session = Depends(get_db)):
    return crud.add_bill(db, id, bill)

@app.get("/groups/{id}/balances")
def balances(id: int, db: Session = Depends(get_db)):
    return crud.calculate_balances(db, id)

@app.get("/groups/{id}/settle")
def settle(id: int, db: Session = Depends(get_db)):
    return crud.settle_debts(db, id)
