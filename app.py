from flask import Flask, render_template, request, redirect, url_for
import csv
import os
from datetime import date

app = Flask(__name__)

CSV_FILE = "plant.csv"

# Create CSV file if it does not exist
def create_file():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["name", "water_date", "notes"])


# Read plant details
def read_plants():
    create_file()
    with open(CSV_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


# Save plant details
def save_plants(plants):
    with open(CSV_FILE, "w", newline="") as file:
        fields = ["name", "water_date", "notes"]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(plants)


# Home page
@app.route("/")
def home():
    plants = read_plants()

    today = date.today().isoformat()

    return render_template(
        "index.html",
        plants=plants,
        total=len(plants),
        today=today
    )


# Add a plant
@app.route("/add", methods=["POST"])
def add_plant():
    name = request.form.get("name", "").strip()
    water_date = request.form.get("water_date", "").strip()
    notes = request.form.get("notes", "").strip()

    if not name or not water_date:
        return redirect(url_for("home"))

    try:
        selected_date = date.fromisoformat(water_date)
        if selected_date > date.today():
            return redirect(url_for("home"))
    except ValueError:
        return redirect(url_for("home"))

    plants = read_plants()

    plants.append({
        "name": name,
        "water_date": water_date,
        "notes": notes
    })

    save_plants(plants)

    return redirect(url_for("home"))


# Delete a plant
@app.route("/delete/<int:index>", methods=["POST"])
def delete_plant(index):
    plants = read_plants()

    if 0 <= index < len(plants):
        plants.pop(index)
        save_plants(plants)

    return redirect(url_for("home"))


if __name__ == "__main__":
    create_file()
    app.run(debug=True)