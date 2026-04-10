from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import json
import os
from datetime import datetime, date, timedelta
import calendar

app = Flask(__name__)
CORS(app)

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'habits.json')

# ─────────────────────────────────────────────
# DATA HELPERS
# ─────────────────────────────────────────────
DEFAULT_DATA = {
    "habits": [
        {"id": 1, "name": "Wake up at 6AM",    "emoji": "🌅", "goal": 30, "category": "health"},
        {"id": 2, "name": "No Smoking",         "emoji": "🚫", "goal": 30, "category": "health"},
        {"id": 3, "name": "Drink 3L Water",     "emoji": "💧", "goal": 30, "category": "health"},
        {"id": 4, "name": "Gym Workout",        "emoji": "🏋️", "goal": 30, "category": "health"},
        {"id": 5, "name": "Stretching",         "emoji": "🧘", "goal": 30, "category": "health"},
        {"id": 6, "name": "Meditation",         "emoji": "🌿", "goal": 30, "category": "mind"},
        {"id": 7, "name": "Study 1 Hour",       "emoji": "📚", "goal": 25, "category": "productivity"},
        {"id": 8, "name": "Skincare Routine",   "emoji": "✨", "goal": 30, "category": "health"},
        {"id": 9, "name": "Limit Social Media", "emoji": "📵", "goal": 30, "category": "mind"},
        {"id": 10,"name": "No Alcohol",         "emoji": "🍺", "goal": 30, "category": "health"},
        {"id": 11,"name": "Track Expenses",     "emoji": "💰", "goal": 30, "category": "finance"},
    ],
    "checks": {},
    "next_id": 12
}


def load_data():
    if not os.path.exists(DATA_FILE):
        save_data(DEFAULT_DATA)
        return DEFAULT_DATA
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_data(d):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=2, ensure_ascii=False)


# ─────────────────────────────────────────────
# PAGES
# ─────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


# ─────────────────────────────────────────────
# HABITS API
# ─────────────────────────────────────────────
@app.route('/api/habits', methods=['GET'])
def get_habits():
    d = load_data()
    return jsonify(d['habits'])


@app.route('/api/habits', methods=['POST'])
def add_habit():
    d = load_data()
    body = request.get_json()
    new_habit = {
        "id": d['next_id'],
        "name": body.get('name', 'New Habit'),
        "emoji": body.get('emoji', '🎯'),
        "goal": int(body.get('goal', 30)),
        "category": body.get('category', 'other')
    }
    d['habits'].append(new_habit)
    d['next_id'] += 1
    save_data(d)
    return jsonify(new_habit), 201


@app.route('/api/habits/<int:habit_id>', methods=['DELETE'])
def delete_habit(habit_id):
    d = load_data()
    d['habits'] = [h for h in d['habits'] if h['id'] != habit_id]
    # remove checks
    d['checks'] = {k: v for k, v in d['checks'].items()
                   if not k.startswith(f"{habit_id}_")}
    save_data(d)
    return jsonify({'deleted': habit_id})


# ─────────────────────────────────────────────
# CHECKS API
# ─────────────────────────────────────────────
@app.route('/api/checks', methods=['GET'])
def get_checks():
    """Return all checks, optionally filtered by year-month (YYYY-MM)."""
    d = load_data()
    ym = request.args.get('month')  # e.g. 2026-03
    if ym:
        filtered = {k: v for k, v in d['checks'].items() if f"_{ym}-" in k}
        return jsonify(filtered)
    return jsonify(d['checks'])


@app.route('/api/checks/toggle', methods=['POST'])
def toggle_check():
    body = request.get_json()
    habit_id = body['habit_id']
    date_str = body['date']  # YYYY-MM-DD
    key = f"{habit_id}_{date_str}"
    d = load_data()
    if key in d['checks']:
        del d['checks'][key]
        checked = False
    else:
        d['checks'][key] = True
        checked = True
    save_data(d)
    return jsonify({'key': key, 'checked': checked})


# ─────────────────────────────────────────────
# ANALYTICS API
# ─────────────────────────────────────────────
@app.route('/api/analytics/monthly', methods=['GET'])
def monthly_analytics():
    """Full analytics for a given year-month."""
    ym = request.args.get('month', datetime.now().strftime('%Y-%m'))
    year, month = map(int, ym.split('-'))
    days_in_month = calendar.monthrange(year, month)[1]
    d = load_data()
    habits = d['habits']
    checks = d['checks']

    # Per-day completion counts
    daily = []
    for day in range(1, days_in_month + 1):
        date_str = f"{year}-{month:02d}-{day:02d}"
        done = sum(1 for h in habits if f"{h['id']}_{date_str}" in checks)
        daily.append({'day': day, 'done': done, 'total': len(habits),
                      'pct': round(done / len(habits) * 100) if habits else 0})

    # Per-habit stats
    habit_stats = []
    for h in habits:
        done = sum(1 for day in range(1, days_in_month + 1)
                   if f"{h['id']}_{year}-{month:02d}-{day:02d}" in checks)
        pct = round(done / days_in_month * 100)
        habit_stats.append({'id': h['id'], 'name': h['name'],
                             'emoji': h['emoji'], 'done': done,
                             'total': days_in_month, 'pct': pct,
                             'goal': h['goal']})
    habit_stats.sort(key=lambda x: x['pct'], reverse=True)

    # Overall
    total_possible = len(habits) * days_in_month
    total_done = sum(s['done'] for s in habit_stats)
    overall_pct = round(total_done / total_possible * 100) if total_possible else 0

    # Best streak (any habit done that day)
    best_streak = cur_streak = 0
    for entry in daily:
        if entry['done'] > 0:
            cur_streak += 1
            best_streak = max(best_streak, cur_streak)
        else:
            cur_streak = 0

    return jsonify({
        'year': year, 'month': month,
        'days_in_month': days_in_month,
        'overall_pct': overall_pct,
        'total_done': total_done,
        'total_possible': total_possible,
        'best_streak': best_streak,
        'daily': daily,
        'habits': habit_stats
    })


@app.route('/api/analytics/heatmap', methods=['GET'])
def heatmap_analytics():
    """Return daily completion counts for a full year."""
    year = int(request.args.get('year', datetime.now().year))
    d = load_data()
    habits = d['habits']
    checks = d['checks']
    result = []

    start = date(year, 1, 1)
    end = date(year, 12, 31)
    cur = start
    while cur <= end:
        date_str = cur.strftime('%Y-%m-%d')
        done = sum(1 for h in habits if f"{h['id']}_{date_str}" in checks)
        result.append({'date': date_str, 'done': done, 'total': len(habits)})
        cur += timedelta(days=1)

    return jsonify(result)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
