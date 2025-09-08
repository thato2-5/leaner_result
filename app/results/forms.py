from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, FloatField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange
from wtforms.fields import DateField

class ResultForm(FlaskForm):
    student = SelectField('Student', coerce=int, validators=[DataRequired()])
    subject = SelectField('Subject', coerce=int, validators=[DataRequired()])
    score = FloatField('Score', validators=[DataRequired(), NumberRange(min=0, max=100)])
    term = SelectField('Term', choices=[
        ('Term 1', 'Term 1'),
        ('Term 2', 'Term 2'),
        ('Term 3', 'Term 3'),
        ('Term 4', 'Term 4')
    ], validators=[DataRequired()])
    academic_year = StringField('Academic Year', validators=[DataRequired()])
    comments = TextAreaField('Comments')
    submit = SubmitField('Submit')

class FilterForm(FlaskForm):
    student = SelectField('Student', coerce=int)
    subject = SelectField('Subject', coerce=int)
    term = SelectField('Term', choices=[
        ('', 'All'),
        ('Term 1', 'Term 1'),
        ('Term 2', 'Term 2'),
        ('Term 3', 'Term 3'),
        ('Term 4', 'Term 4')
    ])
    academic_year = StringField('Academic Year')
    submit = SubmitField('Filter')

