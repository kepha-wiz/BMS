from datetime import datetime, timedelta
from flask import render_template, flash, redirect, url_for, request, jsonify, current_app, Blueprint
from flask_login import login_user, logout_user, current_user, login_required
from app import db, login_manager
from app.models import User, Product, Sale
from app.forms import LoginForm, RegistrationForm, ProductForm, SaleForm, ReportForm
from app.utils import check_low_stock, check_large_sale, send_weekly_report, get_sales_data, get_top_products
from sqlalchemy import func, extract

bp = Blueprint('main', __name__)

@bp.route('/', methods=['GET', 'POST'])
@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password')
            return redirect(url_for('main.login'))

        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or not next_page.startswith('/'):
            next_page = url_for('main.dashboard')
        return redirect(next_page)

    return render_template('login.html', title='Sign In', form=form)

@bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.login'))

@bp.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    if not current_user.is_owner():
        flash('Only the owner can register new users')
        return redirect(url_for('main.dashboard'))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, role=form.role.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f'User {form.username.data} has been registered as {form.role.data}')
        return redirect(url_for('main.dashboard'))

    return render_template('register.html', title='Register User', form=form)

@bp.route('/dashboard')
@login_required
def dashboard():
    # Get recent sales
    recent_sales = Sale.query.order_by(Sale.date.desc()).limit(5).all()

    # Get low stock products
    low_stock_products = Product.query.filter(
        Product.quantity <= Product.low_stock_threshold
    ).all()

    # Get today's sales - FIXED: Using date() function for more accurate filtering
    today = datetime.utcnow().date()
    today_sales = Sale.query.filter(
        func.date(Sale.date) == today
    ).all()

    total_today_sales = sum(s.total_price for s in today_sales)
    # FIXED: Calculate profit properly if not already in model
    total_today_profit = sum((s.total_price - (s.product.cost * s.quantity)) for s in today_sales)

    # Get total products count
    total_products = Product.query.count()

    return render_template('dashboard.html', title='Dashboard',
                          recent_sales=recent_sales,
                          low_stock_products=low_stock_products,
                          total_today_sales=total_today_sales,
                          total_today_profit=total_today_profit,
                          total_products=total_products)

@bp.route('/stock')
@login_required
def stock():
    products = Product.query.all()
    return render_template('stock.html', title='Stock Management', products=products)

@bp.route('/add_product', methods=['GET', 'POST'])
@login_required
def add_product():
    form = ProductForm()
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            cost=form.cost.data,
            quantity=form.quantity.data,
            low_stock_threshold=form.low_stock_threshold.data
        )
        db.session.add(product)
        db.session.commit()
        flash(f'Product {form.name.data} has been added')
        return redirect(url_for('main.stock'))

    return render_template('add_product.html', title='Add Product', form=form)

@bp.route('/edit_product/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_product(id):
    product = Product.query.get_or_404(id)
    form = ProductForm(obj=product)

    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.cost = form.cost.data
        product.quantity = form.quantity.data
        product.low_stock_threshold = form.low_stock_threshold.data

        db.session.commit()
        flash(f'Product {form.name.data} has been updated')

        # Check if this product is now low stock
        if product.is_low_stock:
            check_low_stock()

        return redirect(url_for('main.stock'))

    return render_template('edit_product.html', title='Edit Product', form=form, product=product)

@bp.route('/delete_product/<int:id>', methods=['POST'])
@login_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash(f'Product {product.name} has been deleted')
    return redirect(url_for('main.stock'))

@bp.route('/sales')
@login_required
def sales():
    page = request.args.get('page', 1, type=int)
    sales = Sale.query.order_by(Sale.date.desc()).paginate(
        page=page, per_page=20, error_out=False)

    return render_template('sales.html', title='Sales', sales=sales)

@bp.route('/record_sale', methods=['GET', 'POST'])
@login_required
def record_sale():
    form = SaleForm()
    form.product_id.choices = [(p.id, p.name) for p in Product.query.order_by('name')]

    if form.validate_on_submit():
        product = Product.query.get(form.product_id.data)

        if product.quantity < form.quantity.data:
            flash(f'Not enough stock for {product.name}. Available: {product.quantity}')
            return redirect(url_for('main.record_sale'))

        # Calculate total price
        total_price = product.price * form.quantity.data
        
        # FIXED: Calculate profit properly
        profit_per_unit = product.price - product.cost
        total_profit = profit_per_unit * form.quantity.data

        # Create sale record
        sale = Sale(
            product_id=product.id,
            quantity=form.quantity.data,
            total_price=total_price,
            profit=total_profit  # FIXED: Added profit calculation
        )

        # Update product quantity
        product.quantity -= form.quantity.data

        db.session.add(sale)
        db.session.commit()

        # Check for large sale
        check_large_sale(sale)

        # Check for low stock
        if product.is_low_stock:
            check_low_stock()

        flash(f'Sale recorded: {form.quantity.data} x {product.name}')
        return redirect(url_for('main.sales'))

    return render_template('record_sale.html', title='Record Sale', form=form)

@bp.route('/reports')
@login_required
def reports():
    form = ReportForm()

    # Default to last 30 days
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=30)
    form.start_date.data = start_date
    form.end_date.data = end_date

    # Get sales data for the default period
    sales = Sale.query.filter(
        Sale.date >= start_date,
        Sale.date <= end_date
    ).all()

    total_sales = sum(s.total_price for s in sales)
    # FIXED: Calculate profit properly if not already in model
    total_profit = sum(s.profit for s in sales) if hasattr(Sale, 'profit') else sum((s.total_price - (s.product.cost * s.quantity)) for s in sales)

    # Get top products
    top_products = get_top_products(days=30, limit=5)

    return render_template('reports.html', title='Reports', form=form,
                          total_sales=total_sales, total_profit=total_profit,
                          top_products=top_products)

