from datetime import date, timedelta

HOURS = {"Small": 8, "Medium": 18, "Big": 32}
STAGES = [("Understand the brief", .15), ("Research", .25), ("Plan and outline", .15), ("Write your draft", .25), ("Review and submit", .20)]

def build_plan(due_date: str, hours_per_week: int, size: str):
    due = date.fromisoformat(due_date)
    total = HOURS.get(size, 18)
    start = date.today()
    remaining = max(5, (due - start).days)
    stages = []
    cursor = start
    for name, weight in STAGES:
        span = max(1, round(remaining * weight))
        end = min(due, cursor + timedelta(days=span))
        stages.append({"name": name, "start": cursor.isoformat(), "end": end.isoformat(), "hours": round(total * weight, 1), "done": False})
        cursor = min(due, end + timedelta(days=1))
    return {"made": True, "due_date": due.isoformat(), "hours_per_week": hours_per_week, "size": size, "total_hours": total, "bars": stages, "done_stages": []}
