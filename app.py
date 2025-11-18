from flask import Flask, render_template, request, redirect, session
from pymongo import MongoClient
from dotenv import load_dotenv
import os
import smtplib
import random
from bson import ObjectId
from datetime import datetime, timedelta
import threading
import time
import io
import csv
from flask import send_file
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

load_dotenv()
app = Flask(__name__)
app.secret_key = "surya_secret"

# DB connect
client = MongoClient(os.getenv("MONGO_URI"))
db = client["home_organizer"]

users = db["user"]
grocery = db["grocery"]
medicine = db["medicine"]
appliance = db["appliance"]
ration = db["ration"]

# Email variables
EMAIL = os.getenv("EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")

# -------------------------------------------------------
#                 EMAIL OTP FUNCTION
# -------------------------------------------------------
def send_otp(email, otp):
    with smtplib.SMTP("smtp.gmail.com", 587) as s:
        s.starttls()
        s.login(EMAIL, APP_PASSWORD)
        message = f"Subject: OTP Verification\n\nYour OTP is {otp}"
        s.sendmail(EMAIL, email, message)

# -------------------------------------------------------
#       SEND ONE SINGLE COMBINED REMINDER EMAIL
# -------------------------------------------------------
from email.mime.text import MIMEText

def send_combined_expiry_email(email, combined_data):
    subject = "Items Expiring Soon – Reminder"

    body = "Hello,\n\nThe following items will expire soon:\n\n"

    for item in combined_data:
        body += f"- {item['category']}: {item['name']} (expires on {item['expiry']})\n"

    body += "\nPlease check and replace them.\n\nRegards,\nHome Organizer"

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = email

    with smtplib.SMTP("smtp.gmail.com", 587) as s:
        s.starttls()
        s.login(EMAIL, APP_PASSWORD)
        s.sendmail(EMAIL, email, msg.as_string())



    print("Sent combined expiry mail to:", email)


# -------------------------------------------------------
#                 HOME REDIRECT
# -------------------------------------------------------
@app.route("/")
def home():
    return redirect("/login")

# -------------------------------------------------------
#                     SIGNUP
# -------------------------------------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        password = request.form["password"]

        existing = users.find_one({"email": email})
        if existing:
            return render_template("signup.html", message="User already exists!")

        otp = random.randint(100000, 999999)

        session["temp_user"] = {
            "name": name,
            "phone": phone,
            "email": email,
            "password": password,
            "otp": otp
        }

        send_otp(email, otp)
        return redirect("/verify-otp")

    return render_template("signup.html")

# -------------------------------------------------------
#                     OTP VERIFY
# -------------------------------------------------------
@app.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():
    if request.method == "POST":
        user_otp = request.form["otp"]
        real_otp = session["temp_user"]["otp"]

        if str(real_otp) == str(user_otp):
            user_data = {
                "name": session["temp_user"]["name"],
                "phone": session["temp_user"]["phone"],
                "email": session["temp_user"]["email"],
                "password": session["temp_user"]["password"]
            }

            users.insert_one(user_data)
            session.pop("temp_user")
            return redirect("/login")

        else:
            return render_template("verify_otp.html", message="Invalid OTP!")

    return render_template("verify_otp.html")

# -------------------------------------------------------
#                      LOGIN
# -------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = users.find_one({"email": email, "password": password})

        if user:
            session["user"] = email
            return redirect("/dashboard")
        else:
            return render_template("login.html", message="Invalid credentials!")

    return render_template("login.html")

# -------------------------------------------------------
#                      LOGOUT
# -------------------------------------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# -------------------------------------------------------
#                    DASHBOARD
# -------------------------------------------------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    user_email = session["user"]

    # Counts
    grocery_count = grocery.count_documents({"email": user_email})
    medicine_count = medicine.count_documents({"email": user_email})
    appliance_count = appliance.count_documents({"email": user_email})
    ration_count = ration.count_documents({"email": user_email})

    tomorrow = (datetime.now() + timedelta(days=1)).date()

    def expiring_count(collection, date_field):
        count = collection.count_documents({
            "email": user_email,
            date_field: {"$eq": tomorrow.strftime("%Y-%m-%d")}
        })
        return count or 0

    exp_groceries = expiring_count(grocery, "expiry")
    exp_medicines = expiring_count(medicine, "expiry")
    exp_appliances = expiring_count(appliance, "warranty")

    # Fetch recently added items (latest 3 per category)
    recent_groceries = list(grocery.find({"email": user_email}).sort("_id", -1).limit(3))
    recent_medicines = list(medicine.find({"email": user_email}).sort("_id", -1).limit(3))
    recent_appliances = list(appliance.find({"email": user_email}).sort("_id", -1).limit(3))

    return render_template(
        "dashboard.html",
        grocery_count=grocery_count,
        medicine_count=medicine_count,
        appliance_count=appliance_count,
        ration_count=ration_count,
        exp_groceries=exp_groceries,
        exp_medicines=exp_medicines,
        exp_appliances=exp_appliances,
        recent_groceries=recent_groceries,
        recent_medicines=recent_medicines,
        recent_appliances=recent_appliances
    )