@bp.route('/generate_report', methods=['POST'])
@login_required
def generate_report():
    form = ReportForm()
    if form.validate_on_submit():
        start_date = form.start_date.data
        end_date = form.end_date.data

        # Get sales data for the selected period
        sales = Sale.query.filter(
            Sale.date >= start_date,
            Sale.date <= end_date
        ).all()

        total_sales = sum(s.total_price for s in sales)
        # FIXED: Calculate profit properly if not already in model
        total_profit = sum(s.profit for s in sales) if hasattr(Sale, 'profit') else sum((s.total_price - (s.product.cost * s.quantity)) for s in sales)

        # Calculate days in period
        days = (end_date - start_date).days + 1
        avg_daily_sales = total_sales / days if days > 0 else 0

        # Get top products
        top_products = get_top_products(days=days, limit=5)

        return render_template('reports.html', title='Reports', form=form,
                              total_sales=total_sales, total_profit=total_profit,
                              avg_daily_sales=avg_daily_sales,
                              top_products=top_products,
                              report_generated=True)

    return redirect(url_for('main.reports'))

@bp.route('/owner_dashboard')
@login_required
def owner_dashboard():
    if not current_user.is_owner():
        flash('Access denied. Owner privileges required.')
        return redirect(url_for('main.dashboard'))

    # Get sales data for the last 30 days
    daily_sales = get_sales_data(days=30)

    # Get top products
    top_products = get_top_products(days=30, limit=5)

    # Get low stock products
    low_stock_products = Product.query.filter(
        Product.quantity <= Product.low_stock_threshold
    ).all()

    # Get total products count
    total_products = Product.query.count()

    # Get total stock value
    total_stock_value = sum(p.price * p.quantity for p in Product.query.all())

    # Get total stock cost
    total_stock_cost = sum(p.cost * p.quantity for p in Product.query.all())

    # Get potential profit if all stock is sold
    potential_profit = total_stock_value - total_stock_cost

    return render_template('owner_dashboard.html', title='Owner Dashboard',
                          daily_sales=daily_sales,
                          top_products=top_products,
                          low_stock_products=low_stock_products,
                          total_products=total_products,
                          total_stock_value=total_stock_value,
                          total_stock_cost=total_stock_cost,
                          potential_profit=potential_profit)

@bp.route('/api/sales_data')
@login_required
def api_sales_data():
    days = request.args.get('days', 30, type=int)
    daily_sales = get_sales_data(days=days)
    return jsonify(daily_sales)

@bp.route('/api/products')
@login_required
def api_products():
    products = Product.query.all()
    return jsonify([p.to_dict() for p in products])

@bp.route('/api/sales')
@login_required
def api_sales():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    sales = Sale.query.order_by(Sale.date.desc()).paginate(
        page=page, per_page=per_page, error_out=False)

    return jsonify({
        'sales': [s.to_dict() for s in sales.items],
        'total': sales.total,
        'pages': sales.pages,
        'current_page': sales.page
    })

@bp.route('/send_weekly_report')
@login_required
def send_weekly_report_route():
    if not current_user.is_owner():
        flash('Access denied. Owner privileges required.')
        return redirect(url_for('main.dashboard'))

    if send_weekly_report():
        flash('Weekly report sent successfully')
    else:
        flash('Failed to send weekly report')

    return redirect(url_for('main.owner_dashboard'))