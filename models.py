from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Parameter(db.Model):
    """Game parameters"""
    __tablename__ = 'param'
    
    scenario_id = db.Column(db.Integer, primary_key=True)
    age_restriction = db.Column(db.Integer)
    other_params = db.Column(db.Text)

class GameRecord(db.Model):
    """Game records for tracking decisions and outcomes"""
    __tablename__ = 'game'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    consent = db.Column(db.Boolean)
    uid = db.Column(db.String(50))  # user unique id
    day = db.Column(db.Integer)
    invest = db.Column(db.Float)
    invest_retaining_walls = db.Column(db.Float)
    invest_drainage_systems = db.Column(db.Float)
    invest_land_use_planning = db.Column(db.Float)
    invest_soil_classification = db.Column(db.Float)
    invest_tree_planting = db.Column(db.Float)
    invest_water_management = db.Column(db.Float)
    hinsur = db.Column(db.Float)  # health insurance
    linsur = db.Column(db.Float)  # life insurance
    pinsur = db.Column(db.Float)  # property insurance
    cumulative_invest = db.Column(db.Float)
    weight_invest = db.Column(db.Float)
    daily_income = db.Column(db.Float)
    rand_property = db.Column(db.Float)
    rand_fatality = db.Column(db.Float)
    rand_injury = db.Column(db.Float)
    p_temporal = db.Column(db.Float)
    p_spatial = db.Column(db.Float)
    p_rain = db.Column(db.Float)
    p_investment = db.Column(db.Float)
    p_landslide = db.Column(db.Float)
    landslide_threshold = db.Column(db.Float)
    landslide = db.Column(db.Boolean)
    damage_property = db.Column(db.Boolean)
    damage_fatality = db.Column(db.Boolean)
    damage_injury = db.Column(db.Boolean)
    damage = db.Column(db.Float)
    net_money = db.Column(db.Float)
    final_money = db.Column(db.Float)
    return_mitigation = db.Column(db.Float)
    money_ini = db.Column(db.Float)
    time_span = db.Column(db.Integer)
    dampening_factor_investment = db.Column(db.Float)
    wealth_property = db.Column(db.Float)
    p_property = db.Column(db.Float)
    p_fatality = db.Column(db.Float)
    p_injury = db.Column(db.Float)
    injury_daily_inc_loss = db.Column(db.Float)
    fatality_daily_inc_loss = db.Column(db.Float)
    day_initial_temporal = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MessageDay(db.Model):
    """Daily messages for different scenarios"""
    __tablename__ = 'message_day'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    scenario_id = db.Column(db.Integer)
    day = db.Column(db.Integer)
    image_source = db.Column(db.String(255))

class MessageProbability(db.Model):
    """Probability-based messages"""
    __tablename__ = 'message_probability'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    scenario_id = db.Column(db.Integer)
    from_prob = db.Column(db.Float)
    to_prob = db.Column(db.Float)
    image_source = db.Column(db.String(255))

class Reference(db.Model):
    """Reference data for probability calculations"""
    __tablename__ = 'reference'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    day = db.Column(db.Integer)
    p_temporal = db.Column(db.Float)
