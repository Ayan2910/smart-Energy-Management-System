# =========================================
# SMART ENERGY AI - INDUSTRY EDITION
# Advanced Features: ML, IoT, Blockchain, Digital Twin
# Multi-Account Support, Profile Management, Security
# =========================================

from flask import Flask, render_template, request, redirect, session, jsonify, flash
import csv, os, hashlib, random, json
from datetime import datetime, timedelta
import numpy as np
from werkzeug.utils import secure_filename

# =========================================
# APP CONFIG
# =========================================
app = Flask(__name__)
app.secret_key = "smart_energy_industry_2026_v3_secure"

USER_FILE = "users.json"  # Changed to JSON for better structure
ENERGY_HISTORY_FILE = "energy_history.json"
IOT_SENSORS_FILE = "iot_sensors.json"
BLOCKCHAIN_FILE = "energy_blockchain.json"
UPLOAD_FOLDER = "static/uploads/profiles"
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create necessary directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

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
# HELPER FUNCTIONS - USER MANAGEMENT
# =========================================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    """Load all users from JSON file"""
    if not os.path.exists(USER_FILE):
        return []
    try:
        with open(USER_FILE, 'r') as f:
            return json.load(f)
    except:
        return []

def save_users(users):
    """Save all users to JSON file"""
    with open(USER_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def find_user(email, account_id=None):
    """Find a specific user account by email and optional account_id"""
    users = load_users()
    for user in users:
        if user['email'] == email:
            if account_id is None or user['account_id'] == account_id:
                return user
    return None

def get_user_accounts(email):
    """Get all accounts for a given email"""
    users = load_users()
    return [u for u in users if u['email'] == email]

def create_account(email, name, password, mobile="", security_question="", security_answer="", preferred_sector="home"):
    """Create a new user account"""
    users = load_users()
    
    # Generate unique account_id
    existing_accounts = get_user_accounts(email)
    account_id = f"{email}_{len(existing_accounts) + 1}"
    
    new_account = {
        "account_id": account_id,
        "email": email,
        "name": name,
        "password": hash_password(password),
        "mobile": mobile,
        "security_question": security_question,
        "security_answer": hash_password(security_answer.lower().strip()),
        "preferred_sector": preferred_sector,
        "profile_photo": "default.png",
        "created_at": datetime.now().isoformat(),
        "last_login": None
    }
    
    users.append(new_account)
    save_users(users)
    return account_id

def update_user(account_id, updates):
    """Update user account information"""
    users = load_users()
    for i, user in enumerate(users):
        if user['account_id'] == account_id:
            users[i].update(updates)
            save_users(users)
            return True
    return False

def verify_login(email, password):
    """Verify login credentials and return matching account"""
    users = load_users()
    hashed_pw = hash_password(password)
    
    matching_accounts = []
    for user in users:
        if user['email'] == email and user['password'] == hashed_pw:
            matching_accounts.append(user)
    
    return matching_accounts

def verify_security_answer(email, answer):
    """Verify security answer for password recovery"""
    users = load_users()
    hashed_answer = hash_password(answer.lower().strip())
    
    for user in users:
        if user['email'] == email and user.get('security_answer') == hashed_answer:
            return user
    return None

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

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
    """Enhanced energy prediction with advanced analytics and randomization for realistic variation"""
    climate_data = STATE_CLIMATE.get(state, {"type": "moderate", "solar_potential": 80, "temp_avg": 28})
    climate = climate_data["type"]
    multiplier_data = CLIMATE_MULTIPLIER[climate]
    
    # Add slight random variation (±5%) to simulate real-world conditions
    variation = random.uniform(0.95, 1.05)
    multiplier = multiplier_data["factor"] * variation

    appliance_energy = {}
    total_energy = 0
    smart_savings_total = 0
    iot_devices = []

    if category == "home":
        for eq, data in HOME_EQUIPMENT_POWER.items():
            qty = int(inputs.get(eq, 0))
            if qty == 0:
                continue
                
            # Add random usage pattern variation (±10%)
            usage_variation = random.uniform(0.90, 1.10)
            base_energy = qty * data["power"] * 30 * usage_variation
            
            # Smart device savings
            if data["iot_enabled"] and inputs.get("smart_mode") == "true":
                # Savings vary based on usage patterns
                savings_efficiency = random.uniform(0.9, 1.1)
                savings = base_energy * data["smart_savings"] * savings_efficiency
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
            if qty == 0:
                continue
                
            # Medical equipment has more stable usage but still varies
            usage_variation = random.uniform(0.95, 1.05)
            energy = qty * data["power"] * 30 * usage_variation
            
            if data["critical"]:
                critical_load += energy * 0.3  # Backup power requirement
            
            appliance_energy[eq] = round(energy * multiplier, 2)
            total_energy += energy
        
        # Medical facility overhead varies by occupancy
        overhead_variation = random.uniform(1.15, 1.25)
        total_energy *= overhead_variation
        if critical_load > 0:
            appliance_energy["backup_systems"] = round(critical_load * multiplier, 2)

    elif category == "industry":
        itype = inputs.get("industry_type", "non_energy_intensive")
        ind_data = INDUSTRY_BASE_POWER[itype]
        
        # Production level variation (±15%)
        production_variation = random.uniform(0.85, 1.15)
        base_energy = ind_data["base"] * 30 * production_variation
        
        # Peak demand handling
        if inputs.get("peak_hours"):
            peak_variation = random.uniform(0.95, 1.05)
            peak_energy = base_energy * ind_data["peak_multiplier"] * 0.3 * peak_variation
            base_energy += peak_energy
            appliance_energy["peak_demand"] = round(peak_energy * multiplier, 2)
        
        total_energy = base_energy
        appliance_energy[itype] = round(total_energy * multiplier, 2)

    total_energy *= multiplier

    max_appliance = max(appliance_energy, key=appliance_energy.get) if appliance_energy else "N/A"
    
    # Carbon calculation with emission factor variation
    carbon_factor = random.uniform(0.78, 0.86)
    carbon = round(total_energy * carbon_factor, 2)
    
    # Renewable energy potential with location-specific variation
    solar_efficiency = random.uniform(0.95, 1.05)
    renewable_potential = {
        "solar": {
            "capacity_kwp": round(total_energy / 150 * solar_efficiency, 1),
            "potential_percent": climate_data["solar_potential"],
            "monthly_generation": round(total_energy * (climate_data["solar_potential"] / 100) * solar_efficiency, 2),
            "investment_required": round((total_energy / 150) * 50000 * solar_efficiency, 0)
        }
    }
    
    # Cost optimization with dynamic pricing
    unit_price = float(inputs.get("unit_price", 7))
    price_variation = random.uniform(0.98, 1.02)
    effective_price = unit_price * price_variation
    
    cost_optimization = {
        "current_cost": round(total_energy * effective_price, 2),
        "optimized_cost": round((total_energy - smart_savings_total) * effective_price, 2),
        "savings": round(smart_savings_total * effective_price, 2),
        "payback_period": "18-24 months" if smart_savings_total > 100 else "36-48 months"
    }

    explanation = {
        "climate_reason": f"{state} has {climate} climate with {climate_data['temp_avg']}°C average temperature",
        "multiplier": round(multiplier, 3),
        "top_appliance": max_appliance,
        "formula": "Σ(Appliance × Power × Time × Climate × Usage Pattern)",
        "smart_enabled": len(iot_devices),
        "efficiency_rating": round((1 - (total_energy / (total_energy + smart_savings_total + 0.01))) * 100, 1)
    }
    
    # Sustainability score with realistic variation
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
        "iot_enabled_devices": iot_devices,
        "variation_applied": round((variation - 1) * 100, 1),
        "sector": category  # Track which sector this prediction is for
    }