# ==================================================================
#                         GROCERY CRUD
# ==================================================================
@app.route("/grocery")
def grocery_page():
    if "user" not in session:
        return redirect("/login")
    items = grocery.find({"email": session['user']})
    return render_template("grocery.html", items=list(items))

@app.route("/add-grocery", methods=["POST"])
def add_grocery():
    item = request.form["item"]
    quantity = request.form["quantity"]
    expiry = request.form["expiry"]

    grocery.insert_one({
        "email": session["user"],
        "item": item,
        "quantity": quantity,
        "expiry": expiry
    })

    return redirect("/grocery")
@app.route("/edit-grocery/<id>", methods=["POST"])
def edit_grocery(id):
    if "user" not in session:
        return {"error": "Not logged in"}, 401

    data = request.get_json()
    update_data = {
        "item": data.get("item"),
        "quantity": data.get("quantity"),
        "expiry": data.get("expiry") or None
    }

    result = grocery.update_one(
        {"_id": ObjectId(id), "email": session["user"]},
        {"$set": update_data}
    )

    if result.modified_count > 0:
        return {"success": True}
    else:
        return {"error": "Update failed"}, 400

@app.route("/delete-grocery/<id>")
def delete_grocery(id):
    grocery.delete_one({"_id": ObjectId(id)})
    return redirect("/grocery")

# ==================================================================
#                         MEDICINE CRUD
# ==================================================================
@app.route("/medicine")
def medicine_page():
    if "user" not in session:
        return redirect("/login")

    meds = list(medicine.find({"email": session["user"]}))
    return render_template("medicine.html", medicines=meds)

@app.route("/add-medicine", methods=["POST"])
def add_medicine():
    if "user" not in session:
        return redirect("/login")

    name = request.form["name"]
    stock = request.form["stock"]
    expiry = request.form["expiry"] or None

    medicine.insert_one({
        "email": session["user"],
        "name": name,
        "stock": stock,
        "expiry": expiry
    })

    return redirect("/medicine")

@app.route("/delete-medicine/<id>")
def delete_medicine(id):
    if "user" not in session:
        return redirect("/login")
    medicine.delete_one({"_id": ObjectId(id)})
    return redirect("/medicine")

@app.route("/edit-medicine/<id>", methods=["POST"])
def edit_medicine(id):
    if "user" not in session:
        return {"error": "not logged in"}, 401

    data = request.get_json()
    update_data = {
        "name": data["name"],
        "stock": data["stock"],
        "expiry": data["expiry"] or None
    }

    medicine.update_one(
        {"_id": ObjectId(id)},
        {"$set": update_data}
    )

    return {"success": True}

# ==================================================================
#                         APPLIANCE CRUD
# ==================================================================
# ================= APPLIANCE CRUD =================
@app.route("/appliance")
def appliance_page():
    if "user" not in session:
        return redirect("/login")
    items = appliance.find({"email": session['user']})
    return render_template("appliance.html", items=list(items))

@app.route("/add-appliance", methods=["POST"])
def add_appliance():
    if "user" not in session:
        return redirect("/login")

    name = request.form["name"]
    purchase = request.form["purchase"]
    warranty = request.form["warranty"]

    appliance.insert_one({
        "email": session["user"],
        "name": name,
        "purchase": purchase,
        "warranty": warranty
    })

    return redirect("/appliance")

@app.route("/edit-appliance/<id>", methods=["POST"])
def edit_appliance(id):
    if "user" not in session:
        return {"error": "Not logged in"}, 401

    data = request.get_json()
    update_data = {
        "name": data.get("name"),
        "purchase": data.get("purchase"),
        "warranty": data.get("warranty") or None
    }

    appliance.update_one(
        {"_id": ObjectId(id), "email": session["user"]},
        {"$set": update_data}
    )

    return {"success": True}

@app.route("/delete-appliance/<id>")
def delete_appliance(id):
    if "user" not in session:
        return redirect("/login")
    appliance.delete_one({"_id": ObjectId(id), "email": session["user"]})
    return redirect("/appliance")


# ==================================================================
#                         RATION CRUD
# ==================================================================
@app.route("/ration")
def ration_page():
    if "user" not in session:
        return redirect("/login")
    items = ration.find({"email": session['user']})
    return render_template("ration.html", items=list(items))

