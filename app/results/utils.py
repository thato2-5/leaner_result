import pandas as pd
from io import BytesIO
from flask import send_file
from app.models import Result, Subject, User

'''
def export_results_to_excel(results):
    data = []
    for result in results:
        data.append({
            'Student': f"{result.student.first_name} {result.student.last_name}",
            'Student ID': result.student_id,
            'Subject': result.subject.name,
            'Subject Code': result.subject.code,
            'Score': result.score,
            'Grade': result.grade,
            'Term': result.term,
            'Academic Year': result.academic_year,
            'Date Recorded': result.date_recorded.strftime('%Y-%m-%d'),
            'Recorded By': f"{result.recorder.first_name} {result.recorder.last_name}",
            'Comments': result.comments
        })
    
    df = pd.DataFrame(data)
    output = BytesIO()
    writer = pd.ExcelWriter(output, engine='xlsxwriter')
    df.to_excel(writer, sheet_name='Results', index=False)
    writer.save()
    output.seek(0)
    
    return output
'''

def export_results_to_excel(results):
    data = []
    for result in results:
        data.append({
            'Student': f"{result.student.first_name} {result.student.last_name}",
            'Student ID': result.student_id,
            'Subject': result.subject.name,
            'Subject Code': result.subject.code,
            'Score': result.score,
            'Grade': result.grade,
            'Term': result.term,
            'Academic Year': result.academic_year,
            'Date Recorded': result.date_recorded.strftime('%Y-%m-%d'),
            'Recorded By': f"{result.recorder.first_name} {result.recorder.last_name}",
            'Comments': result.comments
        })
    
    df = pd.DataFrame(data)
    output = BytesIO()
    
    # Create Excel writer with engine
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, sheet_name='Results', index=False)
        # No need to call save() or close() explicitly when using 'with'
    
    output.seek(0)
    return output
    
def calculate_statistics(results):
    if not results:
        return None
    
    scores = [result.score for result in results]
    stats = {
        'count': len(scores),
        'average': sum(scores) / len(scores),
        'max': max(scores),
        'min': min(scores),
        'pass_rate': len([s for s in scores if s >= 60]) / len(scores) * 100
    }
    
    return stats

