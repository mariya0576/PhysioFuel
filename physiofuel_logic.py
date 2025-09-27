import sys, os
from tkinter import messagebox
from typing import Dict, Optional

# ---------------- Recovery Logic ----------------
DEFAULT_WEIGHTS: Dict[str, float] = {
    "sleep": 0.40,
    "intensity": 0.30,
    "hydration": 0.15,
    "nutrition": 0.15,
}

def _normalize_sleep(hours: float, optimal: float = 8.0) -> float:
    return min(max(hours, 0) / optimal, 1.0)

def _normalize_intensity(intensity: float, max_scale: float = 10.0) -> float:
    return max(0.0, 1.0 - min(max(intensity, 0), max_scale) / max_scale)

def _normalize_hydration(liters: float, target_liters: float = 3.0) -> float:
    return min(max(liters, 0) / target_liters, 1.0)

def _normalize_nutrition(adherence_pct: float) -> float:
    return min(max(adherence_pct, 0) / 100.0, 1.0)

def _normalize_weights(weights: Optional[Dict[str, float]]):
    if not weights:
        return DEFAULT_WEIGHTS.copy()
    total = sum(weights.values())
    if total <= 0:
        raise ValueError("weights must sum to > 0")
    return {k: v / total for k, v in weights.items()}

def compute_recovery_score(
    sleep_hours: float,
    intensity: float,
    water_liters: float,
    nutrition_pct: float,
    weights: Optional[Dict[str, float]] = None
) -> float:
    """Compute overall recovery score (0–100)."""
    w = _normalize_weights(weights)
    vals = {
        "sleep": _normalize_sleep(sleep_hours),
        "intensity": _normalize_intensity(intensity),
        "hydration": _normalize_hydration(water_liters),
        "nutrition": _normalize_nutrition(nutrition_pct),
    }
    score = sum(vals[k] * w.get(k, 0) for k in vals) * 100
    return round(min(max(score, 0.0), 100.0), 2)

def recovery_category(score: float) -> str:
    if score < 40: return "Poor"
    if score < 65: return "Fair"
    if score < 85: return "Good"
    return "Excellent"

def calculate_recovery_score(sleep, intensity, hydration, nutrition):
    """Convenience wrapper for GUI code."""
    score = compute_recovery_score(sleep, intensity, hydration, nutrition)
    return score, recovery_category(score)

# ---------------- Utilities ----------------
def resource_path(filename):
    """Return absolute path (for dev and PyInstaller)."""
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, filename)

# ---------------- Recipes ----------------
def load_recipes(file="recipes.txt"):
    data = {"Bulk": [], "Cut": [], "Maintain": []}
    try:
        with open(resource_path(file), "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("|")
                if len(parts) == 3 and parts[0] in data:
                    goal, name, nutrition = parts
                    data[goal].append({"name": name, "nutrition": nutrition})
    except FileNotFoundError:
        messagebox.showerror("Error", f"{file} not found!")
    return data

# ---------------- Soreness ----------------
def predict_soreness(exercise, duration, intensity, fitness_level):
    exercise_score = {
        "Pushup": 2, "Pullup": 3, "Squat": 2.5,
        "Lunges": 2, "Plank": 2.5
    }
    score = exercise_score.get(exercise, 1.5)
    score += 1 if duration < 15 else 2 if duration < 30 else 3
    score += {"Low": 1, "Medium": 2, "High": 3}.get(intensity, 0)
    score += {"Beginner": 3, "Intermediate": 2, "Advanced": 1}.get(fitness_level, 0)

    thresholds = [4, 6, 8, 10]
    levels = ["Very Low", "Low", "Medium", "High", "Very High"]
    for t, label in zip(thresholds, levels):
        if score <= t:
            return label
    return levels[-1]
