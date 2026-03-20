from flask import Flask, session, render_template, request, redirect, url_for, jsonify
from flask_session import Session
from config import DevelopmentConfig
from models import db, Parameter, GameRecord, MessageDay, MessageProbability, Reference
import os
import uuid
import random
from datetime import datetime

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

# Initialize extensions
db.init_app(app)
Session(app)


# Utility functions
def test_input(data):
    """Sanitize user input"""
    if data is None:
        return ""
    return str(data).strip()


def to_float(value, default=0.0):
    try:
        if value is None or (isinstance(value, str) and value.strip() == ""):
            return float(default)
        return float(str(value).strip())
    except (ValueError, TypeError):
        return float(default)


def to_int(value, default=0):
    try:
        if value is None or (isinstance(value, str) and value.strip() == ""):
            return int(default)
        return int(float(str(value).strip()))
    except (ValueError, TypeError):
        return int(default)


def generate_session_id():
    """Generate unique session ID"""
    return str(uuid.uuid4())[:8]


@app.before_request
def before_request():
    """Initialize session if needed"""
    session.permanent = True


# Routes
@app.route("/")
@app.route("/index.php")
def index():
    """Home page - initialize session"""
    session.clear()
    session["uid"] = str(uuid.uuid4())
    session["cid"] = generate_session_id()
    return render_template("index.html")


@app.route("/impress2.html")
def impress2():
    """Impress.js presentation page"""
    return render_template("impress2.html")


@app.route("/connect.php")
def connect():
    """Database connection endpoint"""
    if "uid" not in session or not session.get("uid"):
        return redirect(url_for("index2"))

    try:
        # Test database connection
        param = Parameter.query.first()
        session["connect"] = True
        cid = session.get("cid")
        return redirect(url_for("demographic", id=cid, connect="true"))
    except Exception as e:
        return f"<h1>OOPS!</h1><h3>Database connection failed: {str(e)}</h3><a href='{url_for('index2')}'>Please try again</a>"


@app.route("/consent.php", methods=["GET", "POST"])
def consent():
    """Consent form"""
    if "uid" not in session or not session.get("uid"):
        return render_template("error.html", message="Please go to home first")

    # Get age restriction from database
    try:
        param = Parameter.query.order_by(Parameter.scenario_id.desc()).first()
        if param:
            session["age_restriction"] = param.age_restriction
        else:
            session["age_restriction"] = 18
    except:
        session["age_restriction"] = 18

    if request.method == "POST":
        # Check if all consent questions answered
        cq1 = request.form.get("cq1", False)
        cq2 = request.form.get("cq2", False)
        cq3 = request.form.get("cq3", False)

        if not (cq2 and cq3):
            return render_template(
                "consent.html",
                age_restriction=session.get("age_restriction", 18),
                incomplete=True,
            )

        # User consented
        session["consent"] = "true"
        cid = session.get("cid")
        return redirect(url_for("demographic", id=cid, connect="true"))

    return render_template(
        "consent.html", age_restriction=session.get("age_restriction", 18)
    )


