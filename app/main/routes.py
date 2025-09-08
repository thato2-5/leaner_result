from flask import render_template
from flask_login import login_required, current_user
from . import main

from app.models import User, Result, Subject  # etc.
from app.extensions import db

@main.route('/')
def index():
    if current_user.is_authenticated:
        return render_template('main/index.html', user=current_user)
    return render_template('main/index.html')

@main.route('/profile')
@login_required
def profile():
    return render_template('main/profile.html', user=current_user)

