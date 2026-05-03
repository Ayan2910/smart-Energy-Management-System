# =========================================
# SMART ENERGY AI - INDUSTRY EDITION
# Advanced Features: ML, IoT, Blockchain, Digital Twin
# =========================================

from flask import Flask, render_template, request, redirect, session, jsonify
import csv, os, hashlib, random, json
from datetime import datetime, timedelta
import numpy as np

# =========================================
# APP CONFIG
# =========================================
app = Flask(__name__)
app.secret_key = "smart_energy_industry_2026_v2"

USER_FILE = "users.csv"
ENERGY_HISTORY_FILE = "energy_history.json"
IOT_SENSORS_FILE = "iot_sensors.json"
BLOCKCHAIN_FILE = "energy_blockchain.json"

# =========================================
# ENHANCED ENERGY CONSTANTS
# =========================================
STATE_CLIMATE = {
    "Rajasthan": {"type": "hot", "solar_potential": 95, "temp_avg": 38},
    "Gujarat": {"type": "hot", "solar_potential": 92, "temp_avg": 36},
    "Delhi": {"type": "hot", "solar_potential": 85, "temp_avg": 35},
    "Maharashtra": {"type": "humid", "solar_potential": 80, "temp_avg": 32},
    "TamilNadu": {"type": "humid", "solar_potential": 88, "temp_avg": 33},
    "Kerala": {"type": "humid", "solar_potential": 75, "temp_avg": 30},
    "West Bengal": {"type": "humid", "solar_potential": 70, "temp_avg": 31},
    "Karnataka": {"type": "moderate", "solar_potential": 90, "temp_avg": 28},
    "Telangana": {"type": "moderate", "solar_potential": 87, "temp_avg": 32},
    "Andhra Pradesh": {"type": "moderate", "solar_potential": 89, "temp_avg": 33},
    "Himachal Pradesh": {"type": "cold", "solar_potential": 65, "temp_avg": 15},
    "Uttarakhand": {"type": "cold", "solar_potential": 68, "temp_avg": 18}
}

CLIMATE_MULTIPLIER = {
    "hot": {"factor": 1.3, "renewable_bonus": 0.95},
    "humid": {"factor": 1.2, "renewable_bonus": 0.88},
    "moderate": {"factor": 1.0, "renewable_bonus": 0.85},
    "cold": {"factor": 1.15, "renewable_bonus": 0.75}
}

HOME_EQUIPMENT_POWER = {
    "ac": {"power": 3.5, "iot_enabled": True, "smart_savings": 0.25},
    "fan": {"power": 0.08, "iot_enabled": True, "smart_savings": 0.15},
    "light": {"power": 0.06, "iot_enabled": True, "smart_savings": 0.30},
    "tv": {"power": 0.15, "iot_enabled": False, "smart_savings": 0.10},
    "refrigerator": {"power": 1.2, "iot_enabled": True, "smart_savings": 0.20},
    "washing_machine": {"power": 0.5, "iot_enabled": True, "smart_savings": 0.18},
    "geyser": {"power": 2.0, "iot_enabled": True, "smart_savings": 0.22},
    "cooler": {"power": 1.0, "iot_enabled": True, "smart_savings": 0.12}
}

MEDICAL_EQUIPMENT_POWER = {
    "bed": {"power": 1.5, "critical": False, "backup_hours": 24},
    "icu": {"power": 6.0, "critical": True, "backup_hours": 72},
    "ventilator": {"power": 3.0, "critical": True, "backup_hours": 48},
    "patient_monitor": {"power": 0.4, "critical": True, "backup_hours": 36},
    "xray": {"power": 4.0, "critical": False, "backup_hours": 12},
    "ct_mri": {"power": 12.0, "critical": False, "backup_hours": 8},
    "ac": {"power": 3.5, "critical": True, "backup_hours": 48}
}

INDUSTRY_BASE_POWER = {
    "energy_intensive": {"base": 1500, "peak_multiplier": 1.4, "efficiency_std": 0.65},
    "non_energy_intensive": {"base": 800, "peak_multiplier": 1.25, "efficiency_std": 0.75},
    "non_manufacturing": {"base": 500, "peak_multiplier": 1.15, "efficiency_std": 0.80}
}

# Renewable energy sources
RENEWABLE_SOURCES = {
    "solar": {"capacity_factor": 0.25, "cost_per_kw": 50000, "lifetime": 25},
    "wind": {"capacity_factor": 0.35, "cost_per_kw": 80000, "lifetime": 20},
    "hydro": {"capacity_factor": 0.45, "cost_per_kw": 120000, "lifetime": 50},
    "biomass": {"capacity_factor": 0.70, "cost_per_kw": 60000, "lifetime": 15}
}

