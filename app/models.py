from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class OrgCreateModel(BaseModel):
    organization_name: str = Field(..., min_length=1)
    email: EmailStr
    password: str = Field(..., min_length=6)

class AdminLoginModel(BaseModel):
    email: EmailStr
    password: str
