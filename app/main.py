from fastapi import FastAPI

from app.api.routes import router


app = FastAPI(
    title="JD-Aware Agentic Resume Builder",
    version="0.1.0",
    description="Starter implementation for a LangGraph-based resume tailoring workflow.",
)
app.include_router(router)