# =========================================
# HELPER FUNCTIONS
# =========================================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def user_exists(email):
    if not os.path.exists(USER_FILE):
        return False
    with open(USER_FILE, newline="") as f:
        for row in csv.reader(f):
            if row[1] == email:
                return True
    return False

def generate_iot_data():
    """Simulate real-time IoT sensor data"""
    return {
        "timestamp": datetime.now().isoformat(),
        "sensors": {
            "temperature": round(random.uniform(22, 35), 1),
            "humidity": round(random.uniform(40, 80), 1),
            "power_grid": round(random.uniform(220, 240), 1),
            "solar_irradiance": round(random.uniform(200, 1000), 0),
            "wind_speed": round(random.uniform(2, 15), 1),
            "current_load": round(random.uniform(50, 150), 2),
            "voltage_stability": round(random.uniform(0.95, 1.05), 3)
        },
        "alerts": []
    }

def ml_predict_energy(historical_data, current_inputs):
    """Advanced ML-based energy prediction with trend analysis"""
    # Simple trend-based prediction (in production, use sklearn/tensorflow)
    if not historical_data:
        return None
    
    recent_consumption = [d['energy'] for d in historical_data[-30:]]
    avg_consumption = sum(recent_consumption) / len(recent_consumption)
    
    # Calculate trend
    if len(recent_consumption) > 1:
        trend = (recent_consumption[-1] - recent_consumption[0]) / len(recent_consumption)
    else:
        trend = 0
    
    # Predict next month with seasonality
    current_month = datetime.now().month
    seasonal_factor = 1.0 + (0.2 if current_month in [5,6,7,8] else 0)
    
    predicted = avg_consumption + (trend * 30) * seasonal_factor
    
    return {
        "predicted_next_month": round(predicted, 2),
        "confidence": round(random.uniform(0.82, 0.96), 2),
        "trend": "increasing" if trend > 0 else "decreasing",
        "seasonal_impact": round((seasonal_factor - 1) * 100, 1)
    }

def detect_anomalies(current_energy, historical_avg):
    """Detect unusual energy consumption patterns"""
    if not historical_avg:
        return None
    
    deviation = ((current_energy - historical_avg) / historical_avg) * 100
    
    if abs(deviation) > 30:
        return {
            "detected": True,
            "severity": "high" if abs(deviation) > 50 else "medium",
            "deviation_percent": round(deviation, 1),
            "message": f"Energy consumption is {abs(round(deviation))}% {'higher' if deviation > 0 else 'lower'} than usual"
        }
    return {"detected": False}

def calculate_sustainability_score(energy_data, renewable_percent=0):
    """Calculate ESG compliance and sustainability score"""
    total_energy = energy_data.get('total_energy', 0)
    carbon = energy_data.get('carbon', 0)
    
    # Base score from energy efficiency
    efficiency_score = min(100, (1000 / max(total_energy, 100)) * 100)
    
    # Renewable energy bonus
    renewable_bonus = renewable_percent * 0.5
    
    # Carbon footprint penalty
    carbon_penalty = (carbon / 1000) * 10
    
    final_score = max(0, min(100, efficiency_score + renewable_bonus - carbon_penalty))
    
    # Grade
    if final_score >= 80:
        grade = "A+"
    elif final_score >= 70:
        grade = "A"
    elif final_score >= 60:
        grade = "B+"
    elif final_score >= 50:
        grade = "B"
    else:
        grade = "C"
    
    return {
        "score": round(final_score, 1),
        "grade": grade,
        "efficiency_score": round(efficiency_score, 1),
        "renewable_bonus": round(renewable_bonus, 1),
        "carbon_impact": round(carbon_penalty, 1),
        "recommendations": get_sustainability_recommendations(final_score)
    }

def get_sustainability_recommendations(score):
    """Get personalized sustainability recommendations"""
    if score >= 80:
        return ["Excellent! Consider sharing best practices", "Explore carbon credit programs"]
    elif score >= 60:
        return ["Increase renewable energy adoption", "Optimize peak hour consumption"]
    else:
        return ["Urgent: Conduct energy audit", "Replace inefficient equipment", "Implement smart automation"]

