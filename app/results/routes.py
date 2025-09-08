from flask import render_template, redirect, url_for, flash, request, jsonify, send_file, current_app
from flask_login import login_required, current_user
from . import results
from .forms import ResultForm, FilterForm
from .utils import export_results_to_excel, calculate_statistics
from datetime import datetime
from sqlalchemy import and_, or_

from app.models import User, Result, Subject  # etc.
from app.extensions import db

@results.route('/add', methods=['GET', 'POST'])
@login_required
def add_result():
    if not current_user.can('add_results'):
        flash('You do not have permission to add results.', 'danger')
        return redirect(url_for('main.index'))
    
    form = ResultForm()
    form.student.choices = [(u.id, f"{u.first_name} {u.last_name}") for u in User.query.filter_by(role_id=1).all()]
    form.subject.choices = [(s.id, s.name) for s in Subject.query.all()]
    
    if form.validate_on_submit():
        student = User.query.get(form.student.data)
        subject = Subject.query.get(form.subject.data)
        
        result = Result(
            student_id=student.id,
            subject_id=subject.id,
            score=form.score.data,
            grade=Result.calculate_grade(form.score.data),
            term=form.term.data,
            academic_year=form.academic_year.data,
            comments=form.comments.data,
            recorded_by=current_user.id
        )
        
        db.session.add(result)
        db.session.commit()
        flash('Result added successfully!', 'success')
        return redirect(url_for('results.view_results'))
    
    return render_template('results/add_result.html', form=form, title='Add Result')

'''
@results.route('/view', methods=['GET', 'POST'])
@login_required
def view_results():
    form = FilterForm()
    form.student.choices = [(0, 'All')] + [(u.id, f"{u.first_name} {u.last_name}") for u in User.query.filter_by(role_id=1).all()]
    form.subject.choices = [(0, 'All')] + [(s.id, s.name) for s in Subject.query.all()]
    
    query = Result.query
    
    # Apply RBAC - Students can only see their own results
    if current_user.role.name == 'Student':
        query = query.filter_by(student_id=current_user.id)
    elif current_user.role.name == 'Teacher':
        pass  # Teachers can see all results
    elif current_user.role.name == 'Admin':
        pass  # Admins can see all results
    
    if form.validate_on_submit():
        if form.student.data and form.student.data != 0:
            query = query.filter_by(student_id=form.student.data)
        if form.subject.data and form.subject.data != 0:
            query = query.filter_by(subject_id=form.subject.data)
        if form.term.data:
            query = query.filter_by(term=form.term.data)
        if form.academic_year.data:
            query = query.filter_by(academic_year=form.academic_year.data)
    
    results = query.order_by(Result.date_recorded.desc()).all()
    stats = calculate_statistics(results)
    
    return render_template('results/view_results.html', 
                         results=results, 
                         form=form, 
                         stats=stats,
                         title='View Results')
'''

'''
@results.route('/view', methods=['GET', 'POST'])
@login_required
def view_results():
    form = FilterForm()
    form.student.choices = [(0, 'All')] + [(u.id, f"{u.first_name} {u.last_name}") for u in User.query.filter_by(role_id=1).all()]
    form.subject.choices = [(0, 'All')] + [(s.id, s.name) for s in Subject.query.all()]

    # Start with a base query that joins the necessary relationships
    query = Result.query.options(
        db.joinedload(Result.student),
        db.joinedload(Result.subject),
        db.joinedload(Result.recorder)
    
    # Apply RBAC - Check if user has a role first
    if not current_user.role:
        flash('Your account has no role assigned. Please contact administrator.', 'danger')
        return redirect(url_for('main.index'))
        
    # Students can only see their own results
    if current_user.role.name == 'Student':
        query = query.filter_by(student_id=current_user.id)
    # Teachers and Admins can see all results
    elif current_user.role.name in ['Teacher', 'Admin']:
        pass
    
    # Rest of your view function remains the same...
    if form.validate_on_submit():
        if form.student.data and form.student.data != 0:
            query = query.filter_by(student_id=form.student.data)
        if form.subject.data and form.subject.data != 0:
            query = query.filter_by(subject_id=form.subject.data)
        if form.term.data:
            query = query.filter_by(term=form.term.data)
        if form.academic_year.data:
            query = query.filter_by(academic_year=form.academic_year.data)
    
    results = query.order_by(Result.date_recorded.desc()).all()
    stats = calculate_statistics(results)
    
    return render_template('results/view_results.html', 
                         results=results, 
                         form=form, 
                         stats=stats,
                         title='View Results')
    
    
    # Rest of your view function remains the same...
'''

