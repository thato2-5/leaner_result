from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    users = db.relationship('User', backref='role', lazy='dynamic')
    permissions = db.Column(db.Integer)

    def __repr__(self):
        return f'<Role {self.name}>'

    @staticmethod
    def insert_roles():
        roles = {
            'Student': ['view_results'],
            'Teacher': ['view_results', 'add_results', 'edit_results'],
            'Admin': ['view_results', 'add_results', 'edit_results', 'delete_results', 'manage_users']
        }
        
        for r in roles:
            role = Role.query.filter_by(name=r).first()
            if role is None:
                role = Role(name=r)
            role.reset_permissions()
            for perm in roles[r]:
                role.add_permission(perm)
            db.session.add(role)
        db.session.commit()

    def add_permission(self, perm):
        if not self.has_permission(perm):
            self.permissions += Permission.get_permission_value(perm)

    def remove_permission(self, perm):
        if self.has_permission(perm):
            self.permissions -= Permission.get_permission_value(perm)

    def reset_permissions(self):
        self.permissions = 0

    def has_permission(self, perm):
        return self.permissions & Permission.get_permission_value(perm) == Permission.get_permission_value(perm)

class Permission:
    VIEW_RESULTS = 1
    ADD_RESULTS = 2
    EDIT_RESULTS = 4
    DELETE_RESULTS = 8
    MANAGE_USERS = 16

    @staticmethod
    def get_permission_value(perm_name):
        return getattr(Permission, perm_name.upper())

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(64), unique=True, index=True)
    username = db.Column(db.String(64), unique=True, index=True)
    password_hash = db.Column(db.String(128))
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    confirmed = db.Column(db.Boolean, default=False)
    first_name = db.Column(db.String(64))
    last_name = db.Column(db.String(64))
    
    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        if self.role is None:
            if self.email == current_app.config['ADMINS'][0]:
                self.role = Role.query.filter_by(name='Admin').first()
            if self.role is None:
                self.role = Role.query.filter_by(name='Student').first()

    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')

    @password.setter
    def password(self, password):
        self.password_hash = generate_password_hash(password)

    def verify_password(self, password):
        return check_password_hash(self.password_hash, password)

    def can(self, perm):
        return self.role is not None and self.role.has_permission(perm)

    def is_admin(self):
        return self.can('manage_users')

    def __repr__(self):
        return f'<User {self.username}>'