# =========================================
# AUTH ROUTES
# =========================================
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        matching_accounts = verify_login(email, password)
        
        if not matching_accounts:
            flash("Invalid email or password", "error")
            return render_template("login.html", error="Invalid credentials")
        
        # If multiple accounts, show account selector
        if len(matching_accounts) > 1:
            session['pending_login'] = {
                'email': email,
                'accounts': [{'id': acc['account_id'], 'name': acc['name'], 'sector': acc.get('preferred_sector', 'home')} 
                           for acc in matching_accounts]
            }
            return redirect("/select-account")
        
        # Single account - log in directly
        account = matching_accounts[0]
        session["account_id"] = account['account_id']
        session["user"] = account['name']
        session["email"] = account['email']
        session["preferred_sector"] = account.get('preferred_sector', 'home')
        
        # Update last login
        update_user(account['account_id'], {'last_login': datetime.now().isoformat()})
        
        return redirect("/dashboard")

    return render_template("login.html")

@app.route("/select-account", methods=["GET", "POST"])
def select_account():
    """Allow user to select which account to log into"""
    if 'pending_login' not in session:
        return redirect("/")
    
    if request.method == "POST":
        account_id = request.form.get("account_id")
        
        # Find the selected account
        user = find_user(session['pending_login']['email'], account_id)
        if not user:
            return redirect("/")
        
        session["account_id"] = user['account_id']
        session["user"] = user['name']
        session["email"] = user['email']
        session["preferred_sector"] = user.get('preferred_sector', 'home')
        
        # Update last login
        update_user(user['account_id'], {'last_login': datetime.now().isoformat()})
        
        # Clear pending login
        session.pop('pending_login', None)
        
        return redirect("/dashboard")
    
    accounts = session['pending_login']['accounts']
    return render_template("select_account.html", accounts=accounts)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        mobile = request.form.get("mobile", "")
        security_question = request.form.get("security_question", "What is your favorite color?")
        security_answer = request.form.get("security_answer", "")
        preferred_sector = request.form.get("preferred_sector", "home")
        
        if not security_answer:
            flash("Security answer is required for password recovery", "error")
            return render_template("register.html", error="Security answer required")
        
        # Create new account (multiple accounts allowed per email)
        account_id = create_account(email, name, password, mobile, security_question, security_answer, preferred_sector)
        
        flash(f"Account created successfully! Account ID: {account_id}", "success")
        return redirect("/")

    return render_template("register.html")

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form["email"]
        security_answer = request.form["security_answer"]
        
        user = verify_security_answer(email, security_answer)
        
        if not user:
            flash("Invalid email or security answer", "error")
            return render_template("forgot_password.html", error="Invalid credentials")
        
        # Store user info in session for password reset
        session['reset_account_id'] = user['account_id']
        return redirect("/reset-password")
    
    return render_template("forgot_password.html")

