from datetime import datetime
from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='manager')  # 'owner' or 'manager'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_owner(self):
        return self.role == 'owner'

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), index=True)
    description = db.Column(db.String(200))
    price = db.Column(db.Float)
    cost = db.Column(db.Float)  # Cost of Goods Sold (COGS)
    quantity = db.Column(db.Integer, default=0)
    low_stock_threshold = db.Column(db.Integer, default=10)
    sales = db.relationship('Sale', backref='product', lazy='dynamic')

    @property
    def profit_margin(self):
        if self.price > 0:
            return ((self.price - self.cost) / self.price) * 100
        return 0

    @property
    def is_low_stock(self):
        return self.quantity <= self.low_stock_threshold

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'cost': self.cost,
            'quantity': self.quantity,
            'low_stock_threshold': self.low_stock_threshold,
            'profit_margin': self.profit_margin,
            'is_low_stock': self.is_low_stock
        }

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    quantity = db.Column(db.Integer)
    total_price = db.Column(db.Float)
    date = db.Column(db.DateTime, index=True, default=datetime.utcnow)

    @property
    def profit(self):
        product = Product.query.get(self.product_id)
        if product:
            return (product.price - product.cost) * self.quantity
        return 0

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product_name': self.product.name,
            'quantity': self.quantity,
            'total_price': self.total_price,
            'date': self.date.strftime('%%Y-%%m-%%d %%H:%%M:%%S'),
            'profit': self.profit
        }

@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id))
