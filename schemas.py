
import re
from datetime import date
from decimal import Decimal
from typing import Literal, Optional

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    model_validator,
    field_validator
)


# -----------------------------------------
# EMPLOYEE REGISTRATION
# -----------------------------------------

class UserRegister(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    phone: str = Field(
        pattern=r"^[0-9]{10}$"
    )

    password: str = Field(
        min_length=12,
        max_length=128
    )

    confirm_password: str = Field(
        min_length=1
    )

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value):

        value = value.strip()

        if not 2 <= len(value) <= 100:
            raise ValueError(
                "Full name must contain 2 to 100 characters."
            )

        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):

        if not (
            re.search(r"[A-Z]", value)
            and re.search(r"[a-z]", value)
            and re.search(r"[0-9]", value)
            and re.search(r"[^A-Za-z0-9]", value)
        ):
            raise ValueError(
                "Password must contain uppercase, "
                "lowercase, number and special character."
            )

        return value

    @model_validator(mode="after")
    def validate_registration(self):

        if self.password != self.confirm_password:
            raise ValueError(
                "Password and Confirm Password do not match."
            )

        return self


# -----------------------------------------
# USER RESPONSE
# -----------------------------------------

class UserResponse(BaseModel):

    id: int
    full_name: str
    email: EmailStr
    phone: str

    role: Literal[
        "employee",
        "admin"
    ]

    model_config = {
        "from_attributes": True
    }


# -----------------------------------------
# USER LOGIN
# -----------------------------------------

class UserLogin(BaseModel):

    email: EmailStr
    password: str = Field(min_length=1)


# -----------------------------------------
# EMPLOYEE PROFILE INPUT
# -----------------------------------------

class EmployeeProfileInput(BaseModel):

    department: Literal[
        "Development",
        "AI",
        "HR",
        "Testing",
        "Design",
        "Finance",
        "Operations",
        "Other"
    ]

    designation: str = Field(
        min_length=2,
        max_length=100
    )

    gender: Literal[
        "Male",
        "Female",
        "Other",
        "Prefer not to say"
    ]

    joining_date: date

    location: str = Field(
        min_length=2,
        max_length=150
    )

    @field_validator(
        "designation",
        "location"
    )
    @classmethod
    def validate_text(cls, value):

        value = value.strip()

        if len(value) < 2:
            raise ValueError(
                "This field must contain at least 2 characters."
            )

        return value

    @field_validator("joining_date")
    @classmethod
    def validate_joining_date(cls, value):

        if value.year < 1900:
            raise ValueError(
                "Enter a valid joining date."
            )

        return value


# -----------------------------------------
# EMPLOYEE PROFILE RESPONSE
# -----------------------------------------

class EmployeeProfileResponse(BaseModel):

    employee_id: int

    full_name: str

    email: EmailStr

    phone: str

    role: str

    profile_completed: bool

    department: Optional[str] = None

    designation: Optional[str] = None

    gender: Optional[str] = None

    joining_date: Optional[date] = None

    location: Optional[str] = None

    salary: Optional[Decimal] = None

    employment_status: Optional[str] = None
