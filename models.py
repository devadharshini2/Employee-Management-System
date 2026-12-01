from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    Numeric,
    Text,
    Index,
)
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    phone = Column(String(15), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="employee")

    attendance_records = relationship("Attendance", back_populates="employee")
    profile_details = relationship(
        "EmployeeProfile", back_populates="employee", uselist=False
    )
    leave_requests = relationship("LeaveRequest", back_populates="employee")
    login_sessions = relationship("EmployeeLoginSession", back_populates="employee")
    payroll_records = relationship("PayrollRecord", back_populates="employee")


class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (
        UniqueConstraint("employee_id", "attendance_date", name="unique_employee_date"),
    )

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    attendance_date = Column(Date, nullable=False)
    check_in = Column(DateTime, nullable=False)
    check_out = Column(DateTime, nullable=True)
    status = Column(String(20), nullable=False, default="Present")

    employee = relationship("User", back_populates="attendance_records")


class EmployeeProfile(Base):
    __tablename__ = "employee_profile_details"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(
        Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True
    )
    department = Column(String(100), nullable=False)
    designation = Column(String(100), nullable=False)
    gender = Column(String(30), nullable=False)
    joining_date = Column(Date, nullable=False)
    location = Column(String(150), nullable=False)
    salary = Column(Numeric(12, 2), nullable=True)
    employment_status = Column(String(20), nullable=False, default="Active")

    employee = relationship("User", back_populates="profile_details")


class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    leave_type = Column(String(20), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="Pending", index=True)
    admin_remarks = Column(Text, nullable=True)
    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )
    reviewed_at = Column(DateTime, nullable=True)

    employee = relationship("User", back_populates="leave_requests")


class EmployeeLoginSession(Base):
    """One row per successful employee login, independent of daily attendance.

    Times are stored as UTC-naive values. Existing Attendance times remain
    IST-naive for compatibility with the current attendance API.
    """

    __tablename__ = "employee_login_sessions"
    __table_args__ = (
        Index("ix_employee_sessions_employee_login", "employee_id", "login_at"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    token_id = Column(String(64), unique=True, nullable=False, index=True)
    login_at = Column(DateTime, nullable=False)
    logout_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=False)
    last_seen_at = Column(DateTime, nullable=True)
    status = Column(String(20), nullable=False, default="Active", index=True)

    employee = relationship("User", back_populates="login_sessions")


class PayrollRecord(Base):
    """Monthly payroll snapshot. Paid records cannot be edited through the API."""
    __tablename__ = "payroll_records"
    __table_args__ = (UniqueConstraint("employee_id", "year", "month", name="uq_payroll_employee_period"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    method = Column(String(20), nullable=False, default="Fixed")
    basic_salary = Column(Numeric(12, 2), nullable=False)
    allowances = Column(Numeric(12, 2), nullable=False, default=0)
    bonus = Column(Numeric(12, 2), nullable=False, default=0)
    deductions = Column(Numeric(12, 2), nullable=False, default=0)
    gross_salary = Column(Numeric(12, 2), nullable=False)
    net_salary = Column(Numeric(12, 2), nullable=False)
    eligible_days = Column(Integer, nullable=False, default=0)
    payable_days = Column(Integer, nullable=False, default=0)
    status = Column(String(20), nullable=False, default="Pending")
    paid_at = Column(DateTime, nullable=True)
    payment_reference = Column(String(120), nullable=True)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    updated_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    employee = relationship("User", back_populates="payroll_records")
