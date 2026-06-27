# Student Attendance System

A minimal Flask web application for managing student attendance.

## Features

- CRUD student records
- Mark attendance for each student
- Generate attendance reports

## Setup

1. Create a Python virtual environment:

   python3 -m venv venv
   source venv/bin/activate

2. Install dependencies:

   pip install -r requirements.txt

3. Run the app:

   python app.py

4. Open http://127.0.0.1:5000 in your browser.

## Notes

- The app uses SQLite by default (`attendance.db`).
- Change `SECRET_KEY` in `app.py` before deploying.
