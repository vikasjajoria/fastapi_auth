from pydantic import BaseModel

class RegisterSchema(BaseModel):
    username: str
    email: str
    phone_number: str
    password: str
    

class LoginSchema(BaseModel):
    username: str
    password: str
