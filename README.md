# CitizenFix – Civic Issue Intelligence Platform 🏙️🤖

**CitizenFix** is an AI-powered municipal complaint management and civic issue intelligence system. It empowers citizens to report urban infrastructure problems (such as potholes, uncollected garbage, water leaks, broken streetlights, and stray animals) by uploading photos and tagging GPS coordinates on an interactive map.

The platform utilizes AI to auto-classify issue categories from photos, detect duplicate reports within proximity radii (~50m), predict resolution priority (High/Medium/Low) via Scikit-Learn models, and route tickets to a municipal officer command center equipped with GIS mapping and Chart.js analytics.

---

## 🚀 Quick Demo Setup Instructions

### 1. Prerequisites
- **Python 3.11+**
- Git & Virtual Environment support

### 2. Create Virtual Environment & Install Dependencies

```bash
# Clone or navigate to project workspace
cd citizenfix

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

### 3. Environment Variables Setup
Copy the example environment file:
```bash
cp .env.example .env
```
Ensure your `.env` contains:
```env
SECRET_KEY=citizenfix-secret-key-change-in-production-2026
DATABASE_URL=sqlite:///instance/citizenfix.db
GOOGLE_MAPS_API_KEY=YOUR_GOOGLE_MAPS_API_KEY
FLASK_ENV=development
```
> **Note on Maps**: If `GOOGLE_MAPS_API_KEY` is left as default placeholder, CitizenFix automatically degrades to an interactive **OpenStreetMap / Leaflet.js** map picker and GIS view with zero configuration needed!

### 4. Train AI Model & Seed Default Database
Run the priority model trainer and database seed script to populate default accounts and 5 sample complaints:

```bash
# Train Scikit-Learn Priority Prediction Model
python scripts/train_priority_model.py

# Seed default officer, citizen, and sample complaints
python scripts/seed_officer.py
```

### 5. Run the Application
```bash
flask run
# OR
python run.py
```
Open your browser and navigate to: **`http://127.0.0.1:5000`**

---



## 🔑 Demo Account Credentials

| User Role | Email | Password | Role Description |
|---|---|---|---|
| **Municipal Officer** | `officer@city.gov` | `Officer@123` | Accesses GIS Command Center, filters complaints, updates status & resolution photos, views Chart.js analytics |
| **Citizen** | `citizen@example.com` | `Citizen@123` | Submits new complaints with photo/GPS, views personal timeline, submits 5-star resolution ratings |

---

## 🧪 Running Unit Tests

Run the Pytest test suite covering Auth, Complaint CRUD, and AI modules:
```bash
pytest
```
To view verbose test output:
```bash
pytest -v
```

---

## 🧠 AI/ML Module Specifications (`app/ai/`)

1. **Image Classification (`classify.py`)**:
   - Analyzes uploaded photo features using visual color histograms, texture signatures, and brightness contrast heuristics with MobileNetV2 interface fallback.
2. **Duplicate Complaint Detection (`duplicate_detect.py`)**:
   - Calculates **Haversine geo-distance** between GPS coordinates.
   - Computes perceptual image hashes (**ImageHash dhash/phash**) to compare photo similarity.
   - Flags reports as duplicates if submitted within 50m of an open active issue in the same category.
3. **Priority Prediction (`priority_predict.py`)**:
   - **Scikit-Learn Random Forest Classifier** trained on synthetic civic data using category weight, description NLP keyword severity signals (*danger, flooding, accident, urgent*), and duplicate cluster counts.

---

## 📐 Software Development Life Cycle (SDLC) Mapping

| SDLC Phase | Application Implementation Mapping |
|---|---|
| **1. Planning** | Identified municipal complaint bottlenecks, manual ticket routing delays, and duplicate ticket spam. Designed AI-assisted auto-routing architecture. |
| **2. Requirements** | Defined functional requirements for Citizen role (photo/GPS submission, tracking, rating) and Officer role (GIS dashboard, priority queue, status updates, analytics). |
| **3. Design** | Created modular Flask Blueprint structure, SQLAlchemy ORM data models (`User`, `Complaint`, `StatusHistory`, `Feedback`), clean REST/JSON APIs, and Bootstrap 5 responsive UI. |
| **4. Development** | Developed backend in Python 3.11, built AI modules (`classify`, `duplicate_detect`, `priority_predict`), integrated Leaflet/Google Maps API, and implemented Chart.js velocity graphs. |
| **5. Testing** | Implemented automated Pytest suite (`test_auth`, `test_complaints`, `test_ai_modules`) ensuring code coverage across authentication, duplicate geo-fencing, and priority scoring. |
| **6. Deployment** | Configured environment variable isolation via `python-dotenv`, Flask app factory pattern, and SQLite/SQLAlchemy connection string abstraction for effortless MySQL/PostgreSQL migration. |
| **7. Maintenance** | Modularized AI interfaces and seed scripts allowing straightforward model fine-tuning with real municipal complaint data in future iterations. |

---

## 📁 Project Directory Structure

```
citizenfix/
├── app/
│   ├── __init__.py          # Flask application factory
│   ├── models.py            # SQLAlchemy database models
│   ├── ai/
│   │   ├── classify.py      # Image classification engine
│   │   ├── duplicate_detect.py # Perceptual hash + Haversine geo check
│   │   └── priority_predict.py # Scikit-Learn priority model
│   ├── routes/
│   │   ├── auth.py          # Auth routes (Login, Register, Logout)
│   │   ├── citizen.py       # Citizen workflow routes
│   │   ├── officer.py       # Municipal officer routes & analytics
│   │   └── api.py           # Live AJAX AI endpoints
│   ├── templates/            # Jinja2 templates (Bootstrap 5)
│   └── static/               # CSS, JS (Maps, Chart.js), Uploads
├── scripts/
│   ├── seed_officer.py      # Data seeding script
│   └── train_priority_model.py # Priority model trainer
├── tests/                   # Pytest test suite
├── .env.example
├── .env
├── config.py
├── requirements.txt
├── run.py
└── README.md
```
