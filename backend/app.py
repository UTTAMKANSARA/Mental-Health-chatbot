from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="MindHealth Chatbot Backend")

class HealthCheck(BaseModel):
    status: str = "ok"

@app.get("/", response_model=HealthCheck)
def root():
    """Health check endpoint."""
    return HealthCheck()

@app.get("/health", response_model=HealthCheck)
def health():
    """Explicit health check endpoint."""
    return HealthCheck()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
