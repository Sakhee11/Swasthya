


from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
print(api_key)

from flask import Flask, render_template, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "SwasthyaAI_secret"

# ---------------- USERS ----------------
users = {}

# ---------------- GLOBAL DATA ----------------
data = {
    "bmi": "Not Calculated",
    "deficiency": "Not Checked",
    "thyroid": "Not Checked"
}

# ---------------- TEXT (for UI) ----------------
def get_text():
    return {
        "title": "Welcome to Swasthya AI",
        "subtitle": "Your Smart Healthcare Assistant",
        "open_dashboard": "Open Dashboard",

        "bmi": "BMI Analyzer",
        "bmi_desc": "Check body health instantly",

        "report": "Report Analyzer",
        "report_desc": "Understand medical reports easily",

        "pregnancy": "Pregnancy Care",
        "pregnancy_desc": "Food & exercise guidance",

        "thyroid": "Thyroid Predictor",
        "thyroid_desc": "Early risk detection",

        "symptom": "Symptom Checker",
        "symptom_desc": "AI-based health suggestion",

        "diet": "Diet Plan",
        "diet_desc": "Personalized meal",

        "chatbot": "AI Chatbot",
        "chatbot_desc": "Ask health-related questions"
    }

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("index.html", t=get_text())

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users and users[username] == password:
            session['user'] = username
            return redirect('/summary')
        else:
            return "Invalid Credentials"

    return render_template("login.html")

# ---------------- SIGNUP ----------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        users[username] = password
        return redirect('/login')

    return render_template("signup.html")

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

# ---------------- SUMMARY ----------------
@app.route('/summary')
def summary():
    if 'user' not in session:
        return redirect('/login')

    score = 100
    if data["bmi"] == "Overweight":
        score -= 10
    if data["thyroid"] == "High Risk":
        score -= 20

    return render_template("summary.html", data=data, score=score)

# ---------------- BMI ----------------
import pandas as pd
df=pd.read_csv("data/BMI.csv")

@app.route('/bmi', methods=['GET', 'POST'])
def bmi():
    result = None

    if request.method == 'POST':
        height = float(request.form['height'])
        weight = float(request.form['weight'])

        bmi_val = weight / (height ** 2)

        if bmi_val < 18.5:
            status = "Underweight"
        elif bmi_val < 25:
            status = "Normal"
        else:
            status = "Overweight"

        data["bmi"] = status
        result = f"Your BMI is {round(bmi_val, 2)} ({status})"

    return render_template("bmi.html", result=result)

from diet_model import get_diet_plan



    

@app.route('/pregnancy', methods=['GET', 'POST'])
def pregnancy():
    tips = []
    message = ""

    if request.method == 'POST':
        stage = request.form.get('stage')

        if stage == "1":
            message = "First Trimester Care"
            tips = [
                "Focus on folic acid-rich foods like spinach",
                "Avoid alcohol and caffeine",
                "Take enough rest"
            ]

        elif stage == "2":
            message = "Second Trimester Care"
            tips = [
                "Include milk, eggs, and protein",
                "Practice light yoga",
                "Monitor weight gain"
            ]

        elif stage == "3":
            message = "Third Trimester Care"
            tips = [
                "Prepare hospital essentials",
                "Practice breathing exercises",
                "Consult doctor frequently"
            ]

    return render_template("pregnancy.html", tips=tips, message=message)

@app.route('/report', methods=['GET', 'POST'])
def report():
    messages = []

    if request.method == 'POST':
        iron = float(request.form['iron'])
        vitd = float(request.form['vitd'])
        hb = float(request.form['hb'])

        # -------- ANALYSIS --------
        if iron < 50:
            messages.append("⚠ Low Iron: Eat spinach, dates, jaggery")
        else:
            messages.append("✅ Iron level is normal")

        if vitd < 20:
            messages.append("⚠ Low Vitamin D: Take sunlight and dairy products")
        else:
            messages.append("✅ Vitamin D is normal")

        if hb < 12:
            messages.append("⚠ Low Hemoglobin: Increase iron-rich food")
        else:
            messages.append("✅ Hemoglobin is normal")

    return render_template("report.html", messages=messages)
# ---------------- SYMPTOMS ----------------
@app.route('/symptoms', methods=['GET', 'POST'])
def symptoms():
    result = None
    advice = []

    if request.method == "POST":
        selected = request.form.getlist("symptoms")

        if "fatigue" in selected and "pale" in selected:
            result = "Possible Anemia"
            advice.append("Eat iron-rich foods")

        elif "weight_gain" in selected:
            result = "Possible Thyroid Issue"
            advice.append("Check thyroid levels")

        else:
            result = "No major risk detected"
            advice.append("Maintain healthy lifestyle")

    return render_template("symptoms.html", result=result, advice=advice)


@app.route('/thyroid', methods=['GET', 'POST'])
def thyroid():
    result = None
    risk_level = None
    advice = []

    if request.method == 'POST':
        age = int(request.form['age'])
        tsh = float(request.form['tsh'])
        t3 = float(request.form['t3'])
        t4 = float(request.form['t4'])

        # ---------------- LOGIC ----------------

        if tsh > 4.5 and t4 < 0.8:
            risk_level = "High Risk (Hypothyroidism)"
            advice = [
                "Consult endocrinologist",
                "Avoid iodine deficiency",
                "Take proper medication if prescribed"
            ]

        elif tsh < 0.4 and t3 > 2.0:
            risk_level = "High Risk (Hyperthyroidism)"
            advice = [
                "Reduce stress",
                "Avoid excess caffeine",
                "Regular thyroid checkups needed"
            ]

        else:
            risk_level = "Normal"
            advice = [
                "Maintain balanced diet",
                "Exercise regularly",
                "Continue routine checkups"
            ]

        result = f"Thyroid Status: {risk_level}"

    return render_template("thyroid.html", result=result, advice=advice)


# ---------------- DIET ----------------
@app.route('/diet', methods=['GET', 'POST']) # Must allow both
def diet():
    category = None
    plan = None
    
    if request.method == 'POST':
        # This code ONLY runs when the button is clicked
        bmi_value = float(request.form.get('bmi', 0))
        category, plan = get_diet_plan(bmi_value)
        
    return render_template("diet.html", bmi=category, plan=plan)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)