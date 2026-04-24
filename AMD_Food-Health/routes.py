from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, FoodItem, FoodLog, Habit
from datetime import datetime, timezone
import random

main = Blueprint('main', __name__)

@main.route('/')
def index():
    if not current_user.is_authenticated:
        return redirect(url_for('main.auth'))
    return render_template('index.html')

@main.route('/auth')
def auth():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    return render_template('auth.html')

@main.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data.get('username')).first()
    if user and check_password_hash(user.password_hash, data.get('password')):
        login_user(user)
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@main.route('/api/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': 'Username exists'}), 400
        
    new_user = User(
        username=username,
        password_hash=generate_password_hash(password)
    )
    db.session.add(new_user)
    db.session.commit()
    login_user(new_user)
    return jsonify({'success': True})

@main.route('/api/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'success': True})

@main.route('/api/dashboard', methods=['GET'])
@login_required
def dashboard_data():
    today = datetime.now(timezone.utc).date()
    
    logs = FoodLog.query.filter(
        FoodLog.user_id == current_user.id,
        db.func.date(FoodLog.timestamp) == today
    ).all()
    
    calories = sum([log.food.calories * log.servings for log in logs])
    protein = sum([log.food.protein * log.servings for log in logs])
    carbs = sum([log.food.carbs * log.servings for log in logs])
    fats = sum([log.food.fats * log.servings for log in logs])
    
    water_habit = Habit.query.filter_by(user_id=current_user.id, date=today, habit_name='water').first()
    water_intake = water_habit.value if water_habit else 0
    
    tips = [
        "Drink a glass of water before every meal.",
        "Include lean protein with your breakfast to stay full longer.",
        "Take a 10-minute walk after lunch.",
        "Swap sugary snacks for a piece of fruit or nuts."
    ]
    
    return jsonify({
        'user': {
            'username': current_user.username,
            'calorie_goal': current_user.calorie_goal,
            'water_goal': current_user.water_goal
        },
        'nutrition': {
            'calories': round(calories, 1),
            'protein': round(protein, 1),
            'carbs': round(carbs, 1),
            'fats': round(fats, 1)
        },
        'water_intake': water_intake,
        'recent_logs': [{
            'id': l.id,
            'food_name': l.food.name,
            'calories': l.food.calories * l.servings,
            'meal_type': l.meal_type,
            'time': l.timestamp.strftime('%H:%M')
        } for l in sorted(logs, key=lambda x: x.timestamp, reverse=True)[:5]],
        'tip': random.choice(tips)
    })

@main.route('/api/search_food', methods=['GET'])
@login_required
def search_food():
    query = request.args.get('q', '').lower()
    if not query:
        return jsonify([])
    foods = FoodItem.query.filter(FoodItem.name.ilike(f'%{query}%')).limit(10).all()
    return jsonify([{
        'id': f.id,
        'name': f.name,
        'brand': f.brand,
        'calories': f.calories,
        'protein': f.protein,
        'carbs': f.carbs,
        'fats': f.fats,
        'category': f.category
    } for f in foods])

@main.route('/api/log_food', methods=['POST'])
@login_required
def log_food():
    data = request.get_json()
    food_id = data.get('food_id')
    servings = float(data.get('servings', 1))
    meal_type = data.get('meal_type', 'Snack')
    
    log = FoodLog(
        user_id=current_user.id,
        food_id=food_id,
        servings=servings,
        meal_type=meal_type
    )
    db.session.add(log)
    db.session.commit()
    return jsonify({'success': True})

@main.route('/api/log_water', methods=['POST'])
@login_required
def log_water():
    data = request.get_json()
    amount = int(data.get('amount', 250))
    today = datetime.now(timezone.utc).date()
    
    habit = Habit.query.filter_by(user_id=current_user.id, date=today, habit_name='water').first()
    if not habit:
        habit = Habit(user_id=current_user.id, date=today, habit_name='water', value=0)
        db.session.add(habit)
    
    habit.value += amount
    if habit.value >= current_user.water_goal:
        habit.completed = True
        
    db.session.commit()
    return jsonify({'success': True, 'total': habit.value})
