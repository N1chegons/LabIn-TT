import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator
from pydantic_extra_types.phone_numbers import PhoneNumber

class ReadContact(BaseModel):
    id: int
    name: str
    phone: PhoneNumber
    email: EmailStr
    comment: str
    priority: int
    summary: str
    topic: str
    created_at: datetime.datetime

    @field_validator('created_at')
    @classmethod
    def custom(cls, v):
        return datetime.datetime.strftime(v, "%m.%d.%Y %H:%M")

class CreateContact(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: PhoneNumber
    email: EmailStr
    comment: str = Field(max_length=300)