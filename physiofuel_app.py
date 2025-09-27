import tkinter as tk
from tkinter import ttk, messagebox
from physiofuel_logic import load_recipes, predict_soreness, calculate_recovery_score

# Load recipes once
recipes = load_recipes()

root = tk.Tk()
root.title("PhysioFuel")
root.geometry("550x500")

tab_control = ttk.Notebook(root)

# ----------- Diet Tab -----------
diet_tab = ttk.Frame(tab_control)
tab_control.add(diet_tab, text="Diet Suggestion")

ttk.Label(diet_tab, text="Enter Height (cm):").pack(pady=5)
height_var = tk.IntVar()
tk.Entry(diet_tab, textvariable=height_var).pack()

ttk.Label(diet_tab, text="Enter Weight (kg):").pack(pady=5)
weight_var = tk.IntVar()
tk.Entry(diet_tab, textvariable=weight_var).pack()

ttk.Label(diet_tab, text="Select Goal:").pack(pady=5)
goal_var = tk.StringVar()
goal_menu = ttk.Combobox(diet_tab, textvariable=goal_var, values=["Bulk", "Cut", "Maintain"])
goal_menu.pack()

diet_result = tk.Label(diet_tab, text="", wraplength=500, justify="left")
diet_result.pack(pady=15)

def show_diet():
    goal = goal_var.get()
    weight = weight_var.get()

    if not goal or weight <= 0:
        diet_result.config(text="Please enter valid weight and goal.")
        return

    # Calorie calculation
    maintain_cal = 22 * weight
    if goal == "Bulk":
        target_cal = maintain_cal + 400
    elif goal == "Cut":
        target_cal = maintain_cal - 400
    else:
        target_cal = maintain_cal

    output = f"Target Calories for {goal}: {target_cal} kcal/day\n\n"
    if goal in recipes:
        output += "Sample Recipes:\n"
        for r in recipes[goal]:
            output += f"- {r['name']} ({r['nutrition']})\n"
    else:
        output += "No recipes available."
    
    diet_result.config(text=output)

def save_diet():
    text = diet_result.cget("text")
    if not text.strip():
        messagebox.showwarning("Warning", "No diet result to save!")
        return
    with open("fitness_output.txt", "a") as f:
        f.write("---- Diet Suggestion ----\n")
        f.write(text + "\n\n")
    messagebox.showinfo("Saved", "Diet suggestion saved to fitness_output.txt")

ttk.Button(diet_tab, text="Get Recipes", command=show_diet).pack(pady=5)
ttk.Button(diet_tab, text="Save to File", command=save_diet).pack(pady=5)

# ----------- Soreness Tab -----------
sore_tab = ttk.Frame(tab_control)
tab_control.add(sore_tab, text="Soreness Prediction")

ttk.Label(sore_tab, text="Select Exercise:").pack()
exercise_var = tk.StringVar()
ttk.Combobox(sore_tab, textvariable=exercise_var,
             values=["Pushup", "Pullup", "Squat", "Lunges", "Plank", "Other"]).pack()

ttk.Label(sore_tab, text="Duration (minutes):").pack()
duration_var = tk.IntVar()
tk.Entry(sore_tab, textvariable=duration_var).pack()

ttk.Label(sore_tab, text="Intensity:").pack()
intensity_var = tk.StringVar()
ttk.Combobox(sore_tab, textvariable=intensity_var,
             values=["Low", "Medium", "High"]).pack()

ttk.Label(sore_tab, text="Fitness Level:").pack()
fitness_var = tk.StringVar()
ttk.Combobox(sore_tab, textvariable=fitness_var,
             values=["Beginner", "Intermediate", "Advanced"]).pack()

sore_result = tk.Label(sore_tab, text="", wraplength=500, justify="left")
sore_result.pack(pady=15)

def show_soreness():
    exercise = exercise_var.get()
    try:
        duration = int(duration_var.get())
    except:
        sore_result.config(text="Please enter a valid duration.")
        return
    intensity = intensity_var.get()
    fitness_level = fitness_var.get()

    if not exercise or not intensity or not fitness_level:
        sore_result.config(text="Please fill all fields.")
        return

    prediction = predict_soreness(exercise, duration, intensity, fitness_level)
    sore_result.config(text=f"Predicted Soreness: {prediction}")

def save_soreness():
    text = sore_result.cget("text")
    if not text.strip():
        messagebox.showwarning("Warning", "No soreness prediction to save!")
        return
    with open("fitness_output.txt", "a") as f:
        f.write("---- Soreness Prediction ----\n")
        f.write(text + "\n\n")
    messagebox.showinfo("Saved", "Soreness prediction saved to fitness_output.txt")