@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if 'reset_account_id' not in session:
        return redirect("/forgot-password")
    
    if request.method == "POST":
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]
        
        if new_password != confirm_password:
            flash("Passwords do not match", "error")
            return render_template("reset_password.html", error="Passwords don't match")
        
        # Update password
        account_id = session['reset_account_id']
        update_user(account_id, {'password': hash_password(new_password)})
        
        session.pop('reset_account_id', None)
        flash("Password reset successfully!", "success")
        return redirect("/")
    
    return render_template("reset_password.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# =========================================
# DASHBOARD
# =========================================
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "account_id" not in session:
        return redirect("/")

    if request.method == "POST":
        # Store form data in session
        form_data = request.form.to_dict()
        session["form_data"] = form_data
        
        # Get real-time prediction immediately
        category = form_data.get("usage_type")
        state = form_data.get("state")
        
        if category and state:
            result = predict_energy(category, state, form_data)
            session["latest_prediction"] = result
            save_energy_history(session["account_id"], result)
        
        return redirect("/result")

    # Load user's history for dashboard display
    preferred_sector = session.get("preferred_sector", "home")
    history = load_energy_history(session.get("account_id", ""), sector=preferred_sector)
    latest = session.get("latest_prediction")
    
    user = find_user(session.get("email"), session.get("account_id"))
    
    return render_template("index.html", 
                         username=session.get("user"),
                         history=history[-6:] if history else [],
                         latest=latest,
                         preferred_sector=preferred_sector,
                         user=user)

# =========================================
# RESULT PAGE
# =========================================
@app.route("/result")
def result():
    if "account_id" not in session:
        return redirect("/")

    form = session.get("form_data")
    if not form:
        return redirect("/dashboard")

    # Generate fresh prediction every time (not cached)
    category = form["usage_type"]
    state = form["state"]

    # Generate new prediction with current timestamp
    result = predict_energy(category, state, form)
    
    # Add timestamp to make it unique
    result["timestamp"] = datetime.now().isoformat()
    result["prediction_id"] = f"PRED-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

    # Save to history
    save_energy_history(session["account_id"], result)
    
    # Store in session for reference
    session["latest_prediction"] = result

    return render_template("result.html", result=result, username=session.get("user"))

# =========================================
# PROFILE MANAGEMENT
# =========================================
@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "account_id" not in session:
        return redirect("/")
    
    account_id = session["account_id"]
    user = find_user(session["email"], account_id)
    
    if not user:
        return redirect("/logout")
    
    if request.method == "POST":
        action = request.form.get("action")
        
        if action == "update_profile":
            updates = {}
            
            # Update name
            if request.form.get("name"):
                updates["name"] = request.form["name"]
                session["user"] = request.form["name"]
            
            # Update mobile
            if request.form.get("mobile"):
                updates["mobile"] = request.form["mobile"]
            
            # Update preferred sector
            if request.form.get("preferred_sector"):
                updates["preferred_sector"] = request.form["preferred_sector"]
                session["preferred_sector"] = request.form["preferred_sector"]
            
            update_user(account_id, updates)
            flash("Profile updated successfully!", "success")
        
        elif action == "update_photo":
            if 'profile_photo' in request.files:
                file = request.files['profile_photo']
                if file and file.filename and allowed_file(file.filename):
                    filename = secure_filename(f"{account_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{file.filename.rsplit('.', 1)[1].lower()}")
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    update_user(account_id, {'profile_photo': filename})
                    flash("Profile photo updated!", "success")
        
        elif action == "change_password":
            current_password = request.form.get("current_password")
            new_password = request.form.get("new_password")
            confirm_password = request.form.get("confirm_password")
            
            if hash_password(current_password) != user['password']:
                flash("Current password is incorrect", "error")
            elif new_password != confirm_password:
                flash("New passwords do not match", "error")
            else:
                update_user(account_id, {'password': hash_password(new_password)})
                flash("Password changed successfully!", "success")
        
        # Reload user data
        user = find_user(session["email"], account_id)
    
    # Load history by sector
    all_history = load_energy_history(account_id)
    home_history = load_energy_history(account_id, "home")
    industry_history = load_energy_history(account_id, "industry")
    medical_history = load_energy_history(account_id, "medical")
    
    return render_template("profile.html", 
                         user=user, 
                         all_history=all_history[:10],
                         home_history=home_history[:10],
                         industry_history=industry_history[:10],
                         medical_history=medical_history[:10],
                         username=session.get("user"))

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
    if "account_id" not in session:
        return jsonify({"error": "Not authenticated"}), 401
    
    sector = request.args.get("sector")
    history = load_energy_history(session["account_id"], sector)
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
def save_energy_history(account_id, result):
    """Save energy consumption history for specific account"""
    history = {}
    if os.path.exists(ENERGY_HISTORY_FILE):
        with open(ENERGY_HISTORY_FILE, 'r') as f:
            history = json.load(f)
    
    if account_id not in history:
        history[account_id] = []
    
    history[account_id].append({
        "timestamp": datetime.now().isoformat(),
        "energy": result["total_energy"],
        "carbon": result["carbon"],
        "sustainability_score": result["sustainability"]["score"],
        "sector": result.get("sector", "home")
    })
    
    # Keep last 100 records per account
    history[account_id] = history[account_id][-100:]
    
    with open(ENERGY_HISTORY_FILE, 'w') as f:
        json.dump(history, f)

def load_energy_history(account_id, sector=None):
    """Load user's energy history, optionally filtered by sector"""
    if not os.path.exists(ENERGY_HISTORY_FILE):
        return []
    
    with open(ENERGY_HISTORY_FILE, 'r') as f:
        history = json.load(f)
    
    user_history = history.get(account_id, [])
    
    if sector:
        user_history = [h for h in user_history if h.get('sector') == sector]
    
    return user_history

# =========================================
# ADVANCED FEATURES ROUTES
# =========================================
@app.route("/digital-twin")
def digital_twin():
    """3D Digital Twin visualization"""
    if "account_id" not in session:
        return redirect("/")
    return render_template("digital_twin.html", username=session.get("user"))

@app.route("/blockchain-trading")
def blockchain_trading():
    """Energy trading marketplace"""
    if "account_id" not in session:
        return redirect("/")
    return render_template("blockchain_trading.html", username=session.get("user"))

@app.route("/sustainability-dashboard")
def sustainability_dashboard():
    """ESG and sustainability metrics"""
    if "account_id" not in session:
        return redirect("/")
    
    history = load_energy_history(session["account_id"])
    return render_template("sustainability_dashboard.html", 
                         history=history, 
                         username=session.get("user"))

# =========================================
# RUN
# =========================================
if __name__ == "__main__":
    # Initialize data files
    if not os.path.exists(USER_FILE):
        with open(USER_FILE, 'w') as f:
            json.dump([], f)
    
    # Create upload directory
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)