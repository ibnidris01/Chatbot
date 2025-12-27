from flask import Flask, render_template, redirect, url_for, request, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
import random
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exam_app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# ------------------ MODELS ------------------
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    department = db.Column(db.String(50))
    subject = db.Column(db.String(100))
    question = db.Column(db.String(255))
    option_a = db.Column(db.String(100))
    option_b = db.Column(db.String(100))
    option_c = db.Column(db.String(100))
    option_d = db.Column(db.String(100))
    correct_answer = db.Column(db.String(1))

class ExamResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    department = db.Column(db.String(50))
    subject = db.Column(db.String(100))
    score = db.Column(db.Float)

# ------------------ LOGIN MANAGER ------------------
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ------------------ ADMIN AUTO CREATE ------------------
ADMIN_EMAIL = "admin@school.com"
ADMIN_PASSWORD = "admin123"

with app.app_context():
    db.create_all()
    admin = User.query.filter_by(email=ADMIN_EMAIL).first()
    if not admin:
        new_admin = User(
            name="Administrator",
            email=ADMIN_EMAIL,
            password_hash=generate_password_hash(ADMIN_PASSWORD),
            is_admin=True
        )
        db.session.add(new_admin)
        db.session.commit()

# ------------------ ROUTES ------------------

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        if User.query.filter_by(email=email).first():
            flash('Email already registered.')
            return redirect(url_for('register'))

        user = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! You can now log in.')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            if user.is_admin:
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('select_department'))
        else:
            flash('Invalid email or password')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.')
    return redirect(url_for('login'))

# ------------------ ADMIN SECTION ------------------
@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        return redirect(url_for('login'))
    return render_template('admin_dashboard.html')

@app.route('/admin/select_department', methods=['GET', 'POST'])
@login_required
def admin_select_department():
    if not current_user.is_admin:
        return redirect(url_for('login'))
    departments = ['Science', 'Commercial', 'Art']
    if request.method == 'POST':
        department = request.form['department']
        session['department'] = department
        return redirect(url_for('admin_select_subject'))
    return render_template('select_department.html', departments=departments, user_type='admin')

@app.route('/admin/select_subject', methods=['GET', 'POST'])
@login_required
def admin_select_subject():
    if not current_user.is_admin:
        return redirect(url_for('login'))
    department = session.get('department')
    subjects = get_subjects_by_department(department)
    if request.method == 'POST':
        session['subject'] = request.form['subject']
        return redirect(url_for('set_questions'))
    return render_template('select_subject.html', subjects=subjects, department=department, user_type='admin')

@app.route('/admin/set_questions', methods=['GET', 'POST'])
@login_required
def set_questions():
    if not current_user.is_admin:
        return redirect(url_for('login'))
    department = session.get('department')
    subject = session.get('subject')
    if request.method == 'POST':
        question = Question(
            department=department,
            subject=subject,
            question=request.form['question'],
            option_a=request.form['option_a'],
            option_b=request.form['option_b'],
            option_c=request.form['option_c'],
            option_d=request.form['option_d'],
            correct_answer=request.form['correct_answer']
        )
        db.session.add(question)
        db.session.commit()
        flash('Question added successfully!')
    questions = Question.query.filter_by(department=department, subject=subject).all()
    return render_template('set_questions.html', questions=questions, subject=subject, department=department)

# ------------------ STUDENT SECTION ------------------
@app.route('/student/select_department', methods=['GET', 'POST'])
@login_required
def select_department():
    departments = ['Science', 'Commercial', 'Art']
    if request.method == 'POST':
        department = request.form['department']
        session['department'] = department
        return redirect(url_for('select_subject'))
    return render_template('select_department.html', departments=departments, user_type='student')

@app.route('/student/select_subject', methods=['GET', 'POST'])
@login_required
def select_subject():
    department = session.get('department')
    subjects = get_subjects_by_department(department)
    if request.method == 'POST':
        session['subject'] = request.form['subject']
        return redirect(url_for('take_exam'))
    return render_template('select_subject.html', subjects=subjects, department=department, user_type='student')

@app.route('/student/take_exam', methods=['GET', 'POST'])
@login_required
def take_exam():
    department = session.get('department')
    subject = session.get('subject')
    questions = Question.query.filter_by(department=department, subject=subject).all()
    if request.method == 'POST':
        score = 0
        for q in questions:
            chosen = request.form.get(str(q.id))
            if chosen == q.correct_answer:
                score += 1
        total = len(questions)
        percent = round((score / total) * 100, 2)
        result = ExamResult(user_id=current_user.id, department=department, subject=subject, score=percent)
        db.session.add(result)
        db.session.commit()
        return render_template('result.html', score=percent, total=total)
    return render_template('take_exam.html', questions=questions, subject=subject, department=department)

@app.route('/student/results')
@login_required
def previous_results():
    results = ExamResult.query.filter_by(user_id=current_user.id).all()
    return render_template('previous_results.html', results=results)

# ------------------ HELPER FUNCTION ------------------
def get_subjects_by_department(department):
    subjects = {
        "Science": ["English Language", "Mathematics", "Biology", "Chemistry", "Physics",
                    "Agricultural Science", "Geography", "Further Mathematics", "Computer Studies / ICT",
                    "Technical Drawing", "Civic Education", "Economics (optional)"],
        "Commercial": ["English Language", "Mathematics", "Economics", "Commerce", "Financial Accounting",
                       "Business Studies / Office Practice", "Marketing", "Geography (optional)",
                       "Civic Education", "Computer Studies / ICT"],
        "Art": ["English Language", "Mathematics", "Literature in English", "Government",
                "Christian Religious Studies / Islamic Religious Studies", "History",
                "Fine Art / Visual Art", "Music / Theatre Arts (optional)",
                "Civic Education", "Economics (optional)", "Geography (optional)"]
    }
    return subjects.get(department, [])

# ------------------ RUN APP ------------------
if __name__ == '__main__':
    app.run(debug=True)
