import sqlite3
from datetime import datetime

_conn = None

def get_connection():
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(":memory:", check_same_thread=False)
        _conn.row_factory = sqlite3.Row
    return _conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password TEXT, role TEXT, created_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS complaints (id INTEGER PRIMARY KEY, user_id INTEGER, category TEXT, description TEXT, location TEXT, priority TEXT, status TEXT DEFAULT 'Pending', resolution_notes TEXT, created_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY, complaint_id INTEGER UNIQUE, rating INTEGER, comment TEXT, created_at TEXT)")
    conn.commit()

def seed_default_data():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) as count FROM users")
    if c.fetchone()["count"] == 0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO users VALUES (NULL, 'Municipal Officer', 'officer@city.gov', 'Officer@123', 'officer', ?)", (now,))
        c.execute("INSERT INTO users VALUES (NULL, 'John Citizen', 'citizen@example.com', 'Citizen@123', 'citizen', ?)", (now,))
        conn.commit()

        c.execute("SELECT id FROM users WHERE email = 'citizen@example.com'")
        u_id = c.fetchone()["id"]
        samples = [
            (u_id, "Pothole", "Large dangerous pothole on Main Street.", "Main Street & 5th Ave", "High", "Pending", "", now),
            (u_id, "Broken Streetlight", "Flickering streetlight near park entrance.", "Oak Street, Block B", "Medium", "In Progress", "", now),
            (u_id, "Water Leak", "Sidewalk water pipe leakage.", "Library Road", "High", "Resolved", "", now),
            (u_id, "Garbage", "Overflowing waste bins near market.", "Market Road", "Low", "Pending", "", now)
        ]
        c.executemany("INSERT INTO complaints VALUES (NULL, ?, ?, ?, ?, ?, ?, ?, ?)", samples)
        conn.commit()

def register_user(name, email, password, role="citizen"):
    conn = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        conn.cursor().execute("INSERT INTO users VALUES (NULL, ?, ?, ?, ?, ?)", (name, email, password, role, now))
        conn.commit()
        return True, "Registration successful!"
    except Exception:
        return False, "Email already exists."

def login_user(email, password):
    c = get_connection().cursor()
    c.execute("SELECT id, name, email, role FROM users WHERE email = ? AND password = ?", (email, password))
    res = c.fetchone()
    return dict(res) if res else None

def create_complaint(user_id, category, description, location, priority="Medium"):
    conn = get_connection()
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO complaints VALUES (NULL, ?, ?, ?, ?, ?, 'Pending', '', ?)", (user_id, category, description, location, priority, now))
    conn.commit()
    return c.lastrowid

def get_user_complaints(user_id):
    c = get_connection().cursor()
    c.execute("SELECT * FROM complaints WHERE user_id = ? ORDER BY id DESC", (user_id,))
    return [dict(r) for r in c.fetchall()]

def get_all_complaints(status_filter=None):
    c = get_connection().cursor()
    if status_filter and status_filter != "All":
        c.execute("SELECT c.*, u.name as citizen_name, u.email as citizen_email FROM complaints c JOIN users u ON c.user_id = u.id WHERE c.status = ? ORDER BY c.id DESC", (status_filter,))
    else:
        c.execute("SELECT c.*, u.name as citizen_name, u.email as citizen_email FROM complaints c JOIN users u ON c.user_id = u.id ORDER BY c.id DESC")
    return [dict(r) for r in c.fetchall()]

def update_complaint_status(complaint_id, status, resolution_notes=""):
    conn = get_connection()
    conn.cursor().execute("UPDATE complaints SET status = ?, resolution_notes = ? WHERE id = ?", (status, resolution_notes, complaint_id))
    conn.commit()

def add_feedback(complaint_id, rating, comment=""):
    conn = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        conn.cursor().execute("INSERT INTO feedback VALUES (NULL, ?, ?, ?)", (complaint_id, rating, comment, now))
        conn.commit()
        return True, "Feedback submitted!"
    except Exception:
        return False, "Feedback already submitted."

def get_analytics_summary():
    c = get_connection().cursor()
    c.execute("SELECT COUNT(*) as total FROM complaints")
    total = c.fetchone()["total"]

    def count_col(col):
        c.execute(f"SELECT {col}, COUNT(*) as cnt FROM complaints GROUP BY {col}")
        return {r[col]: r["cnt"] for r in c.fetchall()}

    return {"total": total, "status": count_col("status"), "category": count_col("category"), "priority": count_col("priority")}
