from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db.create_all()
    # Seed data if tables are empty
    if User.query.count() == 0:
        admin = User(username='admin', email='admin@example.com',
                     password_hash=generate_password_hash('admin'), full_name='Admin')
        db.session.add(admin)
        db.session.commit()

    # Import seeding functions only after app context is established
    from app.data.seed_db import seed_panels, seed_batteries, seed_inverters, seed_controllers
    from app.models import SolarPanel, Battery, Inverter, ChargeController

    if SolarPanel.query.count() == 0:
        seed_panels()
    if Battery.query.count() == 0:
        seed_batteries()
    if Inverter.query.count() == 0:
        seed_inverters()
    if ChargeController.query.count() == 0:
        seed_controllers()

if __name__ == '__main__':
    app.run(debug=True)