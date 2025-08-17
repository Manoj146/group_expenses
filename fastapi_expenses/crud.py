from sqlalchemy.orm import Session
from . import models, schemas

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(name=user.name)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_users(db: Session):
    return db.query(models.User).all()

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_group(db: Session, group: schemas.GroupCreate):
    db_group = models.Group(name=group.name)
    db.add(db_group)
    db.commit()
    db.refresh(db_group)
    return db_group

def add_member(db: Session, group_id: int, user_id: int):
    db_member = models.Member(group_id=group_id, user_id=user_id)
    db.add(db_member)
    db.commit()
    db.refresh(db_member)
    return db_member

def remove_member(db: Session, group_id: int, user_id: int):
    member = db.query(models.Member).filter(
        models.Member.group_id == group_id,
        models.Member.user_id == user_id
    ).first()
    if member:
        db.delete(member)
        db.commit()
    return member

def add_bill(db: Session, group_id: int, bill: schemas.BillCreate):
    db_bill = models.Bill(group_id=group_id, paid_by=bill.paid_by, amount=bill.amount)
    db.add(db_bill)
    db.commit()
    db.refresh(db_bill)
    return db_bill

def calculate_balances(db: Session, group_id: int):
    bills = db.query(models.Bill).filter(models.Bill.group_id == group_id).all()
    members = db.query(models.Member).filter(models.Member.group_id == group_id).all()
    balances = {m.user_id: 0 for m in members}
    if members:
        share = sum(b.amount for b in bills) / len(members)
        for b in bills:
            balances[b.paid_by] += b.amount
        for m in balances:
            balances[m] -= share
    return balances

def settle_debts(db: Session, group_id: int):
    balances = calculate_balances(db, group_id)
    settlements = []
    debtors = [u for u, bal in balances.items() if bal < 0]
    creditors = [u for u, bal in balances.items() if bal > 0]
    i, j = 0, 0
    while i < len(debtors) and j < len(creditors):
        debtor, creditor = debtors[i], creditors[j]
        amount = min(-balances[debtor], balances[creditor])
        balances[debtor] += amount
        balances[creditor] -= amount
        s = models.Settlement(group_id=group_id, from_user=debtor, to_user=creditor, amount=amount)
        db.add(s)
        db.commit()
        settlements.append(s)
        if balances[debtor] == 0: i += 1
        if balances[creditor] == 0: j += 1
    return settlements
