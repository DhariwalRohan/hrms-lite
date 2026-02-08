from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import List
from datetime import date
import uuid

from sqlalchemy import create_engine, Column, String, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# ================= DATABASE =================
DATABASE_URL = "sqlite:///./hrms.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# ================= MODELS =================
class EmployeeDB(Base):
    __tablename__ = "employees"
    id = Column(String, primary_key=True, index=True)
    full_name = Column(String)
    email = Column(String, unique=True, index=True)
    department = Column(String)

class AttendanceDB(Base):
    __tablename__ = "attendance"
    id = Column(String, primary_key=True, index=True)
    employee_id = Column(String)
    date = Column(Date)
    status = Column(String)

Base.metadata.create_all(bind=engine)

# ================= APP =================
app = FastAPI(title="HRMS Lite API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= SCHEMAS =================
class EmployeeCreate(BaseModel):
    full_name: str
    email: EmailStr
    department: str

class Employee(EmployeeCreate):
    id: str
    class Config:
        orm_mode = True

class AttendanceCreate(BaseModel):
    employee_id: str
    date: date
    status: str

class Attendance(AttendanceCreate):
    id: str
    class Config:
        orm_mode = True

# ================= ROUTES =================
@app.get("/")
def root():
    return {"message": "HRMS Backend Running"}

@app.post("/employees", response_model=Employee)
def add_employee(emp: EmployeeCreate):
    db = SessionLocal()
    if db.query(EmployeeDB).filter(EmployeeDB.email == emp.email).first():
        db.close()
        raise HTTPException(status_code=400, detail="Employee exists")
    new_emp = EmployeeDB(id=str(uuid.uuid4()), **emp.dict())
    db.add(new_emp)
    db.commit()
    db.refresh(new_emp)
    db.close()
    return new_emp

@app.get("/employees", response_model=List[Employee])
def get_employees():
    db = SessionLocal()
    data = db.query(EmployeeDB).all()
    db.close()
    return data

@app.delete("/employees/{emp_id}")
def delete_employee(emp_id: str):
    db = SessionLocal()
    emp = db.query(EmployeeDB).filter(EmployeeDB.id == emp_id).first()
    if not emp:
        db.close()
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(emp)
    db.commit()
    db.close()
    return {"message": "Employee deleted"}

@app.post("/attendance", response_model=Attendance)
def mark_attendance(att: AttendanceCreate):
    db = SessionLocal()
    if not db.query(EmployeeDB).filter(EmployeeDB.id == att.employee_id).first():
        db.close()
        raise HTTPException(status_code=404, detail="Employee not found")
    record = AttendanceDB(id=str(uuid.uuid4()), **att.dict())
    db.add(record)
    db.commit()
    db.refresh(record)
    db.close()
    return record

@app.get("/attendance", response_model=List[Attendance])
def get_attendance():
    db = SessionLocal()
    data = db.query(AttendanceDB).all()
    db.close()
    return data

@app.delete("/attendance/{att_id}")
def delete_attendance(att_id: str):
    db = SessionLocal()
    record = db.query(AttendanceDB).filter(AttendanceDB.id == att_id).first()
    if not record:
        db.close()
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(record)
    db.commit()
    db.close()
    return {"message": "Attendance deleted"}
