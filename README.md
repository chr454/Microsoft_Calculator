# 🔬 MicroCalc — Microscope Size Calculator

A full-stack Computational Biology tool that calculates the **real-life size** of a specimen from its microscope image measurements.

---

## Project Structure

```
microscope_calculator/
│
├── app.py              ← Flask web app (primary application)
├── calculator.py       ← Core calculation logic (shared)
├── database.py         ← SQLite database layer (shared)
├── gui.py              ← Python/Tkinter GUI (kept for assignment marks)
├── requirements.txt    ← Python dependencies
├── Procfile            ← Gunicorn start command (for Render/Heroku)
├── render.yaml         ← Render hosting configuration
├── .gitignore
│
├── templates/
│   └── index.html      ← Web app HTML template
│
├── static/
│   ├── css/
│   │   └── style.css   ← Web app styles
│   ├── js/
│   │   └── main.js     ← Web app JavaScript
│   └── uploads/        ← Uploaded specimen images
│
└── instance/
    └── microscope.db   ← SQLite database (auto-created)
```

---

## Features

- Upload a specimen image
- Enter the measured size in mm
- Select microscope type from a dropdown (18 types with real magnification factors)
- Select output unit (nm, µm, mm, cm, m)
- Displays real size with formula breakdown
- Stores all calculations in a SQLite database (username, specimen size, actual size)
- History tab to view and delete records
- Python-based Tkinter GUI (`gui.py`) kept for assignment purposes

---

## How the Calculation Works

```
Real Size (m) = Measured Size (mm) ÷ (1000 × Magnification)
```

Then converted to the selected output unit.

---

## Local Setup

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/microscope-calculator.git
cd microscope-calculator
```

### 2. Create a virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Web App
```bash
python app.py
```
Open your browser at: http://localhost:5000

### 5. Run the Python GUI (Tkinter)
```bash
python gui.py
```

---

## GitHub — Pushing Your Code

### First time setup
```bash
git init
git add .
git commit -m "Initial commit: Microscope Size Calculator"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/microscope-calculator.git
git push -u origin main
```

### Subsequent pushes
```bash
git add .
git commit -m "Your commit message"
git push
```

---

## Free Hosting on Render

1. Go to https://render.com and sign up (free)
2. Click **New → Web Service**
3. Connect your GitHub account and select this repository
4. Fill in the settings:
   - **Name**: microscope-calculator (or any name)
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
5. Click **Create Web Service**
6. Wait ~2 minutes for the build to complete
7. Your app will be live at: `https://YOUR-APP-NAME.onrender.com`

> ⚠️ Note: Render's free tier spins down after 15 minutes of inactivity.
> The first request after inactivity may take ~30 seconds to respond.

---

## Technologies Used

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Flask |
| Database | SQLite (via Python's built-in sqlite3) |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Python GUI | Tkinter + Pillow |
| Hosting | Render (free tier) |
| Server | Gunicorn |

---

## Course Info

Project 1 — Computational Biology & Interdisciplinary Studies
