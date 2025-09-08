import random
from datetime import datetime, timedelta
import sys
from werkzeug.security import generate_password_hash

# Create app first to avoid circular imports
from app import create_app
from app.extensions import db
from app.models import User, Role, Subject, Result

app = create_app()
app.app_context().push()

def load_sample_data():
    # Clear existing data
    db.drop_all()
    db.create_all()
    
    # Insert roles
    Role.insert_roles()
    
    # Load sample users
    users_data = [
        {
            "email": "admin@school.edu",
            "username": "admin",
            "password": "Admin123!",
            "first_name": "School",
            "last_name": "Admin",
            "role": "Admin"
        },
        {
            "email": "teacher1@school.edu",
            "username": "tjohnson",
            "password": "Teacher123!",
            "first_name": "Tom",
            "last_name": "Johnson",
            "role": "Teacher"
        },
        {
            "email": "teacher2@school.edu",
            "username": "msmith",
            "password": "Teacher123!",
            "first_name": "Mary",
            "last_name": "Smith",
            "role": "Teacher"
        },
        {
            "email": "student1@school.edu",
            "username": "jdoe",
            "password": "Student123!",
            "first_name": "John",
            "last_name": "Doe",
            "role": "Student"
        },
        {
            "email": "student2@school.edu",
            "username": "sjones",
            "password": "Student123!",
            "first_name": "Sarah",
            "last_name": "Jones",
            "role": "Student"
        },
        {
            "email": "student3@school.edu",
            "username": "mwilson",
            "password": "Student123!",
            "first_name": "Michael",
            "last_name": "Wilson",
            "role": "Student"
        },
        {
            "email": "student4@school.edu",
            "username": "lchen",
            "password": "Student123!",
            "first_name": "Lisa",
            "last_name": "Chen",
            "role": "Student"
        },
        {
            "email": "student5@school.edu",
            "username": "dpatel",
            "password": "Student123!",
            "first_name": "David",
            "last_name": "Patel",
            "role": "Student"
        }
    ]
    
    for user_data in users_data:
        role = Role.query.filter_by(name=user_data['role']).first()
        user = User(
            email=user_data['email'],
            username=user_data['username'],
            password_hash=generate_password_hash(user_data['password']),
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            role=role,
            confirmed=True
        )
        db.session.add(user)
    
    db.session.commit()
    
    # Load sample subjects
    subjects_data = [
        {"name": "Mathematics", "code": "MATH101"},
        {"name": "English Language", "code": "ENG102"},
        {"name": "Physics", "code": "PHY103"},
        {"name": "Chemistry", "code": "CHEM104"},
        {"name": "Biology", "code": "BIO105"},
        {"name": "History", "code": "HIST106"},
        {"name": "Geography", "code": "GEO107"},
        {"name": "Computer Science", "code": "CS108"}
    ]
    
    for subject_data in subjects_data:
        subject = Subject(**subject_data)
        db.session.add(subject)
    
    db.session.commit()
    
    # Load sample results
    academic_years = ["2022/2023", "2023/2024"]
    terms = ["Term 1", "Term 2", "Term 3"]
    student_ids = [user.id for user in User.query.filter(User.role.has(name='Student')).all()]
    teacher_ids = [user.id for user in User.query.filter(User.role.has(name='Teacher')).all()]
    subject_ids = [subject.id for subject in Subject.query.all()]

    results = []

    for year in academic_years:
        for term in terms:
            for student_id in student_ids:
                for subject_id in subject_ids:
                    # Random score between 40 and 100 with some variation
                    base_score = random.randint(50, 80)
                    variation = random.randint(-10, 20)
                    score = max(40, min(100, base_score + variation))
                    
                    # Slightly better performance in later terms
                    if term == "Term 2":
                        score = min(100, score + 5)
                    elif term == "Term 3":
                        score = min(100, score + 8)
                    
                    # Some students perform consistently better
                    if student_id in [student_ids[0], student_ids[3]]:  # First and fourth students
                        score = min(100, score + 10)
                    
                    # Some subjects are harder
                    if subject_id in [subject_ids[2], subject_ids[3]]:  # Physics and Chemistry
                        score = max(40, score - 5)
                    
                    # Generate random date within the term
                    if term == "Term 1":
                        date = datetime.strptime(f"01/09/{year.split('/')[0]}", "%d/%m/%Y") + timedelta(days=random.randint(0, 90))
                    elif term == "Term 2":
                        date = datetime.strptime(f"01/01/{year.split('/')[1]}", "%d/%m/%Y") + timedelta(days=random.randint(0, 90))
                    else:  # Term 3
                        date = datetime.strptime(f"01/04/{year.split('/')[1]}", "%d/%m/%Y") + timedelta(days=random.randint(0, 60))
                    
                    results.append({
                        "student_id": student_id,
                        "subject_id": subject_id,
                        "score": score,
                        "grade": "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 70 else "D" if score >= 60 else "F",
                        "term": term,
                        "academic_year": year,
                        "date_recorded": date,
                        "recorded_by": random.choice(teacher_ids),
                        "comments": random.choice([
                            None,
                            "Good performance",
                            "Needs improvement",
                            "Excellent work",
                            "Participated well in class",
                            "Should practice more"
                        ])
                    })
    
    for result_data in results:
        result = Result(
            student_id=result_data['student_id'],
            subject_id=result_data['subject_id'],
            score=result_data['score'],
            grade=result_data['grade'],
            term=result_data['term'],
            academic_year=result_data['academic_year'],
            date_recorded=result_data['date_recorded'],
            recorded_by=result_data['recorded_by'],
            comments=result_data['comments']
        )
        db.session.add(result)
    
    db.session.commit()
    
    print("Sample data loaded successfully!")

if __name__ == '__main__':
    print("Loading sample data...")
    load_sample_data()
