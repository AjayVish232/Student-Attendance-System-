from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-this-secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///attendance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    roll_number = db.Column(db.String(32), unique=True, nullable=False)
    attendances = db.relationship('Attendance', backref='student', cascade='all, delete-orphan')

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(16), nullable=False)
    __table_args__ = (db.UniqueConstraint('student_id', 'date', name='unique_student_date'),)

@app.route('/')
def index():
    students = Student.query.order_by(Student.roll_number).all()
    today = date.today()
    existing = {a.student_id: a for a in Attendance.query.filter_by(date=today).all()}
    return render_template('index.html', students=students, today=today, existing=existing)

@app.route('/student/new', methods=['GET', 'POST'])
def new_student():
    if request.method == 'POST':
        name = request.form['name'].strip()
        roll_number = request.form['roll_number'].strip()
        if not name or not roll_number:
            flash('Name and roll number are required.', 'warning')
            return redirect(url_for('new_student'))
        if Student.query.filter_by(roll_number=roll_number).first():
            flash('Roll number already exists.', 'danger')
            return redirect(url_for('new_student'))
        student = Student(name=name, roll_number=roll_number)
        db.session.add(student)
        db.session.commit()
        flash('Student added successfully.', 'success')
        return redirect(url_for('index'))
    return render_template('student_form.html', student=None)

@app.route('/student/<int:student_id>/edit', methods=['GET', 'POST'])
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    if request.method == 'POST':
        student.name = request.form['name'].strip()
        student.roll_number = request.form['roll_number'].strip()
        if not student.name or not student.roll_number:
            flash('Name and roll number are required.', 'warning')
            return redirect(url_for('edit_student', student_id=student.id))
        existing = Student.query.filter(Student.roll_number == student.roll_number, Student.id != student.id).first()
        if existing:
            flash('Another student already uses this roll number.', 'danger')
            return redirect(url_for('edit_student', student_id=student.id))
        db.session.commit()
        flash('Student updated successfully.', 'success')
        return redirect(url_for('index'))
    return render_template('student_form.html', student=student)

@app.route('/student/<int:student_id>/delete', methods=['POST'])
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash('Student removed.', 'success')
    return redirect(url_for('index'))

@app.route('/attendance/mark', methods=['POST'])
def mark_attendance():
    student_id = request.form.get('student_id')
    status = request.form.get('status')
    attendance_date = request.form.get('date')
    if not student_id or not status or not attendance_date:
        flash('Attendance data is incomplete.', 'warning')
        return redirect(url_for('index'))
    student = Student.query.get_or_404(student_id)
    attendance_date = date.fromisoformat(attendance_date)
    attendance = Attendance.query.filter_by(student_id=student.id, date=attendance_date).first()
    if attendance:
        attendance.status = status
    else:
        attendance = Attendance(student=student, date=attendance_date, status=status)
        db.session.add(attendance)
    db.session.commit()
    flash(f'Attendance marked for {student.name}.', 'success')
    return redirect(url_for('index'))

@app.route('/report')
def report():
    students = Student.query.order_by(Student.roll_number).all()
    attendances = Attendance.query.order_by(Attendance.date.desc()).all()
    return render_template('report.html', students=students, attendances=attendances)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
