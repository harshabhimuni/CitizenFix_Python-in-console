# CitizenFix – Civic Issue Intelligence Platform 🏙️🌐

**CitizenFix** is a lightweight, full-stack civic issue management web application built using **Standard Python**, **Basic SQLite (Raw SQL)**, and a **Modern Responsive Frontend** (`index.html`).

---

## 🚀 Quick Setup & How to Run

Open your PowerShell / Command Prompt terminal in the project directory and run:

```powershell
python server.py
# OR
python run.py
```

Then open your web browser and navigate to:
👉 **`http://localhost:8000`**

---

## 🔑 Demo Login Credentials

The application automatically initializes default demo accounts:

| User Role | Email | Password | Web UI Capabilities |
|---|---|---|---|
| **Municipal Officer** | `officer@city.gov` | `Officer@123` | View complaint queue, filter by status, update issue status to *Resolved* with resolution notes, and view aggregate stats. |
| **Citizen** | `citizen@example.com` | `Citizen@123` | Submit civic complaints (Pothole, Water Leak, Streetlight, etc.), track complaint status, and rate resolved complaints. |

---

## 🎨 Background Image & UI Styling Code (`index.html`)

The frontend uses an AI-generated smart city background image (`city_background.jpg`) with a dark overlay to maintain visual clarity and contrast:

```css
body {
    background-color: var(--bg-dark);
    background-image:
        linear-gradient(rgba(15, 23, 42, 0.85), rgba(15, 23, 42, 0.85)),
        url('city_background.jpg');
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    color: var(--text-main);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}
```

---

## 💻 Core Code Structure & Implementation

### 1. Web Server (`server.py`)
Built using Python standard library (`http.server` & `json`):

```python
import http.server
import json
import urllib.parse
import database

class CitizenFixRequestHandler(http.server.BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ['/', '/index.html']:
            self.send_file('index.html')
            return
        elif parsed.path == '/api/complaints':
            data = database.get_all_complaints()
            self.send_json({"success": True, "complaints": data})
```

---

### 2. SQLite Database Manager (`database.py`)
Executes raw SQL queries with standard `sqlite3`:

```sql
-- 1. Create Complaints Table
CREATE TABLE IF NOT EXISTS complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    location TEXT NOT NULL,
    priority TEXT NOT NULL DEFAULT 'Medium',
    status TEXT NOT NULL DEFAULT 'Pending',
    resolution_notes TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- 2. Fetch Complaints with Citizen Information
SELECT c.id, c.category, c.description, c.location, c.priority, c.status, 
       c.resolution_notes, c.created_at, u.name as citizen_name
FROM complaints c 
JOIN users u ON c.user_id = u.id
ORDER BY c.id DESC;
```

---

### 3. Pure HTML / Client-Side Edition (Alternative)
To run the application **without Python or SQLite**:
- Refactor `index.html` JavaScript `fetch()` endpoints to use browser `localStorage`.
- Open `index.html` directly in any web browser without running `server.py`.

---

## 📁 Core Project Files

```
projecttt/
├── index.html                           # Responsive Web Frontend (HTML5/CSS3/JS)
├── city_background.jpg                  # Futuristic Smart City Background Image
├── server.py                            # Python BaseHTTPRequestHandler Web Server
├── database.py                          # SQLite Database Operations & Raw SQL
├── run.py                               # Launcher script
├── generate_documentation_pdf.py        # PDF Documentation Generator
└── CitizenFix_Project_Documentation.pdf # PDF Report Document
```
