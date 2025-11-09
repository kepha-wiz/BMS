from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    # Check if owner already exists
    owner = User.query.filter_by(role='owner').first()
    if owner:
        print(f"Owner user already exists: {owner.username}")
    else:
        # Create owner user
        owner = User(username='owner', email='owner@example.com', role='owner')
        owner.set_password('password')
        db.session.add(owner)
        db.session.commit()
        print("Owner user created successfully!")
        print("Username: owner")
        print("Password: password")
        print("Please change the password after first login.")