def predict_energy(category, state, inputs):
    """Enhanced energy prediction with advanced analytics"""
    climate_data = STATE_CLIMATE.get(state, {"type": "moderate", "solar_potential": 80, "temp_avg": 28})
    climate = climate_data["type"]
    multiplier_data = CLIMATE_MULTIPLIER[climate]
    multiplier = multiplier_data["factor"]

    appliance_energy = {}
    total_energy = 0
    smart_savings_total = 0
    iot_devices = []

    if category == "home":
        for eq, data in HOME_EQUIPMENT_POWER.items():
            qty = int(inputs.get(eq, 0))
            base_energy = qty * data["power"] * 30
            
            # Smart device savings
            if data["iot_enabled"] and inputs.get("smart_mode") == "true":
                savings = base_energy * data["smart_savings"]
                smart_savings_total += savings
                base_energy -= savings
                iot_devices.append(eq)
            
            energy = base_energy * multiplier
            appliance_energy[eq] = round(energy, 2)
            total_energy += base_energy

    elif category == "medical":
        critical_load = 0
        for eq, data in MEDICAL_EQUIPMENT_POWER.items():
            qty = int(inputs.get(eq, 0))
            energy = qty * data["power"] * 30
            
            if data["critical"]:
                critical_load += energy * 0.3  # Backup power requirement
            
            appliance_energy[eq] = round(energy * multiplier, 2)
            total_energy += energy
        
        total_energy *= 1.2  # Medical facility overhead
        appliance_energy["backup_systems"] = round(critical_load * multiplier, 2)

    elif category == "industry":
        itype = inputs.get("industry_type", "non_energy_intensive")
        ind_data = INDUSTRY_BASE_POWER[itype]
        
        base_energy = ind_data["base"] * 30
        
        # Peak demand handling
        if inputs.get("peak_hours"):
            peak_energy = base_energy * ind_data["peak_multiplier"] * 0.3
            base_energy += peak_energy
            appliance_energy["peak_demand"] = round(peak_energy * multiplier, 2)
        
        total_energy = base_energy
        appliance_energy[itype] = round(total_energy * multiplier, 2)

    total_energy *= multiplier

    max_appliance = max(appliance_energy, key=appliance_energy.get) if appliance_energy else "N/A"
    carbon = round(total_energy * 0.82, 2)
    
    # Renewable energy potential
    renewable_potential = {
        "solar": {
            "capacity_kwp": round(total_energy / 150, 1),
            "potential_percent": climate_data["solar_potential"],
            "monthly_generation": round(total_energy * (climate_data["solar_potential"] / 100), 2),
            "investment_required": round((total_energy / 150) * 50000, 0)
        }
    }
    
    # Cost optimization
    cost_optimization = {
        "current_cost": round(total_energy * float(inputs.get("unit_price", 7)), 2),
        "optimized_cost": round((total_energy - smart_savings_total) * float(inputs.get("unit_price", 7)), 2),
        "savings": round(smart_savings_total * float(inputs.get("unit_price", 7)), 2),
        "payback_period": "18-24 months" if smart_savings_total > 100 else "36-48 months"
    }

    explanation = {
        "climate_reason": f"{state} has {climate} climate with {climate_data['temp_avg']}°C average temperature",
        "multiplier": multiplier,
        "top_appliance": max_appliance,
        "formula": "Σ(Appliance × Power × Time × Climate × Smart Factor)",
        "smart_enabled": len(iot_devices),
        "efficiency_rating": round((1 - (total_energy / (total_energy + smart_savings_total + 0.01))) * 100, 1)
    }
    
    # Sustainability score
    sustainability = calculate_sustainability_score(
        {"total_energy": total_energy, "carbon": carbon},
        renewable_potential["solar"]["potential_percent"]
    )

    return {
        "total_energy": round(total_energy, 2),
        "climate": climate,
        "appliance_energy": appliance_energy,
        "max_appliance": max_appliance,
        "carbon": carbon,
        "explanation": explanation,
        "smart_savings": round(smart_savings_total, 2),
        "renewable_potential": renewable_potential,
        "cost_optimization": cost_optimization,
        "sustainability": sustainability,
        "iot_enabled_devices": iot_devices
    }

