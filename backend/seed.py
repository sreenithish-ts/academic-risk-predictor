"""Seed the database with synthetic data for 200 students"""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal, engine
import models
from auth import hash_password
from datetime import datetime, timedelta
import numpy as np

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

np.random.seed(42)
random.seed(42)

DEPTS = ["Computer Science", "Electronics", "Mechanical", "Civil"]
SUBJECTS = ["Mathematics", "Physics", "Data Structures", "Operating Systems", "DBMS", "Networks"]
ACTIONS = ["📅 Schedule Check-in", "📚 Send Study Resources", "🚨 Flag for Counseling", "✅ Mark as Resolved"]

def risk_label(score):
    return "high" if score >= 70 else ("medium" if score >= 40 else "low")

print("Seeding users...")

# ── Admin ──
admin = db.query(models.User).filter_by(email="admin@demo.com").first()
if not admin:
    admin = models.User(name="Dr. Arjun Kapoor", email="admin@demo.com",
                        password=hash_password("admin123"), role="admin",
                        department="Institution")
    db.add(admin); db.commit(); db.refresh(admin)

# ── Mentors ──
mentor_data = [
    ("Prof. Meena Rajan",  "mentor@demo.com",  "mentor123", "Computer Science"),
    ("Prof. Rajesh Kumar", "mentor2@demo.com", "mentor123", "Mechanical"),
]
mentors = []
for name, email, pw, dept in mentor_data:
    m = db.query(models.User).filter_by(email=email).first()
    if not m:
        m = models.User(name=name, email=email, password=hash_password(pw), role="mentor", department=dept)
        db.add(m); db.commit(); db.refresh(m)
    mentors.append(m)

# ── Students ──
student_rows = [
    ("Priya Sharma",   "student@demo.com",  "student123", "Computer Science",   5, "B", "CS21B001", 61, 38, 35, 40, 55),
    ("Rohan Mehta",    "rohan@demo.com",    "student123", "Computer Science",   5, "A", "CS21A002", 75, 52, 48, 55, 60),
    ("Ananya Singh",   "ananya@demo.com",   "student123", "Electronics",        3, "A", "EC23A003", 87, 72, 78, 74, 82),
    ("Kiran Patel",    "kiran@demo.com",    "student123", "Mechanical",         5, "B", "ME21B004", 55, 30, 28, 32, 40),
    ("Sneha Iyer",     "sneha@demo.com",    "student123", "Civil",              3, "A", "CE23A005", 92, 85, 88, 90, 95),
    ("Vikram Nair",    "vikram@demo.com",   "student123", "Computer Science",   5, "A", "CS21A006", 69, 45, 50, 48, 58),
    ("Divya Thomas",   "divya@demo.com",    "student123", "Electronics",        3, "B", "EC23B007", 80, 65, 68, 70, 75),
    ("Arun Kumar",     "arun@demo.com",     "student123", "Mechanical",         5, "A", "ME21A008", 48, 22, 25, 20, 30),
    ("Lakshmi Priya",  "lakshmi@demo.com",  "student123", "Computer Science",   3, "B", "CS23B009", 83, 74, 76, 78, 80),
    ("Suresh Babu",    "suresh@demo.com",   "student123", "Civil",              5, "B", "CE21B010", 70, 55, 52, 58, 65),
]

# Add 190 more synthetic students
for i in range(11, 201):
    dept = random.choice(DEPTS)
    att  = float(np.random.uniform(45, 98))
    ia1  = float(np.random.uniform(20, 95))
    ia2  = float(np.random.uniform(20, 95))
    ia3  = float(np.random.uniform(20, 95))
    asgn = float(np.random.uniform(30, 100))
    sem  = random.choice([3, 5])
    sec  = random.choice(["A","B"])
    short = dept[:2].upper()
    yr = "23" if sem == 3 else "21"
    student_rows.append((
        f"Student_{i:03d}", f"stu{i:03d}@demo.com", "student123",
        dept, sem, sec, f"{short}{yr}{sec}{i:03d}",
        att, ia1, ia2, ia3, asgn
    ))

