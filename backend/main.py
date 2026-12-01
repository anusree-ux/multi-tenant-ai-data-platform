
from fastapi import FastAPI

app = FastAPI(
    title="Multi-Tenant AI Data Processing Platform",
    description="A platform for secure and reliable AI data processing.",
    version="0.1.0"
)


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
