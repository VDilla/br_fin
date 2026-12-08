from pydantic import BaseModel, Field

SETTING_KEYS = {"lock", "remind", "plan", "review", "ask_pw"}

class RegisterRequest(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=128)
    name: str = Field(default="", max_length=120)
    course: str = Field(default="", max_length=160)

class LoginRequest(BaseModel):
    email: str
    password: str = Field(min_length=1, max_length=128)