created_students = []
for i, row in enumerate(student_rows):
    name, email, pw, dept, sem, sec, roll, att, ia1, ia2, ia3, asgn = row
    u = db.query(models.User).filter_by(email=email).first()
    if not u:
        u = models.User(name=name, email=email, password=hash_password(pw),
                        role="student", department=dept)
        db.add(u); db.commit(); db.refresh(u)

    s = db.query(models.Student).filter_by(user_id=u.id).first()
    if not s:
        mentor = mentors[0] if dept in ("Computer Science","Electronics") else mentors[1]
        s = models.Student(user_id=u.id, semester=sem, section=sec, roll_no=roll, mentor_id=mentor.id)
        db.add(s); db.commit(); db.refresh(s)

        # Attendance records (6 weeks)
        for wk in range(1, 7):
            noise = np.random.normal(0, 5)
            week_att = max(0, min(100, att + noise))
            for subj in SUBJECTS:
                total = 8; attended = round(total * week_att / 100)
                db.add(models.AttendanceRecord(student_id=s.id, subject=subj, week=wk, attended=attended, total=total))

        # Assessment records
        for subj in SUBJECTS:
            db.add(models.AssessmentRecord(
                student_id=s.id, subject=subj,
                ia1=ia1+np.random.normal(0,4), ia2=ia2+np.random.normal(0,4),
                ia3=ia3+np.random.normal(0,4), assignment=asgn+np.random.normal(0,3)
            ))

        # Risk scores (1 per week for 6 weeks)
        from ml.train import load_models
        bundle = load_models()
        scaler = bundle["scaler"]; xgb_m = bundle["xgb"]; rf_m = bundle["rf"]

        import numpy as np2
        scores = []
        for wk in range(1, 7):
            drift = (wk - 1) * np.random.uniform(-2, 2)
            w_att = max(40, att + drift)
            w_ia1 = max(10, ia1 + drift * 0.5)
            w_ia2 = max(10, ia2 + drift * 0.5)
            w_ia3 = max(10, ia3 + drift * 0.3)
            w_asgn = max(20, asgn + drift * 0.4)

            X = np.array([[w_att, w_ia1, w_ia2, w_ia3, w_asgn, drift * 0.5, drift * 0.3, drift * 0.2]])
            Xs = scaler.transform(X)
            p_xgb = xgb_m.predict_proba(Xs)[0]
            p_rf  = rf_m.predict_proba(Xs)[0]
            p_avg = (p_xgb + p_rf) / 2
            score = float(p_avg[2] * 100 * 0.7 + p_avg[1] * 100 * 0.35)
            score = max(0, min(100, score))
            scores.append(score)

            import json as js
            shap_j = js.dumps([{"factor":"Attendance","value": max(0, 65-w_att)*0.4, "direction":"positive"},
                                {"factor":"IA-II Score","value": max(0, 50-w_ia2)*0.3, "direction":"positive"}])
            rl = risk_label(score)
            sent = f"⚠️ Risk score {score:.0f}/100 — check attendance and IA performance." if score >= 40 else "✅ On track."
            db.add(models.RiskScore(student_id=s.id, score=round(score,1), risk_level=rl,
                                     shap_json=shap_j, shap_sentence=sent, week=wk,
                                     generated_at=datetime.utcnow() - timedelta(weeks=6-wk)))

        # Goals for first 10 students
        if i < 10:
            for gt in [f"Raise attendance to 75%", f"Score above 60 in next IA", f"Submit all assignments"]:
                p = random.randint(20, 90)
                db.add(models.Goal(student_id=s.id, title=gt,
                                    due_date=datetime.utcnow() + timedelta(days=random.randint(7, 45)),
                                    progress=p, completed=(p == 100)))

    created_students.append(s)
    if i % 20 == 0:
        db.commit()
        print(f"  Seeded {i+1}/{len(student_rows)} students...")

db.commit()

# ── Interventions ──
print("Seeding interventions...")
if db.query(models.Intervention).count() == 0:
    for i in range(min(20, len(created_students))):
        s = created_students[i]
        iv = models.Intervention(
            mentor_id=mentors[0].id, student_id=s.id,
            action_type=random.choice(ACTIONS),
            notes=f"Follow-up with {s.user.name if hasattr(s,'user') else 'student'} regarding academic performance.",
            created_at=datetime.utcnow() - timedelta(days=random.randint(1, 30)),
            status="open"
        )
        db.add(iv)
    db.commit()

print("✅ Database seeding complete!")
db.close()