@app.route("/add-ration", methods=["POST"])
def add_ration():
    item = request.form["item"]
    qty = request.form["qty"]

    ration.insert_one({
        "email": session["user"],
        "item": item,
        "qty": qty
    })

    return redirect("/ration")

@app.route("/delete-ration/<id>")
def delete_ration(id):
    ration.delete_one({"_id": ObjectId(id)})
    return redirect("/ration")

@app.route("/edit-ration/<id>", methods=["POST"])
def edit_ration(id):
    data = request.get_json()

    ration.update_one(
        {"_id": ObjectId(id)},
        {"$set": {
            "item": data["item"],
            "qty": data["qty"]
        }}
    )

    return {"success": True}

import csv
from flask import send_file
import io

# ================= REPORT PAGE =================
from datetime import datetime

# ================= REPORT PAGE =================
@app.route("/reports")
def report_page():
    if "user" not in session:
        return redirect("/login")

    user_email = session["user"]
    today = datetime.now().date()

    def days_left(date_str):
        if not date_str:
            return "-"
        exp_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        delta = (exp_date - today).days
        return delta if delta >= 0 else 0

    groceries = list(grocery.find({"email": user_email}))
    medicines = list(medicine.find({"email": user_email}))
    appliances = list(appliance.find({"email": user_email}))
    rations = list(ration.find({"email": user_email}))

    # Add days_left field
    for g in groceries:
        g['days_left'] = days_left(g.get('expiry'))

    for m in medicines:
        m['days_left'] = days_left(m.get('expiry'))

    for a in appliances:
        a['days_left'] = days_left(a.get('warranty'))

    return render_template(
        "report.html",
        groceries=groceries,
        medicines=medicines,
        appliances=appliances,
        rations=rations
    )

# ================= EXPORT REPORT AS CSV =================


# ------------------ CSV Export ------------------
@app.route("/report/export")
def export_report():
    if "user" not in session:
        return redirect("/login")

    user_email = session["user"]
    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow(["Category", "Name/Item", "Quantity/Stock", "Expiry/Purchase/Warranty", "Days to Expire"])

    today = datetime.now().date()

    def days_left(date_str):
        if not date_str:
            return ""
        exp_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        delta = (exp_date - today).days
        return delta if delta >= 0 else 0

    # Groceries
    for g in grocery.find({"email": user_email}):
        writer.writerow([
            "Grocery", 
            g["item"], 
            g.get("quantity",""), 
            g.get("expiry",""), 
            days_left(g.get("expiry"))
        ])

    # Medicines
    for m in medicine.find({"email": user_email}):
        writer.writerow([
            "Medicine",
            m["name"],
            m.get("stock",""),
            m.get("expiry",""),
            days_left(m.get("expiry"))
        ])

    # Appliances
    for a in appliance.find({"email": user_email}):
        writer.writerow([
            "Appliance",
            a["name"],
            "",
            a.get("warranty",""),
            days_left(a.get("warranty"))
        ])

    # Rations
    for r in ration.find({"email": user_email}):
        writer.writerow(["Ration", r["item"], r.get("qty",""), "", ""])

    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="home_report.csv"
    )


# ------------------ PDF Export ------------------
@app.route("/report/export/pdf")
def export_report_pdf():
    if "user" not in session:
        return redirect("/login")

    user_email = session["user"]
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    pdf.setTitle("Home Report")

    y = height - 50
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, y, "My Home Report")
    y -= 30
    pdf.setFont("Helvetica", 12)

    today = datetime.now().date()

    def days_left(date_str):
        if not date_str:
            return "-"
        exp_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        delta = (exp_date - today).days
        return delta if delta >= 0 else 0

    # Helper to write tables
    def write_section(title, items, headers, get_row):
        nonlocal y
        y -= 20
        pdf.setFont("Helvetica-Bold", 14)
        pdf.drawString(50, y, title)
        y -= 20
        pdf.setFont("Helvetica-Bold", 12)
        x_positions = [50, 200, 300, 400, 500]
        for i, h in enumerate(headers):
            pdf.drawString(x_positions[i], y, h)
        y -= 15
        pdf.setFont("Helvetica", 12)
        for item in items:
            row = get_row(item)
            for i, val in enumerate(row):
                pdf.drawString(x_positions[i], y, str(val))
            y -= 15
            if y < 50:
                pdf.showPage()
                y = height - 50

    # Groceries
    groceries_list = list(grocery.find({"email": user_email}))
    write_section(
        "Groceries",
        groceries_list,
        ["Item","Quantity","Expiry","Days Left",""],
        lambda g: [g["item"], g.get("quantity",""), g.get("expiry","-"), days_left(g.get("expiry")),""]
    )

    # Medicines
    medicines_list = list(medicine.find({"email": user_email}))
    write_section(
        "Medicines",
        medicines_list,
        ["Name","Stock","Expiry","Days Left",""],
        lambda m: [m["name"], m.get("stock",""), m.get("expiry","-"), days_left(m.get("expiry")),""]
    )

    # Appliances
    appliances_list = list(appliance.find({"email": user_email}))
    write_section(
        "Appliances",
        appliances_list,
        ["Name","Purchase","Warranty","Days Left",""],
        lambda a: [a["name"], a.get("purchase","-"), a.get("warranty","-"), days_left(a.get("warranty")),""]
    )

    # Rations
    rations_list = list(ration.find({"email": user_email}))
    write_section(
        "Ration Items",
        rations_list,
        ["Item","Quantity","","",""],
        lambda r: [r["item"], r.get("qty",""), "","",""]
    )

    pdf.save()
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name="home_report.pdf",
        mimetype="application/pdf"
    )

