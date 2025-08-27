from functools import wraps
from flask import render_template, request, redirect, url_for, flash, session
from app.web.app import app, db
from app.database.models import User, Order, Service, Category
from config import WEB_ADMIN_USERNAME, WEB_ADMIN_PASSWORD

# --- Decorator for login ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- Login/Logout Routes ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == WEB_ADMIN_USERNAME and password == WEB_ADMIN_PASSWORD:
            session['logged_in'] = True
            flash('تم تسجيل الدخول بنجاح!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('بيانات اعتماد غير صحيحة. حاول مرة أخرى.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('تم تسجيل الخروج.', 'info')
    return redirect(url_for('login'))

# --- Main Panel Routes ---
@app.route('/')
@login_required
def index():
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_count = db.session.query(User).count()
    order_count = db.session.query(Order).count()
    service_count = db.session.query(Service).count()
    return render_template('dashboard.html', user_count=user_count, order_count=order_count, service_count=service_count)

# --- Data Viewing Routes (to be expanded) ---
@app.route('/users')
@login_required
def view_users():
    users = db.session.query(User).all()
    return render_template('users.html', users=users)

@app.route('/orders')
@login_required
def view_orders():
    orders = db.session.query(Order).options(db.joinedload(Order.user), db.joinedload(Order.service)).order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=orders)

# --- Store Management Routes ---
@app.route('/store')
@login_required
def store_management():
    categories = db.session.query(Category).options(db.joinedload(Category.services)).all()
    return render_template('store_management.html', categories=categories)

@app.route('/store/category/add', methods=['POST'])
@login_required
def add_category():
    name = request.form.get('name')
    parent_id = request.form.get('parent_id')
    if name:
        new_cat = Category(name=name, parent_id=parent_id if parent_id else None)
        db.session.add(new_cat)
        db.session.commit()
        flash('تمت إضافة الفئة بنجاح.', 'success')
    return redirect(url_for('store_management'))

@app.route('/store/service/add', methods=['POST'])
@login_required
def add_service():
    name = request.form.get('name')
    description = request.form.get('description')
    price = request.form.get('price')
    category_id = request.form.get('category_id')
    if name and price and category_id:
        new_serv = Service(name=name, description=description, price=float(price), category_id=int(category_id))
        db.session.add(new_serv)
        db.session.commit()
        flash('تمت إضافة الخدمة بنجاح.', 'success')
    return redirect(url_for('store_management'))
