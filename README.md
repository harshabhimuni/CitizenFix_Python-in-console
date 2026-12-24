# CitizenFix – Console / Terminal CLI Application 🏙️💻

**CitizenFix** is an interactive **Console / Terminal Application** built in pure Python (standard library only). Complaints are kept in an in-memory list, so data resets each time the app starts.

---

## 🚀 How to Run in Console / Terminal

Requires Python 3.8+ (no extra packages). Open a terminal (PowerShell, Command Prompt, or a Linux/macOS shell) inside the project directory and run:

```bash
python main.py
# OR
python run.py
```

On Linux/macOS use `python3` if `python` is not available.

---

## 🎮 Interactive Console Menu

When you run the application in your console, you get an interactive menu:

```
=================================================================
 🏙️  CitizenFix – Civic Issue Intelligence System (Console CLI)
=================================================================
1. 👤 Citizen Portal (Report Issue / View Complaints)
2. 🛡️ Municipal Officer Gateway (Login / Manage Tickets)
3. 📊 View Analytics Summary
4. 🚪 Exit
```

### 👤 1. Citizen Portal
- **Report Issue**: Choose issue category (Pothole, Water Leak, Streetlight, Garbage), enter location, and write issue description.
- **View Complaints**: View all reported tickets formatted cleanly in console cards with status icons.

### 🛡️ 2. Municipal Officer Gateway
- **Login**: Authenticate with Officer Credentials (`officer@city.gov` / `Officer@123`).
- **Ticket Management**:
  - Filter complaints by status (**All**, **Pending**, **In Progress**, **Resolved**).
  - Update ticket status (Pending ➔ In Progress ➔ Resolved) and attach officer resolution notes.

### 📊 3. Analytics Summary
- Displays live metric counts (Total Logged, Pending, In Progress, Resolved).

---

## 📁 Project Structure

```
CitizenFix-Python-in-console/
├── main.py            # Main Console CLI Application (Interactive Terminal Loop, in-memory data)
├── run.py             # Launcher script
├── tests/test_cli.py  # Automated tests that drive the CLI end to end
└── README.md          # Project Documentation
```

---

## ✅ Tests & CI

```bash
python -m unittest discover -s tests -v
```

GitHub Actions (`.github/workflows/ci.yml`) lints the code and runs these tests on Linux and Windows for every push and pull request.
