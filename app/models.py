from .extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from datetime import datetime
from flask import current_app

# Base model that all others inherit from if needed
class BaseModel(db.Model):
    __abstract__ = True

'''
class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    # ... rest of Role model

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    # ... rest of User model
'''

class Role(BaseModel):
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

'''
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
'''

class User(UserMixin, BaseModel):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True)
    email = db.Column(db.String(64), unique=True, index=True)
    password_hash = db.Column(db.String(128))
    # ... other columns
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    confirmed = db.Column(db.Boolean, default=False)
    first_name = db.Column(db.String(64))
    last_name = db.Column(db.String(64))
    
    # Required methods for Flask-Login
    def get_id(self):
        return str(self.id)
    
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
    
    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        if self.role is None:
            # Assign Admin role if email matches config
            if self.email in current_app.config.get('ADMINS', []):
                self.role = Role.query.filter_by(name='Admin').first()
            # Default to Student role if no role assigned
            if self.role is None:
                self.role = Role.query.filter_by(name='Student').first()
    
    # Relationships
    results_received = db.relationship('Result', 
                                     foreign_keys='Result.student_id',
                                     back_populates='student',
                                     lazy='dynamic')
                                     
    results_recorded = db.relationship('Result',
                                     foreign_keys='Result.recorded_by',
                                     back_populates='recorder',
                                     lazy='dynamic')    

'''
class Subject(db.Model):
    __tablename__ = 'subjects'
    id = db.Column(db.Integer, primary_key=True)
    # ... rest of Subject model

class Result(db.Model):
    __tablename__ = 'results'
    id = db.Column(db.Integer, primary_key=True)
    # ... rest of Result model
'''
        
class Subject(db.Model):
    __tablename__ = 'subjects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    code = db.Column(db.String(10), unique=True)
    results_records = db.relationship('Result', back_populates='subject', lazy='dynamic')
    results = db.relationship('Result', back_populates='subject', lazy='dynamic')

    def __repr__(self):
        return f'<Subject {self.name}>'

'''
class Result(db.Model):
    __tablename__ = 'results'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'))
    # Use back_populates instead of conflicting backref
    subject = db.relationship('Subject', back_populates='result_records')
    student = db.relationship('User', foreign_keys=[student_id], backref='student_results')
    recorder = db.relationship('User', foreign_keys=[recorded_by], backref='recorded_results')
    score = db.Column(db.Float)
    grade = db.Column(db.String(2))
    date_recorded = db.Column(db.DateTime, default=datetime.utcnow)
    recorded_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    term = db.Column(db.String(20))
    academic_year = db.Column(db.String(20))
    comments = db.Column(db.Text)

    def __repr__(self):
        return f'<Result {self.student_id} - {self.subject_id}: {self.score}>'

    def calculate_grade(self):
        if self.score >= 90:
            return 'A'
        elif self.score >= 80:
            return 'B'
        elif self.score >= 70:
            return 'C'
        elif self.score >= 60:
            return 'D'
        else:
            return 'F'
'''

class Result(db.Model):
    __tablename__ = 'results'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'))
    score = db.Column(db.Float)
    grade = db.Column(db.String(2))
    date_recorded = db.Column(db.DateTime, default=datetime.utcnow)
    recorded_by = db.Column(db.Integer, db.ForeignKey('users.id'))  # Foreign key to User
    term = db.Column(db.String(20))
    academic_year = db.Column(db.String(20))
    comments = db.Column(db.Text)

    # Relationships
    subject = db.relationship('Subject', back_populates='results')
    student = db.relationship('User', foreign_keys=[student_id], backref='student_results')
    recorder = db.relationship('User', foreign_keys=[recorded_by], backref='recorded_results')

    def __repr__(self):
        return f'<Result {self.student_id} - {self.subject_id}: {self.score}>'

    @classmethod
    def calculate_grade(cls, score):
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
            
    def get_grade(self):
        return self.calculate_grade(self.score)
