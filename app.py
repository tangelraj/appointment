from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from apscheduler.schedulers.background import BackgroundScheduler

from database import db
from models import Appointment

app = Flask(__name__)
app.secret_key = "12345"

# ----------------- DB CONFIG -----------------
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///clinic.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# ----------------- Home -----------------
@app.route("/")
def index():
    return render_template("index.html")


# ----------------- Book Appointment -----------------
@app.route("/book", methods=["GET", "POST"])
def book():
    if request.method == "POST":
        name = request.form["name"]
        mobile = request.form["mobile"]
        date = request.form["date"]
        time = request.form["time"]

        ap = Appointment(
            patient_name=name,
            mobile=mobile,
            date=date,
            time=time,
            status="Pending"
        )
        db.session.add(ap)
        db.session.commit()

        return redirect(url_for("index"))

    return render_template("book.html")


# ----------------- Doctor Login -----------------
@app.route("/doctor", methods=["GET", "POST"])
def doctor_login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        if user == "doctor" and pwd == "1234":
            session["doctor"] = user
            return redirect(url_for("doctor_dashboard"))
        else:
            return "Invalid Credentials"

    return render_template("doctor_login.html")


# ----------------- Doctor Dashboard -----------------
@app.route("/dashboard")
def doctor_dashboard():
    if "doctor" not in session:
        return redirect(url_for("doctor_login"))

    appointments = Appointment.query.all()
    return render_template("doctor_dashboard.html", appointments=appointments)


# ----------------- Approve / Reject -----------------
@app.route("/update/<int:aid>/<action>")
def update(aid, action):
    ap = Appointment.query.get_or_404(aid)

    if action == "approve":
        ap.status = "Approved"
    elif action == "reject":
        ap.status = "Rejected"

    db.session.commit()
    return redirect(url_for("doctor_dashboard"))


# ----------------- Logout -----------------
@app.route("/logout")
def logout():
    session.pop("doctor", None)
    return redirect(url_for("doctor_login"))


# ----------------- Scheduler (Optional) -----------------
def send_reminders():
    print("Reminder system running...")


scheduler = BackgroundScheduler()
scheduler.add_job(send_reminders, 'interval', minutes=1)
scheduler.start()


# ----------------- Run -----------------
if __name__ == "__main__":
    app.run(debug=True)