# ==================================================================
#            SETTINGS AND ACCOUNT MANAGEMENT
# ==================================================================
from flask import flash, get_flashed_messages, redirect, session, render_template, request

@app.route("/settings")
def settings_page():
    if "user" not in session:
        return redirect("/login")
    
    user_data = users.find_one({"email": session["user"]})
    return render_template(
        "settings.html",
        user_email=user_data["email"],
        user_phone=user_data.get("phone", "")
    )

@app.route("/settings/update-profile", methods=["POST"])
def update_profile():
    if "user" not in session:
        return redirect("/login")
    
    email = request.form["email"]
    phone = request.form["phone"]
    users.update_one({"email": session["user"]}, {"$set": {"email": email, "phone": phone}})
    
    session["user"] = email
    flash("Profile updated successfully", "success")
    return redirect("/settings")

@app.route("/settings/change-password", methods=["POST"])
def change_password():
    if "user" not in session:
        return redirect("/login")
    
    current = request.form["current_password"]
    new = request.form["new_password"]
    confirm = request.form["confirm_password"]
    
    user = users.find_one({"email": session["user"]})
    
    if user["password"] != current:
        flash("Current password is incorrect", "error")
        return redirect("/settings")
    
    if new != confirm:
        flash("New passwords do not match", "error")
        return redirect("/settings")
    
    users.update_one({"email": session["user"]}, {"$set": {"password": new}})
    flash("Password changed successfully", "success")
    return redirect("/settings")

@app.route("/settings/delete-account", methods=["POST"])
def delete_account():
    if "user" not in session:
        return redirect("/login")
    
    users.delete_one({"email": session["user"]})
    session.clear()
    flash("Account deleted successfully", "success")
    return redirect("/signup")



# ==================================================================
#            EXPIRY CHECKER (SINGLE COMBINED EMAIL)
# ==================================================================
def expiry_checker():
    while True:
        print("Running expiry check...")

        today = datetime.now().date()
        warn_date = today + timedelta(days=1)

        # Group by user
        users_list = users.find({})
        for user in users_list:
            user_email = user["email"]
            combined_data = []

            # Grocery
            for g in grocery.find({"email": user_email, "expiry": {"$ne": None}}):
                exp = datetime.strptime(g["expiry"], "%Y-%m-%d").date()
                if exp == warn_date:
                    combined_data.append({
                        "category": "Grocery",
                        "name": g["item"],
                        "expiry": g["expiry"]
                    })

            # Medicine
            for m in medicine.find({"email": user_email, "expiry": {"$ne": None}}):
                exp = datetime.strptime(m["expiry"], "%Y-%m-%d").date()
                if exp == warn_date:
                    combined_data.append({
                        "category": "Medicine",
                        "name": m["name"],
                        "expiry": m["expiry"]
                    })

            # Appliance (Warranty)
            for a in appliance.find({"email": user_email, "warranty": {"$ne": None}}):
                exp = datetime.strptime(a["warranty"], "%Y-%m-%d").date()
                if exp == warn_date:
                    combined_data.append({
                        "category": "Appliance Warranty",
                        "name": a["name"],
                        "expiry": a["warranty"]
                    })

            # Send email ONLY if items exist for that user
            if combined_data:
                send_combined_expiry_email(user_email, combined_data)

        time.sleep(86400)  # Run daily

# -------------------------------------------------------
#                     RUN APP
# -------------------------------------------------------
if __name__ == "__main__":
    checker_thread = threading.Thread(target=expiry_checker, daemon=True)
    checker_thread.start()
    app.run(debug=True)
