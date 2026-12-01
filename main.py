from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from routes import auth, attendance, admin, employee_profile, leave, payroll, employee_self_service

# Import all ORM models before creating tables, including payroll_records.
import models  # noqa: F401

app = FastAPI(title="Employee Management System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(attendance.router)
app.include_router(admin.router)
app.include_router(employee_profile.router)
app.include_router(leave.router)
app.include_router(payroll.router)
app.include_router(employee_self_service.router)


@app.get("/")
def home():
    return {"message": "Employee Management System API is running."}
