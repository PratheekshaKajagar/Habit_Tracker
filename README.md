# 🎯 Habit Tracker

A full-stack habit tracker built with **Python (Flask)** + **HTML/CSS/JS** + **Chart.js**.
Data is stored in a local JSON file. All charts and the monthly grid are driven by REST APIs.

---

## 📁 Project Structure

```
habit-tracker/
├── app.py                  # Flask backend + REST API
├── requirements.txt        # Python dependencies
├── data/
│   └── habits.json         # Auto-created on first run
└── templates/
    └── index.html          # Full frontend (single file)
```

---

## 🚀 Setup in PyCharm

### 1. Open the project
File → Open → select the `habit-tracker` folder

### 2. Create a virtual environment
PyCharm will prompt you, or do it manually:
```bash
python -m venv venv
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```
Then open: **http://127.0.0.1:5000**

> To run in PyCharm: right-click `app.py` → **Run 'app'**

---

## 🌐 REST API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/habits` | List all habits |
| POST | `/api/habits` | Add a new habit |
| DELETE | `/api/habits/<id>` | Delete a habit |
| GET | `/api/checks?month=YYYY-MM` | Get checks for a month |
| POST | `/api/checks/toggle` | Toggle a day check |
| GET | `/api/analytics/monthly?month=YYYY-MM` | Full analytics for a month |
| GET | `/api/analytics/heatmap?year=YYYY` | Year heatmap data |

### POST /api/habits
```json
{ "name": "Gym Workout", "emoji": "🏋️", "goal": 30, "category": "health" }
```

### POST /api/checks/toggle
```json
{ "habit_id": 1, "date": "2026-03-07" }
```

---

## 📊 Features

- **Monthly Grid** — Click any day cell to log/unlog a habit
- **Analytics View** — Donut chart (completion %), line chart (daily %), bar chart (weekly avg), top habits ranking
- **Heatmap** — Full-year activity heatmap (GitHub-style)
- **Sidebar** — Live stats: today's score, best streak, month completion
- **Add/Delete habits** — Emoji picker, goal, category
- **Month navigation** — Browse any past or future month

---

## 🚢 Deploy to Production

### Option A — PythonAnywhere (free)
1. Sign up at pythonanywhere.com
2. Upload files via the Files tab
3. Create a new Web App → Flask → point to `app.py`

### Option B — Railway / Render
```bash
# Add a Procfile:
echo "web: python app.py" > Procfile
# Push to GitHub → connect to Railway or Render
```

### Option C — Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "app.py"]
```

---

## 📝 Git Setup

```bash
git init
git add .
git commit -m "feat: initial habit tracker"
git remote add origin https://github.com/YOUR_USERNAME/habit-tracker.git
git push -u origin main
```

Add a `.gitignore`:
```
venv/
__pycache__/
*.pyc
data/habits.json   # optional: exclude personal data
```
