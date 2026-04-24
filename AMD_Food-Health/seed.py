from app import create_app
from models import db, User, FoodItem
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db.create_all()

    # Clear existing data for a fresh seed
    User.query.delete()
    FoodItem.query.delete()

    # Add dummy user
    demo_user = User(
        username='demo',
        password_hash=generate_password_hash('password'),
        age=30,
        height=175.0,
        weight=70.0,
        gender='male',
        health_goal='maintenance',
        calorie_goal=2200,
        water_goal=2500
    )
    db.session.add(demo_user)

    # Add dummy foods
    foods = [
        FoodItem(name='Banana', calories=105, protein=1.3, carbs=27, fats=0.3, category='Fruit'),
        FoodItem(name='Chicken Breast (Grilled)', calories=165, protein=31, carbs=0, fats=3.6, category='Meat'),
        FoodItem(name='Brown Rice', calories=215, protein=5, carbs=45, fats=1.8, category='Grain'),
        FoodItem(name='Broccoli', calories=55, protein=3.7, carbs=11.2, fats=0.6, category='Vegetable'),
        FoodItem(name='Eggs', calories=78, protein=6.3, carbs=0.6, fats=5.3, category='Dairy'),
        FoodItem(name='Greek Yogurt', calories=100, protein=10, carbs=3.6, fats=0.4, category='Dairy'),
        FoodItem(name='Oatmeal', calories=150, protein=5, carbs=27, fats=2.5, category='Grain'),
        FoodItem(name='Salmon', calories=208, protein=20, carbs=0, fats=13, category='Meat'),
        FoodItem(name='Avocado', calories=234, protein=2.9, carbs=12, fats=21, category='Vegetable'),
        FoodItem(name='Almonds', calories=164, protein=6, carbs=6, fats=14, category='Snack'),
        FoodItem(name='Protein Shake', brand='Optimum Nutrition', calories=120, protein=24, carbs=3, fats=1, category='Supplement', barcode='123456789'),
        FoodItem(name='Apple', calories=95, protein=0.5, carbs=25, fats=0.3, category='Fruit'),
        FoodItem(name='Whole Wheat Bread', calories=69, protein=3.6, carbs=12, fats=0.9, category='Grain'),
        FoodItem(name='Peanut Butter', calories=188, protein=8, carbs=6, fats=16, category='Snack'),
        FoodItem(name='Milk', calories=103, protein=8, carbs=12, fats=2.4, category='Dairy'),
    ]
    
    db.session.bulk_save_objects(foods)
    db.session.commit()
    
    print("Database seeded successfully. You can login with username: 'demo', password: 'password'")