@results.route('/view', methods=['GET', 'POST'])
@login_required
def view_results():
    # Check if user has a role assigned
    if not current_user.role:
        flash('Your account has no role assigned. Please contact administrator.', 'danger')
        return redirect(url_for('main.index'))

    form = FilterForm()
    form.student.choices = [(0, 'All')] + [(u.id, f"{u.first_name} {u.last_name}") 
                                      for u in User.query.filter_by(role_id=1).all()]
    form.subject.choices = [(0, 'All')] + [(s.id, s.name) for s in Subject.query.all()]
    
    query = Result.query.options(
        db.joinedload(Result.student),
        db.joinedload(Result.subject),
        db.joinedload(Result.recorder)
    )
    
        # Add pagination
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('PER_PAGE', 20)
    
    # Update your query to use paginate()
    pagination = query.order_by(Result.date_recorded.desc()).paginate(
        page=page, 
        per_page=per_page,
        error_out=False
    )
    results = pagination.items
    
    # Apply RBAC - Students can only see their own results
    if current_user.role.name == 'Student':
        query = query.filter_by(student_id=current_user.id)
    # Teachers and Admins can see all results
    elif current_user.role.name in ['Teacher', 'Admin']:
        pass
    
    if form.validate_on_submit():
        if form.student.data and form.student.data != 0:
            query = query.filter_by(student_id=form.student.data)
        if form.subject.data and form.subject.data != 0:
            query = query.filter_by(subject_id=form.subject.data)
        if form.term.data:
            query = query.filter_by(term=form.term.data)
        if form.academic_year.data:
            query = query.filter_by(academic_year=form.academic_year.data)
    
    results = query.order_by(Result.date_recorded.desc()).all()
    stats = calculate_statistics(results)
    
    return render_template('results/view_results.html', 
                         results=results, 
                         form=form, 
                         stats=stats,
                         pagination=pagination,
                         title='View Results')

@results.route('/export', methods=['GET'])
@login_required
def export_results():
    if not current_user.can('view_results'):
        flash('You do not have permission to export results.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get the same filtered results as in view_results
    student_id = request.args.get('student', 0, type=int)
    subject_id = request.args.get('subject', 0, type=int)
    term = request.args.get('term', '')
    academic_year = request.args.get('academic_year', '')
    
    query = Result.query
    
    if current_user.role.name == 'Student':
        query = query.filter_by(student_id=current_user.id)
    
    if student_id != 0:
        query = query.filter_by(student_id=student_id)
    if subject_id != 0:
        query = query.filter_by(subject_id=subject_id)
    if term:
        query = query.filter_by(term=term)
    if academic_year:
        query = query.filter_by(academic_year=academic_year)
    
    results = query.all()
    
    excel_file = export_results_to_excel(results)
    filename = f"results_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    return send_file(
        excel_file,
        as_attachment=True,
        download_name=filename,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

@results.route('/dashboard')
@login_required
def dashboard():
    if not current_user.can('view_results'):
        flash('You do not have permission to view the dashboard.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get all results the user is allowed to see
    query = Result.query
    
    if current_user.role.name == 'Student':
        query = query.filter_by(student_id=current_user.id)
    
    results = query.all()
    
    # Prepare data for charts
    subjects = Subject.query.all()
    subject_names = [s.name for s in subjects]
    subject_avg_scores = []
    
    for subject in subjects:
        subject_results = [r.score for r in results if r.subject_id == subject.id]
        if subject_results:
            avg = sum(subject_results) / len(subject_results)
        else:
            avg = 0
        subject_avg_scores.append(avg)
    
    # Term-wise performance
    terms = ['Term 1', 'Term 2', 'Term 3', 'Term 4']
    term_avg_scores = []
    
    for term in terms:
        term_results = [r.score for r in results if r.term == term]
        if term_results:
            avg = sum(term_results) / len(term_results)
        else:
            avg = 0
        term_avg_scores.append(avg)
    
    return render_template('results/dashboard.html',
                         subject_names=subject_names,
                         subject_avg_scores=subject_avg_scores,
                         terms=terms,
                         term_avg_scores=term_avg_scores,
                         title='Results Dashboard')

