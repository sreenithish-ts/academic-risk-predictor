from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from database import engine
import models

# Create all tables
models.Base.metadata.create_all(bind=engine)

from routers import auth, students, risk, interventions, goals, alerts, dashboard

app = FastAPI(
    title="AcademiQ — Academic Risk Predictor API",
    description="AI-powered student academic risk prediction with SHAP explainability",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(students.router)
app.include_router(risk.router)
app.include_router(interventions.router)
app.include_router(goals.router)
app.include_router(alerts.router)
app.include_router(dashboard.router)

# Serve React frontend (CDN based)
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_dir):
    app.mount("/assets", StaticFiles(directory=frontend_dir), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        # Prevent API routes from being caught by SPA serving
        if full_path.startswith("api/"):
            return {"error": "Not Found"}
            
        file_path = os.path.join(frontend_dir, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dir, "index.html"))

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AcademiQ API"}
