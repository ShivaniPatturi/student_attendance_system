import pandas as pd

# Create students.xlsx
students_data = {
    'student_id': [101, 102, 103, 104],
    'name': ['Alice', 'Bob', 'Charlie', 'Diana'],
    'branch': ['CSE', 'ECE', 'CSE', 'ECE'],
    'class': [10, 10, 11, 11],
    'section': ['A', 'B', 'A', 'B'],
    'password': ['pass1', 'pass2', 'pass3', 'pass4']
}
students_df = pd.DataFrame(students_data)
students_df.to_excel('students.xlsx', index=False)

# Create attendance.xlsx
attendance_data = {
    'date': ['2023-01-01', '2023-01-01', '2023-01-01', '2023-01-01'],
    'class': [10, 10, 10, 10],
    'section': ['A', 'A', 'B', 'B'],
    'period': [1, 1, 1, 1],
    'student_id': [101, 103, 102, 104],
    'status': ['Present', 'Absent', 'Present', 'Present']
}
attendance_df = pd.DataFrame(attendance_data)
attendance_df.to_excel('attendance.xlsx', index=False)

print("students.xlsx and attendance.xlsx created successfully with new structure.")