@app.route("/demographic.php", methods=["GET", "POST"])
def demographic():
    """Demographic information collection"""
    if "uid" not in session or session.get("consent") != "true":
        return render_template("error.html", message="Please go to consent form first")

    if request.method == "POST":
        # Validate required fields
        required_fields = {
            "age": "Age",
            "gender": "Gender",
            "ed": "Education",
            "major": "Major/Specialization",
            "occ": "Occupation",
            "email": "Email",
            "city": "City",
            "live": "Current residence",
            "livelong": "Duration at current residence",
            "dwell": "Dwelling type",
            "household": "Household size",
            "source": "Income source",
            "income": "Household income",
            "know": "Landslide knowledge",
            "inslp": "Insurance knowledge",
            "inspur": "Insurance purchase",
        }

        errors = []

        # Check required fields
        for field, label in required_fields.items():
            if not request.form.get(field):
                errors.append(f"{label} is required")

        # Conditional validation: liveno required if live='no'
        if request.form.get("live") == "no":
            liveno = request.form.get("liveno", "").strip()
            if not liveno or liveno == "fill-in":
                errors.append(
                    "Current residence city/town is required when not living in hometown"
                )

        # Conditional validation: dwellother required if dwell='Other'
        if request.form.get("dwell") == "Other":
            dwellother = request.form.get("dwellother", "").strip()
            if not dwellother or dwellother == "fill-in":
                errors.append(
                    'Dwelling type specification is required when selecting "Other"'
                )

        # Conditional validation: sourceother required if source='Other'
        if request.form.get("source") == "Other":
            sourceother = request.form.get("sourceother", "").strip()
            if not sourceother or sourceother == "fill-in":
                errors.append(
                    'Income source specification is required when selecting "Other"'
                )

        # Validate age
        try:
            age = int(request.form.get("age", 0))
            if age < 18 or age > 100:
                errors.append("Age must be between 18 and 100")
        except ValueError:
            errors.append("Age must be a valid number")

        # Validate email format
        email = request.form.get("email", "").strip()
        if email and "@" not in email:
            errors.append("Email address is invalid")

        # Return to form with errors if validation failed
        if errors:
            return render_template(
                "demographic.html",
                errors=errors,
                form_data=request.form,
                age_restriction=session.get("age_restriction", 18),
            )

        # Store demographic data in session
        session["age"] = request.form.get("age")
        session["gender"] = request.form.get("gender")
        session["education"] = request.form.get("ed")
        session["major"] = test_input(request.form.get("major"))
        session["occupation"] = test_input(request.form.get("occ"))
        session["email"] = test_input(request.form.get("email"))
        session["city"] = test_input(request.form.get("city"))
        session["live"] = request.form.get("live")
        session["liveno"] = test_input(request.form.get("liveno"))
        session["livelong"] = request.form.get("livelong")
        session["livereason"] = request.form.get("livereason", "NULL")
        session["livereasonother"] = test_input(request.form.get("livereasonother"))
        session["dwelling"] = request.form.get("dwell")
        session["dwellother"] = test_input(request.form.get("dwellother"))
        session["household"] = request.form.get("household")
        session["owner"] = request.form.get("owner", "NULL")
        session["ownerother"] = test_input(request.form.get("ownerother"))
        session["source"] = request.form.get("source")
        session["sourceother"] = test_input(request.form.get("sourceother"))
        session["income"] = request.form.get("income")
        session["landslide_knowledge"] = request.form.get("know")
        session["insurance_knowledge"] = request.form.get("inslp")
        session["insurance_purchase"] = request.form.get("inspur")

        return redirect(url_for("instruction", id=session.get("cid")))

    return render_template(
        "demographic.html", age_restriction=session.get("age_restriction", 18)
    )


@app.route("/instruction.php")
def instruction():
    """Game instructions"""
    if "uid" not in session or session.get("consent") != "true":
        return render_template(
            "error.html", message="Session destroyed! Please start over"
        )

    return render_template("instruction.html")


