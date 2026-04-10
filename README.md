# AcademiQ — AI-Based Student Academic Risk Prediction System

[![FastAPI](https://img.shields.io/badge/FastAPI-0.135-green)](https://fastapi.tiangolo.com)
[![XGBoost](https://img.shields.io/badge/XGBoost-3.2-orange)](https://xgboost.readthedocs.io)
[![React](https://img.shields.io/badge/React-18-blue)](https://reactjs.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> An AI-powered predictive analytics system that identifies academically at-risk students early using XGBoost + Random Forest models with SHAP explainability, role-based dashboards, and a closed-loop intervention workflow.

---

## 🧠 Problem & Solution

**Problem:** Educational institutions fail to identify struggling students early, leading to poor academic outcomes.

**Solution:** A real-time composite risk score (0–100) per student, generated from attendance, internal assessments, and submission trends — with human-readable SHAP explanations that mentors can act on.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🤖 **ML Risk Engine** | XGBoost + Random Forest ensemble, F1 ≥ 0.93 |
| 🔍 **SHAP Explainability** | Human-readable factor explanations per prediction |
| 🛡️ **RBAC (3 Roles)** | Admin · Mentor · Student dashboards |
| 📋 **Intervention Panel** | One-click actions, timestamped history |
| 📈 **Trajectory Timeline** | Risk score trend with intervention markers |
| 🎯 **Student Goal Tracker** | Weekly progress, growth-focused UX |
| 📱 **Alerts** | Simulated Twilio SMS + SendGrid Email |
| 🐳 **Docker Ready** | docker-compose for full stack |

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| ML | Scikit-learn, XGBoost, SHAP |
| Backend | FastAPI, JWT Auth, SQLAlchemy |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Frontend | React (Vite), Tailwind CSS, Recharts |
| Alerts | Twilio (SMS), SendGrid (Email) |
| DevOps | Docker, docker-compose |

---

## 📁 Project Structure

```
academic-risk-predictor/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── models.py            # SQLAlchemy ORM
│   ├── schemas.py           # Pydantic schemas
│   ├── auth.py              # JWT + RBAC
│   ├── seed.py              # 200-student synthetic data
│   ├── database.py          # DB connection
│   ├── ml/
│   │   ├── train.py         # XGBoost + RF training
│   │   └── predict.py       # SHAP inference pipeline
│   └── routers/
│       ├── auth.py          # POST /api/auth/login|register
│       ├── students.py      # GET /api/students
│       ├── risk.py          # POST /api/risk/predict
│       ├── interventions.py # POST/GET /api/interventions
│       ├── goals.py         # CRUD /api/goals
│       ├── alerts.py        # POST /api/alerts/sms|email
│       └── dashboard.py     # GET /api/dashboard/admin|mentor|student
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api/client.js
│   │   ├── context/AuthContext.jsx
│   │   ├── pages/           # Admin / Mentor / Student pages
│   │   └── components/      # RiskGauge, ShapChart, Timeline...
│   └── package.json
├── docker-compose.yml
└── README.md
```

---

## ⚙️ Setup & Run

### 1. Clone & Backend Setup

```bash
git clone https://github.com/YOUR_USERNAME/academic-risk-predictor.git
cd academic-risk-predictor/backend

pip install -r requirements.txt

# Train ML models
python -c "from ml.train import train_models; train_models()"

# Seed 200 synthetic students
python seed.py

# Start API server
uvicorn main:app --reload --port 8000
```

**API Docs:** http://localhost:8000/docs

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
# Runs at http://localhost:5173
```

### 3. Docker (Full Stack)

```bash
docker-compose up --build
# API: http://localhost:8000
# UI:  http://localhost:5173
```

---

## 🔐 Demo Credentials

| Role | Email | Password |
|---|---|---|
| 🛡️ Admin | admin@demo.com | admin123 |
| 👨‍🏫 Mentor | mentor@demo.com | mentor123 |
| 🎒 Student | student@demo.com | student123 |

---

## 📡 API Endpoints

```
POST   /api/auth/login                 → JWT token
POST   /api/auth/register              → Create user
GET    /api/students                   → List students (role-filtered)
GET    /api/students/{id}              → Student detail + history
POST   /api/risk/predict               → Run ML prediction + SHAP
GET    /api/risk/scores/{student_id}   → Risk score history
POST   /api/interventions              → Log intervention
GET    /api/interventions              → List interventions
POST   /api/alerts/sms                 → Send SMS alert (Twilio)
POST   /api/alerts/email               → Send email alert (SendGrid)
GET    /api/dashboard/admin            → Admin overview stats
GET    /api/dashboard/mentor           → Mentor's student list
GET    /api/dashboard/student          → Student personal data
```

---

## 🔧 Environment Variables

```env
SECRET_KEY=your_jwt_secret_key
DATABASE_URL=postgresql://user:pass@host/db
TWILIO_ACCOUNT_SID=ACxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxx
TWILIO_FROM_PHONE=+1xxxxxxxxxx
TWILIO_TO_PHONE=+91xxxxxxxxxx
SENDGRID_API_KEY=SG.xxxxxxxx
SENDGRID_FROM_EMAIL=alerts@yourdomain.com
```

---

## 📊 ML Model Details

- **Features:** `attendance_pct`, `ia1`, `ia2`, `ia3`, `assignment_rate`, `ia_trend`, `att_trend`, `submission_trend`
- **Labels:** `0=Low Risk`, `1=Medium Risk`, `2=High Risk`
- **Ensemble:** XGBoost (weight: 50%) + Random Forest (weight: 50%)
- **Explainability:** SHAP TreeExplainer on XGBoost — top-3 factors per prediction
- **Risk Score Formula:** `score = P(high) × 70 + P(medium) × 35` → clipped to [0, 100]

---

## 📜 License

MIT © 2026 AcademiQ Team
