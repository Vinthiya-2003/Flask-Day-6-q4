from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, login_required, logout_user, current_user
from .models import User, Expense
from . import db

main = Blueprint('main', __name__)

@main.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if len(password) < 8:
            flash("Password must be at least 8 characters!")
            return redirect(url_for('main.register'))
        if User.query.filter_by(username=username).first():
            flash("Username already exists!")
            return redirect(url_for('main.register'))
        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Registered successfully, please login")
        return redirect(url_for('main.login'))
    return render_template('register.html')

@main.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash(f"Welcome {username}!")
            return redirect(url_for('main.dashboard'))
        flash("Invalid credentials")
    return render_template('login.html')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logged out successfully")
    return redirect(url_for('main.login'))

@main.route('/dashboard', methods=['GET','POST'])
@login_required
def dashboard():
    if request.method == 'POST':
        amount = float(request.form['amount'])
        category = request.form['category']
        expense = Expense(amount=amount, category=category, owner=current_user)
        db.session.add(expense)
        db.session.commit()

        # spending limit check
        limit = session.get('limit', 0)
        total = sum(e.amount for e in current_user.expenses)
        if limit and total > limit:
            flash("⚠ Warning: You crossed your monthly limit!")
        else:
            flash("Expense added successfully")
        return redirect(url_for('main.dashboard'))
    return render_template('dashboard.html')

@main.route('/summary')
@login_required
def summary():
    expenses = current_user.expenses
    total = sum(e.amount for e in expenses)
    return render_template('summary.html', expenses=expenses, total=total)

@main.route('/set_limit', methods=['POST'])
@login_required
def set_limit():
    session['limit'] = float(request.form['limit'])
    flash("Monthly limit set!")
    return redirect(url_for('main.dashboard'))