@app.route("/game.php")
def game():
    """Main game page"""
    if "uid" not in session:
        return render_template("error.html", message="Please go home first")

    # Temporarily bypass consent check for testing
    # if session.get('consent') != 'true':
    #     return render_template('error.html', message='Please complete consent first')

    # Initialize game variables if not set
    if "day" not in session:
        session["day"] = 1

    if "daily_income" not in session:
        session["daily_income"] = 8760

    if "money_ini" not in session:
        session["money_ini"] = 5000000

    if "cumulative_invest" not in session:
        session["cumulative_invest"] = 0

    if "final_money" not in session:
        session["final_money"] = 0

    if "income_unaffected_cumulative" not in session:
        session["income_unaffected_cumulative"] = 0

    # Spatial component of environmental probability is fixed
    if "p_spatial" not in session:
        session["p_spatial"] = 0.31

    if "p_property" not in session:
        session["p_property"] = 0.3

    if "p_fatality" not in session:
        session["p_fatality"] = 0.2

    if "p_injury" not in session:
        session["p_injury"] = 0.3

    if "return_mitigation" not in session:
        session["return_mitigation"] = 0.1

    if "weight_invest" not in session:
        session["weight_invest"] = 0.5

    if "wealth_property" not in session:
        session["wealth_property"] = 0.5

    if "injury_daily_inc_loss" not in session:
        session["injury_daily_inc_loss"] = 0.1

    if "fatality_daily_inc_loss" not in session:
        session["fatality_daily_inc_loss"] = 0.5

    if "day_initial_temporal" not in session:
        session["day_initial_temporal"] = 1

    if "time_span" not in session:
        session["time_span"] = 10

    if "p_landslide_array" not in session:
        session["p_landslide_array"] = {}

    if "income_not_invested" not in session:
        session["income_not_invested"] = {}

    if "d_f_inv" not in session:
        session["d_f_inv"] = 0.1  # Default damage factor for investment

    # Initialize environmental probability components:
    # p_temporal is drawn randomly between 0.23 and 0.67 for this day,
    # p_spatial is fixed at 0.31, and p_rain (P(E)) is their product.
    p_temporal = round(random.uniform(0.23, 0.67), 2)
    session["p_temporal"] = p_temporal
    p_spatial = session.get("p_spatial", 0.31)
    session["p_spatial"] = p_spatial
    session["p_rain"] = round(p_temporal * p_spatial, 2)

    session["process"] = False

    day = session.get("day")
    uid = session.get("uid")
    scenario_id = session.get("scenario_id", 1)

    # Get daily message
    try:
        day_alert = session.get("day")
        day_msg = MessageDay.query.filter_by(
            scenario_id=scenario_id, day=day_alert
        ).first()
        day_source = day_msg.image_source if day_msg else None
    except:
        day_source = None

    # Get probability-based messages
    try:
        prob_messages = MessageProbability.query.filter_by(
            scenario_id=scenario_id
        ).all()
    except:
        prob_messages = []

    # Calculate landslide probability for day 1
    if day == 1:
        p_landslide = (
            1 - session.get("return_mitigation", 0.1) * session.get("d_f_inv", 0.1)
        ) * session.get("weight_invest", 0.5) + session.get("p_rain", 0.3) * (
            1 - session.get("weight_invest", 0.5)
        )
        session["p_landslide_array"][0] = round(p_landslide, 2)
        session["p_landslide"] = session["p_landslide_array"][0]
        p_landslide_display = "-"
        p_invest_display = "-"
    else:
        p_landslide_display = round(session.get("p_landslide", 0), 2)
        p_invest_display = round(session.get("p_invest", 0), 2)
        print(
            f"Day {day}: p_landslide={session.get('p_landslide', 0)}, p_invest={session.get('p_invest', 0)}"
        )

    # Calculate income available for investment
    daily_income = session.get("daily_income", 8760)
    income_available = round(daily_income * 10) / 10

    # Aggregate game records once to compute NTM, total damage, wealth and chart arrays
    daychart = []
    final_money_array = []
    p_landslide_array_chart = []
    income_not_invested_array = []
    income_not_invested = 0
    total_damage = "-" if day == 1 else 0
    final_money = (
        session.get("money_ini", 5000000)
        if day == 1
        else round(session.get("final_money", 0), 1)
    )

    try:
        game_records = (
            GameRecord.query.filter(GameRecord.uid == uid, GameRecord.day >= 1)
            .order_by(GameRecord.day)
            .all()
        )

        ntm_total = 0
        td = 0
        for record in game_records:
            daychart.append(record.day)
            final_money_array.append(round(record.final_money or 0, 1))
            p_landslide_array_chart.append(round(record.p_landslide or 0, 2))
            ntm = (
                (record.daily_income or 0)
                - (record.invest or 0)
                - (record.hinsur or 0)
                - (record.linsur or 0)
                - (record.pinsur or 0)
            )
            if len(income_not_invested_array) == 0:
                income_not_invested_array.append(round(ntm, 1))
            else:
                income_not_invested_array.append(
                    round(income_not_invested_array[-1] + ntm, 1)
                )
            ntm_total += ntm
            td += record.damage or 0

        if day == 1:
            income_not_invested = 0
            total_damage = "-"
            final_money = session.get("money_ini", 5000000)
            session["final_money"] = final_money
        else:
            income_not_invested = round(ntm_total, 1)
            total_damage = round(td + 8760 - daily_income, 1)
            final_money = round(session.get("final_money", 0), 1)
    except Exception as e:
        # Fallback defaults if DB read fails
        daychart = list(range(1, day + 1))
        final_money_array = [session.get("money_ini", 5000000)] * len(daychart)
        p_landslide_array_chart = [0.0] * len(daychart)
        income_not_invested_array = [0.0] * len(daychart)
        if day == 1:
            income_not_invested = 0
            total_damage = "-"
            final_money = session.get("money_ini", 5000000)
        else:
            income_not_invested = 0
            total_damage = 0
            final_money = round(session.get("final_money", 0), 1)

    return render_template(
        "game.html",
        day=day,
        income=income_available,
        income_not_invested=income_not_invested,  # scalar value for current day
        property_wealth=round(session.get("money_ini", 5000000), 1),
        total_damage=total_damage,
        total_wealth=final_money,
        p_i=p_invest_display,
        p_e=round(session.get("p_rain", 0.3), 2),
        weight=session.get("weight_invest", 0.5),
        total_probability=p_landslide_display,
        days=daychart,
        probabilities=p_landslide_array_chart,
        income_not_invested_history=income_not_invested_array,  # array for chart
        property_wealth_history=final_money_array,
    )


