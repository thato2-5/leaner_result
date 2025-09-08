from app import create_app
from app.extensions import db
from app.models import User, Role, Subject, Result

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Role': Role,
        'Subject': Subject,
        'Result': Result
    }


def create_default_roles():
    pass
'''
    with app.app_context():
        # Create default roles if they don't exist
        Role.insert_roles()
        
        # Check if admin user already exists
        admin_email = app.config.get('ADMINS', ['admin@example.com'])[0]
        existing_admin = User.query.filter_by(email=admin_email).first()
        
        if not existing_admin:
            # Only create admin if it doesn't exist
            admin = User(
                email=admin_email,
                username='admin',  # Make sure this matches your sample data or is unique
                password='adminpassword',  # Change this in production!
                first_name='Admin',
                last_name='User',
                confirmed=True
            )
            db.session.add(admin)
            db.session.commit()
'''

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_default_roles()
    app.run(debug=True, host='0.0.0.0')
