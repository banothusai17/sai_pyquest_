from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = "pyquest_secret_key"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==========================
# DATABASE MODELS
# ==========================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(100), unique=True)

    password = db.Column(db.String(255))

    xp = db.Column(db.Integer, default=0)

    level = db.Column(db.Integer, default=1)

    badge = db.Column(db.String(100), default="Beginner")


class Lesson(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200))

    content = db.Column(db.Text)


# ==========================
# HOME PAGE
# ==========================

@app.route('/')
def home():
    return render_template('index.html')


# ==========================
# REGISTER
# ==========================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == "POST":

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "User already exists"

        hashed_password = generate_password_hash(password)

        new_user = User(
            username=username,
            email=email,
            password=hashed_password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')


# ==========================
# LOGIN
# ==========================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(
                user.password,
                password
        ):

            session['user_id'] = user.id

            return redirect('/dashboard')

        return "Invalid Login Credentials"

    return render_template('login.html')


# ==========================
# LOGOUT
# ==========================

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')


# ==========================
# DASHBOARD
# ==========================

@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])

    return render_template(
        'dashboard.html',
        user=user
    )


# ==========================
# LESSONS
# ==========================

@app.route('/lessons')
def lessons():

    if 'user_id' not in session:
        return redirect('/login')

    lessons = Lesson.query.all()

    return render_template(
        'lessons.html',
        lessons=lessons
    )


# ==========================
# SINGLE LESSON
# ==========================

@app.route('/lesson/<int:id>')
def lesson(id):

    lesson = Lesson.query.get_or_404(id)

    return render_template(
        'lesson.html',
        lesson=lesson
    )


# ==========================
# ADD SAMPLE LESSON
# ==========================

@app.route('/sample')
def sample():

    lessons = [

        Lesson(
            title="Introduction to Python",
            content="Python is a beginner-friendly programming language."
        ),

        Lesson(
            title="Variables and Data Types",
            content="Variables are used to store data values."
        ),

        Lesson(
            title="Conditional Statements",
            content="if, else and elif are used for decision making."
        ),

        Lesson(
            title="Loops in Python",
            content="for and while loops repeat code execution."
        )

    ]

    for lesson in lessons:
        db.session.add(lesson)

    db.session.commit()

    return "Lessons Added Successfully!"


# ==========================
# COMPLETE LESSON
# ==========================

@app.route('/complete/<int:id>')
def complete(id):

    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])

    user.xp += 50

    user.level = (user.xp // 100) + 1

    if user.xp >= 500:
        user.badge = "Python Warrior"

    elif user.xp >= 200:
        user.badge = "Python Explorer"

    db.session.commit()

    return redirect('/dashboard')


# ==========================
# LEADERBOARD
# ==========================

@app.route('/leaderboard')
def leaderboard():

    users = User.query.order_by(
        User.xp.desc()
    ).all()

    return render_template(
        'leaderboard.html',
        users=users
    )


# ==========================
# MAIN
# ==========================

if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)