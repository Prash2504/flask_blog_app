from flask import Flask, render_template, request, flash, url_for, session, redirect
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.testing.suite.test_reflection import users
from werkzeug.security import generate_password_hash, check_password_hash
from flask_migrate import Migrate

# Flask constructor takes the name of
# current module (_name_) as argument.
app = Flask(__name__)
app.secret_key = "3d6f45a5fc12445dbac2f59c3b6c7cb1" # This is required for creating the session
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vinneblog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
migrate = Migrate(app, db)

from models import User, Blog
#
# # Models
# class User(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(150), nullable=True)
#     username = db.Column(db.String(150), unique=True, nullable=False)
#     password = db.Column(db.String(100), unique=False, nullable=False)
#
# class Blog(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     title = db.Column(db.String(150), nullable=False)
#     content = db.Column(db.Text, nullable=False)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

#
# # Update the db coloums on the fly
# def add_column():
#     with db.engine.connect() as conn:
#         conn.execute(text("ALTER TABLE User ADD COLUMN dob TEXT NULL"))

# The route() function of the Flask class is a decorator,
# which tells the application which URL should call
# the associated function.
@app.route('/')
def home():
    return render_template("index.html")

# @app.route('/update_db')
# def add_db_column():
#     add_column()
#     return "Added the column"

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        flash("Login required to view the blogs")
        redirect(url_for('/login'))
    return render_template('profile.html', username = session['username'])


@app.route('/blogs', methods=['GET', 'POST'])
def blogs():
    if 'user_id' not in session:
        flash("Login required to view the blogs")
        redirect(url_for('/login'))

    # if session and 'user_id' in session:
    #     data = User.query.all()
    #     print(data)

    if request.method == "POST":
        title = request.form['title']
        content = request.form['content']
        new_blog = Blog(title=title, content=content, user_id=session['user_id'])
        db.session.add(new_blog)
        db.session.commit()
        flash("Successfully added the blog")

    user_blogs = Blog.query.filter_by(user_id=session['user_id']).order_by(Blog.id.desc()).all()

    return render_template("blogs.html", blogs=user_blogs, username=session['username'])

@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == "GET":
        print("GETTING THE LOGIN PAGE")
    elif request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash("Login Successful", "success")
            return redirect(url_for('blogs'))
        else:
            flash('Invalid credentials', "error")
    return render_template("login.html")

# RajUser12345
# Rajabc@123

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == "POST":
        print("Store the data into DB")
        name = request.form['name']
        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        new_user = User(name=name, username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash("Registration is successful. You are good to login", "success")
        return redirect(url_for('login'))
    return render_template('register.html')

# main driver function
if __name__ == '__main__':
    # This is for creating db within file
    # with app.app_context():
    #     db.create_all()
    # run() method of Flask class runs the application
    # on the local development server.
    app.run(port=8000, debug=True, host='0.0.0.0')