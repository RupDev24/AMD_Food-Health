from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, timezone

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    age = db.Column(db.Integer)
    height = db.Column(db.Float) # in cm
    weight = db.Column(db.Float) # in kg
    gender = db.Column(db.String(20))
    health_goal = db.Column(db.String(50)) # weight_loss, gain, maintenance
    dietary_preferences = db.Column(db.String(200)) # e.g., vegan, gluten-free
    water_goal = db.Column(db.Integer, default=2000) # in ml
    calorie_goal = db.Column(db.Integer, default=2000)
    
    logs = db.relationship('FoodLog', backref='user', lazy=True)
    habits = db.relationship('Habit', backref='user', lazy=True)

class FoodItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    brand = db.Column(db.String(100))
    calories = db.Column(db.Float, nullable=False)
    protein = db.Column(db.Float, default=0)
    carbs = db.Column(db.Float, default=0)
    fats = db.Column(db.Float, default=0)
    barcode = db.Column(db.String(50), unique=True)
    category = db.Column(db.String(50))

class FoodLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    food_id = db.Column(db.Integer, db.ForeignKey('food_item.id'), nullable=False)
    servings = db.Column(db.Float, default=1.0)
    meal_type = db.Column(db.String(20)) # Breakfast, Lunch, Dinner, Snack
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    food = db.relationship('FoodItem')

class Habit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    habit_name = db.Column(db.String(100), nullable=False) # e.g., "water"
    date = db.Column(db.Date, nullable=False)
    value = db.Column(db.Integer, default=0) # e.g., ml of water
    completed = db.Column(db.Boolean, default=False)