ttk.Button(sore_tab, text="Predict", command=show_soreness).pack(pady=5)
ttk.Button(sore_tab, text="Save to File", command=save_soreness).pack(pady=5)

# ----------- Recovery Tab -----------
recovery_tab = ttk.Frame(tab_control)
tab_control.add(recovery_tab, text="Recovery Score")

ttk.Label(recovery_tab, text="Sleep (0–12 hours):").pack(pady=5)
entry_sleep = tk.Entry(recovery_tab); entry_sleep.pack()

ttk.Label(recovery_tab, text="Workout Intensity (0–10):").pack(pady=5)
entry_intensity = tk.Entry(recovery_tab); entry_intensity.pack()

ttk.Label(recovery_tab, text="Hydration (0–100):").pack(pady=5)
entry_hydration = tk.Entry(recovery_tab); entry_hydration.pack()

ttk.Label(recovery_tab, text="Nutrition Adherence (0–100):").pack(pady=5)
entry_nutrition = tk.Entry(recovery_tab); entry_nutrition.pack()

recovery_result = tk.Label(recovery_tab, text="")
recovery_result.pack(pady=10)

def calculate_recovery():
    try:
        sleep = float(entry_sleep.get())
        intensity = float(entry_intensity.get())
        hydration = float(entry_hydration.get())
        nutrition = float(entry_nutrition.get())
    except ValueError:
        messagebox.showerror("Error", "Please enter valid numbers")
        return

    score, category = calculate_recovery_score(sleep, intensity, hydration, nutrition)
    recovery_result.config(text=f"Recovery Score: {score:.1f} ({category})")

def save_recovery():
    text = recovery_result.cget("text")
    if not text.strip():
        messagebox.showwarning("Warning", "No recovery result to save!")
        return
    try:
        with open("fitness_output.txt", "a", encoding="utf-8") as f:
            f.write("---- Recovery Score ----\n")
            f.write(text + "\n\n")
        messagebox.showinfo("Saved", "Recovery score saved to fitness_output.txt")
    except Exception as e:
        messagebox.showerror("Error", f"Could not save recovery result: {e}")

ttk.Button(recovery_tab, text="Compute Recovery", command=calculate_recovery).pack(pady=5)
ttk.Button(recovery_tab, text="Save to File", command=save_recovery).pack(pady=5)

# ----------- About Tab -----------
about_tab = ttk.Frame(tab_control, padding=12)
tab_control.add(about_tab, text="About")

heading = ttk.Label(about_tab, text="PhysioFuel — Overview", font=("Segoe UI", 14, "bold"))
heading.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

about_summary = (
    "Welcome to PhysioFuel!\n\n"
    "Diet Suggestion:\n"
    " • Calculates daily calorie needs based on weight and goal.\n"
    " • Suggests sample recipes from recipes.txt.\n\n"
    "Soreness Prediction:\n"
    " • Predicts muscle soreness based on exercise type, duration, intensity, and fitness level.\n\n"
    "Recovery Score:\n"
    " • Computes recovery using sleep, workout intensity, hydration, and nutrition adherence.\n"
    " • Provides a category (Poor, Fair, Good, Excellent).\n\n"
    "Tip: Use each tab to enter your data. Use the Save/Export buttons to persist results."
)

summary_label = ttk.Label(about_tab, text=about_summary, wraplength=520, justify="left", font=("Segoe UI", 11))
summary_label.grid(row=1, column=0, columnspan=2, sticky="nw")

def export_summary():
    try:
        with open("physiofuel_summary.txt", "w", encoding="utf-8") as f:
            f.write("PhysioFuel Summary\n\n")
            f.write(about_summary)
        messagebox.showinfo("Exported", "Summary exported to physiofuel_summary.txt")
    except Exception as e:
        messagebox.showerror("Error", f"Could not export summary: {e}")

def contact_support():
    messagebox.showinfo("Contact Support", "Email: support@physiofuel.com\nPhone: +91 12345 67890")

btn_frame = ttk.Frame(about_tab)
btn_frame.grid(row=2, column=0, columnspan=2, pady=(12, 0))

ttk.Button(btn_frame, text="Export Summary", command=export_summary).grid(row=0, column=0, padx=6)
ttk.Button(btn_frame, text="Contact Support", command=contact_support).grid(row=0, column=1, padx=6)

about_tab.columnconfigure(0, weight=1)
about_tab.columnconfigure(1, weight=1)

tab_control.pack(expand=1, fill="both")

root.mainloop()
