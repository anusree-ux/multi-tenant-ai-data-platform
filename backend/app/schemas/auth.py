from pydantic import BaseModel


class LoginRequest(BaseModel):
    tenant_slug: str
    email: str
    password: str