@app.route("/process.php", methods=["POST"])
def process():
    """Process game decision and calculate outcomes"""
    if "uid" not in session:
        print("No uid in session")
        return redirect(url_for("index"))

    print(f"Session keys: {list(session.keys())}")
    print(f"Session uid: {session.get('uid')}")
    print(f"Session process: {session.get('process')}")
    print(f"Session day: {session.get('day')}")

    decision = request.args.get("decision")
    print(f"Decision from args: {decision}")
    print(f"Decision from form: {request.form.get('decision')}")

    if not decision or session.get("process") is True:
        print("Condition triggered: redirecting to game")
        return redirect(url_for("game"))

    # Get form data (safe parsing)
    invest = to_float(request.form.get("invest", 0), 0)

    # Get mitigation investment details
    invest_retaining_walls = to_float(request.form.get("invest-retaining_walls", 0), 0)
    invest_drainage_systems = to_float(
        request.form.get("invest-drainage_systems", 0), 0
    )
    invest_land_use_planning = to_float(
        request.form.get("invest-land_use_planning", 0), 0
    )
    invest_soil_classification = to_float(
        request.form.get("invest-soil_classification", 0), 0
    )
    invest_tree_planting = to_float(request.form.get("invest-tree_planting", 0), 0)
    invest_water_management = to_float(
        request.form.get("invest-water_management", 0), 0
    )

    # Get insurance choices (safe int parsing)
    check_one = to_int(request.form.get("checkOne", 0), 0)  # health
    check_two = to_int(request.form.get("checkTwo", 0), 0)  # life
    check_three = to_int(request.form.get("checkThree", 0), 0)  # property

    # Store in session
    session["invest"] = invest
    session["invest-retaining_walls"] = invest_retaining_walls
    session["invest-drainage_systems"] = invest_drainage_systems
    session["invest-land_use_planning"] = invest_land_use_planning
    session["invest-soil_classification"] = invest_soil_classification
    session["invest-tree_planting"] = invest_tree_planting
    session["invest-water_management"] = invest_water_management
    session["checkOne"] = check_one
    session["checkTwo"] = check_two
    session["checkThree"] = check_three

    # Game logic calculations
    session["cumulative_invest"] = session.get("cumulative_invest", 0) + invest
    session["income_unaffected_cumulative"] = session.get(
        "income_unaffected_cumulative", 0
    ) + session.get("daily_income", 8760)

    # Calculate return_mitigation (M) from the mix of 6 mitigation strategies.
    # Effectiveness weights: how much each strategy contributes to reducing landslide probability (relative to base).
    MITIGATION_EFFECTIVENESS = {
        "retaining_walls": 1.2,  # Modern: strong
        "drainage_systems": 1.1,
        "land_use_planning": 1.0,
        "soil_classification": 0.9,  # Traditional IKS-based
        "tree_planting": 0.95,
        "water_management": 1.05,
    }
    BASE_RETURN_MITIGATION = 0.1
    if invest > 0:
        weighted = (
            MITIGATION_EFFECTIVENESS["retaining_walls"] * invest_retaining_walls
            + MITIGATION_EFFECTIVENESS["drainage_systems"] * invest_drainage_systems
            + MITIGATION_EFFECTIVENESS["land_use_planning"] * invest_land_use_planning
            + MITIGATION_EFFECTIVENESS["soil_classification"]
            * invest_soil_classification
            + MITIGATION_EFFECTIVENESS["tree_planting"] * invest_tree_planting
            + MITIGATION_EFFECTIVENESS["water_management"] * invest_water_management
        )
        M = BASE_RETURN_MITIGATION * (weighted / invest)
        M = max(0.01, min(0.5, M))  # clamp so P(I) stays sensible
    else:
        M = session.get("return_mitigation", BASE_RETURN_MITIGATION)
    session["return_mitigation"] = M

    # Generate random outcomes
    rand_property = round(random.random(), 5)
    rand_fatality = round(random.random(), 5)
    rand_injury = round(random.random(), 5)

    # Get session values
    p_temporal = session.get("p_temporal", 0.5)
    p_spatial = session.get("p_spatial", 0.5)
    p_rain = p_temporal * p_spatial
    session["p_rain"] = p_rain

    cumulative_invest = session.get("cumulative_invest", 0)
    income_unaffected = session.get("income_unaffected_cumulative", 0)

    w_i = session.get("weight_invest", 0.5)

    # Calculate investment probability
    p_investment = (
        1 - (M * cumulative_invest / income_unaffected) if income_unaffected > 0 else 1
    )
    p_investment = max(0, min(1, p_investment))  # Keep between 0 and 1
    session["p_invest"] = p_investment

    # Calculate landslide probability
    p_landslide = p_rain * (1 - w_i) + p_investment * w_i
    session["p_landslide"] = p_landslide

    # Determine if landslide occurs
    landslide_threshold = round(random.random(), 5)
    landslide = 1 if p_landslide >= landslide_threshold else 0

    damage = 0
    damage_property = 0
    damage_fatality = 0
    damage_injury = 0

    if landslide:
        p_property = session.get("p_property", 0.3)
        p_fatality = session.get("p_fatality", 0.2)
        p_injury = session.get("p_injury", 0.3)

        # Check property damage
        if p_property >= rand_property:
            damage_property = 1
            if check_three == 0:  # No property insurance
                wealth_property = session.get("wealth_property", 0.3)
                damage += wealth_property * session.get("money_ini", 5000000)
                session["money_ini"] = (1 - wealth_property) * session.get(
                    "money_ini", 5000000
                )

        # Check fatality
        if p_fatality >= rand_fatality:
            damage_fatality = 1
            if check_two == 0:  # No life insurance
                fat_loss = session.get("fatality_daily_inc_loss", 0.3)
                damage += fat_loss * session.get("daily_income", 8760)
                session["daily_income"] = (1 - fat_loss) * session.get(
                    "daily_income", 8760
                )

        # Check injury
        if p_injury >= rand_injury:
            damage_injury = 1
            if check_one == 0:  # No health insurance
                inj_loss = session.get("injury_daily_inc_loss", 0.1)
                damage += inj_loss * session.get("daily_income", 8760)
                session["daily_income"] = (1 - inj_loss) * session.get(
                    "daily_income", 8760
                )

    # Select outcome image based on landslide and damage types
    def _pick_random_image(subfolder):
        assets_base = os.path.join(app.static_folder, "assets")
        folder_path = os.path.join(assets_base, subfolder)
        try:
            files = [f for f in os.listdir(folder_path) if not f.startswith(".")]
            if not files:
                return None
            filename = random.choice(files)
            return f"assets/{subfolder}/{filename}"
        except Exception:
            return None

    if landslide:
        if damage_fatality:
            event_image = _pick_random_image("death_images")
        elif damage_injury:
            event_image = _pick_random_image("injury_images")
        elif damage_property:
            event_image = _pick_random_image("property_images")
        else:
            # Landslide occurred but no direct damage (Bad outcome)
            event_image = _pick_random_image("Bad")
    else:
        # Safe month (Good outcome)
        event_image = _pick_random_image("Good")

    session["event_image"] = event_image

    # Calculate net money
    daily_income = session.get("daily_income", 8760)
    net_money = daily_income - invest - check_one - check_two - check_three - damage
    final_money = session.get("final_money", 0) + net_money
    session["final_money"] = final_money

    # Store game record in database
    try:
        game_record = GameRecord(
            consent=session.get("consent") == "true",
            uid=session.get("uid"),
            day=session.get("day"),
            invest=invest,
            invest_retaining_walls=invest_retaining_walls,
            invest_drainage_systems=invest_drainage_systems,
            invest_land_use_planning=invest_land_use_planning,
            invest_soil_classification=invest_soil_classification,
            invest_tree_planting=invest_tree_planting,
            invest_water_management=invest_water_management,
            hinsur=check_one,
            linsur=check_two,
            pinsur=check_three,
            cumulative_invest=session.get("cumulative_invest", 0),
            weight_invest=w_i,
            daily_income=daily_income,
            rand_property=rand_property,
            rand_fatality=rand_fatality,
            rand_injury=rand_injury,
            p_temporal=p_temporal,
            p_spatial=p_spatial,
            p_rain=p_rain,
            p_investment=p_investment,
            p_landslide=p_landslide,
            landslide_threshold=landslide_threshold,
            landslide=bool(landslide),
            damage_property=bool(damage_property),
            damage_fatality=bool(damage_fatality),
            damage_injury=bool(damage_injury),
            damage=damage,
            net_money=net_money,
            final_money=final_money,
            return_mitigation=M,
            money_ini=session.get("money_ini", 5000000),
            time_span=session.get("time_span", 10),
        )
        db.session.add(game_record)
        db.session.commit()
        print(
            f"✓ Saved game record for day {session.get('day')} with p_landslide={p_landslide}"
        )
    except Exception as e:
        print(f"Database error: {e}")

    # Store messages in session
    session["message_property"] = damage_property
    session["message_fatality"] = damage_fatality
    session["message_injury"] = damage_injury
    session["dmg_property"] = damage
    session["process"] = True
    session["day"] += 1

    # Redirect based on landslide outcome
    if landslide == 1:
        return redirect(url_for("landslide_positive"))
    else:
        return redirect(url_for("landslide_negative"))


