from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models.tenant import Tenant
from app.api.routes.auth import router as auth_router
from app.api.dependencies import get_current_user
from app.db.models import User
from app.api.routes.uploads import router as uploads_router


app = FastAPI(
    title="Multi-Tenant AI Data Processing Platform",
    description="A platform for secure and reliable AI data processing.",
    version="0.1.0"
)

# Register authentication router
app.include_router(auth_router)

# Register uploads router
app.include_router(uploads_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to the Multi-Tenant AI Data Processing Platform"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/tenants")
def get_tenants(
    current_user: User = Depends(get_current_user)
):
    return [
        {
            "id": current_user.tenant.id,
            "name": current_user.tenant.name,
            "slug": current_user.tenant.slug
        }
    ]