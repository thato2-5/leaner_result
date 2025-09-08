from datetime import datetime
from app import db

class Subject(db.Model):
    __tablename__ = 'subjects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    code = db.Column(db.String(10), unique=True)
    results = db.relationship('Result', backref='subject', lazy='dynamic')

    def __repr__(self):
        return f'<Subject {self.name}>'

class Result(db.Model):
    __tablename__ = 'results'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'))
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

