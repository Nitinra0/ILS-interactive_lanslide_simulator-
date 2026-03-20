"""
Conversion Guide: PHP to Python/Flask
======================================

This document explains how the PHP application was converted to Flask.
"""

# ============================================================================

# 1. SESSION MANAGEMENT

# ============================================================================

# PHP:

# <?php

# session_start();

# $\_SESSION['uid'] = uniqid();

# $\_SESSION['daily_income'] = 8760;

# Python/Flask:

from flask import session
session['uid'] = str(uuid.uuid4())
session['daily_income'] = 8760

# ============================================================================

# 2. DATABASE QUERIES

# ============================================================================

# PHP:

# $conn = new mysqli("localhost", "root", "", "linearbenevelant");

# $result = mysqli_query($conn, "SELECT age_restriction FROM param WHERE scenario_id='$sno'");

# $row = mysqli_fetch_array($result, MYSQLI_NUM);

# Python/Flask with SQLAlchemy:

from models import Parameter
param = Parameter.query.filter_by(scenario_id=sno).first()
age_restriction = param.age_restriction

# ============================================================================

# 3. FORM HANDLING

# ============================================================================

# PHP:

# if ($\_SERVER['REQUEST_METHOD'] == 'POST') {

# $age = $\_POST['age'];

# $email = $\_POST['email'];

# }

# Python/Flask:

from flask import request
if request.method == 'POST':
age = request.form.get('age')
email = request.form.get('email')

# ============================================================================

# 4. REDIRECTS

# ============================================================================

# PHP:

# header('Location: ./demographic.php?id='.$cryptid.'&connect=true');

# Python/Flask:

from flask import redirect, url_for
return redirect(url_for('demographic', id=cryptid, connect='true'))

# ============================================================================

# 5. INPUT SANITIZATION

# ============================================================================

# PHP:

# function test_input($data) {

# $data = trim($data);

# $data = stripslashes($data);

# $data = htmlspecialchars($data);

# return $data;

# }

# Python/Flask:

def test_input(data):
"""Sanitize user input"""
if data is None:
return ""
return str(data).strip()

# Note: Flask automatically escapes template variables

# ============================================================================

# 6. RANDOM NUMBER GENERATION

# ============================================================================

# PHP:

# $rand_property = round(mt_rand() / mt_getrandmax(), 5);

# Python/Flask:

import random
rand_property = round(random.random(), 5)

# ============================================================================

# 7. TEMPLATES

# ============================================================================

# PHP:

# <?php include 'head.php'; ?>

# <h1><?php echo $_SESSION['day']; ?></h1>

# Jinja2 (Flask):

# {% extends "base.html" %}

# <h1>{{ session.get('day') }}</h1>

# ============================================================================

# 8. ROUTE/URL STRUCTURE

# ============================================================================

# PHP (file-based routing):

# URL: http://localhost/game.php

# To handle: Create game.php file

# Flask (decorator-based routing):

@app.route('/game.php')
def game():
return render_template('game.html')

# URLs are the same for compatibility!

# ============================================================================

# 9. DATABASE INSERT

# ============================================================================

# PHP:

# $sql = "INSERT INTO game (consent, id, day, invest) VALUES('$consent','$unqid','$day','$invest')";

# $result = mysqli_query($conn, $sql);

# Python/Flask with ORM:

game_record = GameRecord(
consent=consent,
uid=unqid,
day=day,
invest=invest
)
db.session.add(game_record)
db.session.commit()

# ORM automatically prevents SQL injection!

# ============================================================================

# 10. JSON RESPONSE

# ============================================================================

# PHP:

# echo json_encode($\_POST, JSON_PRETTY_PRINT);

# Python/Flask:

from flask import jsonify
return jsonify(request.form.to_dict())

# ============================================================================

# MAIN IMPROVEMENTS

# ============================================================================

"""

1. TYPE SAFETY
   - Python variables are type-checked
   - SQLAlchemy models define schema explicitly

2. SQL INJECTION PREVENTION
   - ORM uses parameterized queries
   - No string concatenation in queries

3. CODE ORGANIZATION
   - Models separated from routes
   - Templates in dedicated folder
   - Config in separate file

4. TESTABILITY
   - Easy to write unit tests
   - Dependencies can be mocked

5. DEPLOYMENT
   - Production WSGI server support
   - Environment variable configuration
   - Better error handling

6. MAINTAINABILITY
   - Cleaner code structure
   - Better documentation
   - Easier to extend
     """

# ============================================================================

# FILE MAPPING

# ============================================================================

"""
Original PHP Files → Flask Implementation
==========================================

index.php → app.route('/') + templates/index.html
consent.php → app.route('/consent.php') + templates/consent.html
connect.php → app.route('/connect.php') - logic in route
demographic.php → app.route('/demographic.php') + templates/demographic.html
instruction.php → app.route('/instruction.php') + templates/instruction.html
game.php → app.route('/game.php') + templates/game.html
process.php → app.route('/process.php') - POST handler
landslide_positive.php → app.route('/landslide_positive.php') + template
landslide_negative.php → app.route('/landslide_negative.php') + template
end.php → app.route('/end.php') + templates/end.html
contact.php → app.route('/contact.php') + templates/contact.html
head.php → templates/base.html (Jinja2 base template)
footer.php → Can be included in base.html
header.php → Navbar in base.html
process.php (form) → Form in game.html template
"""

# ============================================================================

# DATABASE MODELS VS TABLES

# ============================================================================

"""
Each Python model class in models.py corresponds to a database table:

GameRecord class
├── Maps to: game table
├── Fields: consent, uid, day, invest, etc.
└── Usage: game_record = GameRecord(consent=True, uid='123')
db.session.add(game_record)
db.session.commit()

Parameter class
├── Maps to: param table
├── Fields: scenario_id, age_restriction
└── Usage: param = Parameter.query.get(1)

MessageDay class
├── Maps to: message_day table
├── Fields: scenario_id, day, image_source
└── Usage: msg = MessageDay.query.filter_by(day=1).first()
"""
