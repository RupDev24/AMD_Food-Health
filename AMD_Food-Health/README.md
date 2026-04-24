# NutriTrack - Smart Food & Health Dashboard

NutriTrack is a modern, responsive web application designed to help users track their nutrition, build healthy habits, and manage their daily diet goals.

## Features

- **Rich Aesthetic UI**: Built with a sleek dark mode, glassmorphism elements, and smooth micro-animations.
- **Dashboard**: Real-time overview of daily calories, macronutrients (Protein, Carbs, Fats), and water intake.
- **Smart Food Logging**: Search and log food entries with intelligent mock capabilities for Barcode Scanning and AI Image Detection.
- **Habit Tracking**: Quick-log buttons for daily water intake with visual progress.
- **Personalized Recommendations**: Daily health tips generated based on best practices.
- **Data Visualization**: Interactive Doughnut chart for tracking daily macronutrient ratios using Chart.js.

## Tech Stack

- **Backend**: Python 3, Flask, Flask-SQLAlchemy, Flask-Login
- **Frontend**: HTML5, Vanilla CSS3 (CSS Variables, Flexbox, CSS Grid), Vanilla JavaScript
- **Database**: SQLite

## Setup Instructions

### Prerequisites
Make sure you have Python 3 installed.

### 1. Clone the repository
Navigate to your desired directory and clone/copy the files.

### 2. Set up the Python virtual environment
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize the Database & Seed Data
This project comes with a seeding script that will create the database, a default test user, and dummy food items.
```bash
python seed.py
```
*Note: This will output `Database seeded successfully.`*

### 5. Run the Application
```bash
python app.py
```
The application will be running at `http://127.0.0.pos00:5000`

## Using the App (Test Credentials)

- **URL**: `http://127.0.0.1:5000`
- **Username**: `demo`
- **Password**: `password`

You can also use the "Sign Up" tab to create a new user profile from scratch.

## API Usage

The backend operates as a RESTful API serving JSON to the frontend:

- `POST /api/login`: Authenticates user.
- `POST /api/signup`: Registers a new user.
- `GET /api/dashboard`: Returns user stats, today's logs, nutrition summary, and daily tips.
- `GET /api/search_food?q={query}`: Returns a list of foods matching the search string.
- `POST /api/log_food`: Adds a food item to the user's daily log.
- `POST /api/log_water`: Increments the user's water intake habit.

## How to Extend or Modify

- **Add Real AI/Barcode Scanning**: Update `static/js/app.js` in the `mockScan()` function. You can integrate an API call to Open Food Facts (for barcodes) or Google Cloud Vision (for image recognition).
- **Add More Food Data**: Modify `seed.py` and run it again to populate the database with an extensive list of foods.
- **Modify the Design System**: All aesthetic settings (colors, glass effects, borders) are defined at the top of `static/css/style.css` in the `:root` variables.

## Deployment Guide

Although this version uses SQLite (great for local testing), here is how to deploy it to a live server like Heroku or Render:
1. Update `app.config['SQLALCHEMY_DATABASE_URI']` in `app.py` to use a PostgreSQL database URL (provided by your host via environment variables).
2. Install `gunicorn` (`pip install gunicorn` and add it to `requirements.txt`).
3. Create a `Procfile` with the following content: `web: gunicorn app:app`
4. Push your code to the hosting platform and configure the environment variables (`SECRET_KEY`, `DATABASE_URL`).