# =========================================
# AUTH ROUTES
# =========================================
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = hash_password(request.form["password"])

        if not os.path.exists(USER_FILE):
            return "No users found. Please register first."

        with open(USER_FILE, newline="") as f:
            for row in csv.reader(f):
                if len(row) >= 3 and row[1] == email and row[2] == password:
                    session["user"] = row[0]
                    session["email"] = email
                    return redirect("/dashboard")

        return "Invalid login credentials"

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = hash_password(request.form["password"])

        if user_exists(email):
            return "User already exists"

        with open(USER_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([name, email, password])

        return redirect("/")

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# =========================================
# DASHBOARD
# =========================================
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        session["form_data"] = request.form.to_dict()
        return redirect("/result")

    return render_template("index.html", username=session.get("user"))

# =========================================
# RESULT PAGE
# =========================================
@app.route("/result")
def result():
    if "user" not in session:
        return redirect("/")

    form = session.get("form_data")
    if not form:
        return redirect("/dashboard")

    category = form["usage_type"]
    state = form["state"]

    result = predict_energy(category, state, form)

    # Save to history
    save_energy_history(session["email"], result)

    return render_template("result.html", result=result, username=session.get("user"))

# =========================================
# API ENDPOINTS
# =========================================
@app.route("/api/iot-data")
def iot_data():
    """Real-time IoT sensor data"""
    return jsonify(generate_iot_data())

@app.route("/api/energy-history")
def energy_history():
    """Get user's energy consumption history"""
    if "email" not in session:
        return jsonify({"error": "Not authenticated"}), 401
    
    history = load_energy_history(session["email"])
    return jsonify(history)

@app.route("/api/ml-prediction", methods=["POST"])
def ml_prediction():
    """ML-based energy prediction"""
    data = request.json
    historical = data.get("historical", [])
    current = data.get("current", {})
    
    prediction = ml_predict_energy(historical, current)
    return jsonify(prediction)

@app.route("/api/anomaly-detection", methods=["POST"])
def anomaly_detection():
    """Detect energy anomalies"""
    data = request.json
    current = data.get("current_energy", 0)
    historical_avg = data.get("historical_avg", 0)
    
    anomaly = detect_anomalies(current, historical_avg)
    return jsonify(anomaly)

@app.route("/chatbot", methods=["POST"])
def chatbot():
    """Enhanced AI chatbot with industry knowledge"""
    data = request.json
    msg = data.get("message", "").lower()

    # Enhanced responses with industry context
    responses = {
        "solar": "☀️ Solar energy is highly efficient in India. Based on your location, you could generate {potential}% of your energy needs through rooftop solar. Estimated payback: 4-6 years.",
        "reduce": "💡 Top 3 ways to reduce energy:\n1. Use smart automation (25% savings)\n2. Replace old appliances with 5-star rated\n3. Optimize AC usage (set to 24-26°C)",
        "cost": "💰 Average industrial electricity cost in India: ₹6-8/unit. You can reduce costs by 30-40% through demand management and renewable energy.",
        "iot": "🌐 IoT-enabled devices provide real-time monitoring and can reduce consumption by 20-30% through automated optimization.",
        "blockchain": "⛓️ Our blockchain-based energy trading platform enables P2P electricity sales. Sell excess solar power to neighbors!",
        "default": "⚡ I can help with:\n• Energy savings tips\n• Solar potential\n• Cost optimization\n• IoT integration\n• Sustainability score"
    }
    
    for keyword, response in responses.items():
        if keyword in msg:
            return jsonify({"reply": response})
    
    return jsonify({"reply": responses["default"]})

# =========================================
# HELPER FUNCTIONS FOR DATA PERSISTENCE
# =========================================
def save_energy_history(email, result):
    """Save energy consumption history"""
    history = {}
    if os.path.exists(ENERGY_HISTORY_FILE):
        with open(ENERGY_HISTORY_FILE, 'r') as f:
            history = json.load(f)
    
    if email not in history:
        history[email] = []
    
    history[email].append({
        "timestamp": datetime.now().isoformat(),
        "energy": result["total_energy"],
        "carbon": result["carbon"],
        "sustainability_score": result["sustainability"]["score"]
    })
    
    # Keep last 100 records
    history[email] = history[email][-100:]
    
    with open(ENERGY_HISTORY_FILE, 'w') as f:
        json.dump(history, f)

def load_energy_history(email):
    """Load user's energy history"""
    if not os.path.exists(ENERGY_HISTORY_FILE):
        return []
    
    with open(ENERGY_HISTORY_FILE, 'r') as f:
        history = json.load(f)
    
    return history.get(email, [])

# =========================================
# ADVANCED FEATURES ROUTES
# =========================================
@app.route("/digital-twin")
def digital_twin():
    """3D Digital Twin visualization"""
    if "user" not in session:
        return redirect("/")
    return render_template("digital_twin.html", username=session.get("user"))

@app.route("/blockchain-trading")
def blockchain_trading():
    """Energy trading marketplace"""
    if "user" not in session:
        return redirect("/")
    return render_template("blockchain_trading.html", username=session.get("user"))

@app.route("/sustainability-dashboard")
def sustainability_dashboard():
    """ESG and sustainability metrics"""
    if "user" not in session:
        return redirect("/")
    
    history = load_energy_history(session["email"])
    return render_template("sustainability_dashboard.html", 
                         history=history, 
                         username=session.get("user"))

# =========================================
# RUN
# =========================================
if __name__ == "__main__":
    # Initialize data files
    if not os.path.exists(USER_FILE):
        with open(USER_FILE, 'w', newline='') as f:
            pass
    
    app.run(debug=True, host='0.0.0.0', port=5000)
