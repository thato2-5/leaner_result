from functools import wraps
from flask import abort, current_app
from flask_login import current_user

def permission_required(permission):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.can(permission):
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    return permission_required('manage_users')(f)

def format_date(value, format='%Y-%m-%d'):
    if value is None:
        return ''
    return value.strftime(format)

def init_app(app):
    app.jinja_env.filters['date'] = format_date