@app.route("/landslide_positive.php")
def landslide_positive():
    """Show positive landslide outcome (landslide occurred)"""
    if "uid" not in session:
        return redirect(url_for("index"))

    return render_template(
        "landslide_positive.html",
        day=session.get("day"),
        damage_property=session.get("message_property"),
        damage_fatality=session.get("message_fatality"),
        damage_injury=session.get("message_injury"),
        damage=session.get("dmg_property", 0),
        event_image=session.get("event_image"),
    )


@app.route("/landslide_negative.php")
def landslide_negative():
    """Show negative landslide outcome (no landslide)"""
    if "uid" not in session:
        return redirect(url_for("index"))

    return render_template(
        "landslide_negative.html",
        day=session.get("day"),
        event_image=session.get("event_image"),
    )


@app.route("/end.php")
def end():
    """End of game page"""
    if "uid" not in session:
        session.clear()
        return redirect(url_for("index"))

    # Calculate final statistics
    total_income_not_invested = session.get(
        "income_unaffected_cumulative", 0
    ) - session.get("cumulative_invest", 0)

    return render_template(
        "end.html",
        session_id=generate_session_id(),
        final_income=session.get("daily_income", 0),
        total_income_not_invested=total_income_not_invested,
        property_wealth=session.get("money_ini", 5000000),
        final_money=session.get("final_money", 0),
    )


@app.route("/contact.php", methods=["GET", "POST"])
def contact():
    """Contact page"""
    if request.method == "POST":
        # Handle contact form submission
        return render_template("contact_success.html")

    return render_template("contact.html")


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return render_template("error.html", message="Page not found"), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return render_template("error.html", message="Server error"), 500


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, host="localhost", port=8000)
