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

# Serve React frontend (after build)
frontend_dist = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.exists(frontend_dist):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        index = os.path.join(frontend_dist, "index.html")
        return FileResponse(index)

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AcademiQ API"}
