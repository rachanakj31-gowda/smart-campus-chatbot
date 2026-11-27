import sqlite3
import os
from datetime import datetime

def init_db():
    """Initialize the database with required tables"""
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    # Create students table
    c.execute('''CREATE TABLE IF NOT EXISTS students
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 name TEXT NOT NULL,
                 usn TEXT UNIQUE NOT NULL,
                 phone TEXT,
                 email TEXT,
                 branch TEXT,
                 semester INTEGER,
                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Create attendance table
    c.execute('''CREATE TABLE IF NOT EXISTS attendance
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 date TEXT NOT NULL,
                 subject TEXT NOT NULL,
                 branch TEXT NOT NULL,
                 semester INTEGER NOT NULL,
                 student_name TEXT NOT NULL,
                 student_usn TEXT NOT NULL,
                 status TEXT NOT NULL,
                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                 FOREIGN KEY (student_usn) REFERENCES students (usn))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS study_materials
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 title TEXT NOT NULL,
                 description TEXT,
                 subject TEXT NOT NULL,
                 branch TEXT NOT NULL,
                 semester INTEGER NOT NULL,
                 material_type TEXT NOT NULL,
                 file_path TEXT NOT NULL,
                 file_name TEXT NOT NULL,
                 file_size INTEGER,
                 uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    conn.commit()
    conn.close()

def get_db_connection():
    """Create and return a database connection"""
    conn = sqlite3.connect('attendance.db')
    conn.row_factory = sqlite3.Row
    return conn

def validate_admin(username, password):
    """Validate admin credentials"""
    conn = get_db_connection()
    admin = conn.execute('SELECT * FROM admin WHERE username = ? AND password = ?', 
                        (username, password)).fetchone()
    conn.close()
    return admin

def add_student(name, usn, phone, email, branch, semester):
    """Add a new student to the database"""
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO students (name, usn, phone, email, branch, semester) VALUES (?, ?, ?, ?, ?, ?)',
                    (name, usn, phone, email, branch, semester))
        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False
    finally:
        conn.close()
    return success

def get_all_students():
    """Retrieve all students from the database"""
    conn = get_db_connection()
    students = conn.execute('SELECT * FROM students ORDER BY name').fetchall()
    conn.close()
    return students

def delete_student(usn):
    """Delete a student by USN"""
    conn = get_db_connection()
    conn.execute('DELETE FROM students WHERE usn = ?', (usn,))
    conn.commit()
    conn.close()

def get_students_by_branch_semester(branch, semester):
    """Get students filtered by branch and semester"""
    conn = get_db_connection()
    students = conn.execute('SELECT * FROM students WHERE branch = ? AND semester = ? ORDER BY name', 
                           (branch, semester)).fetchall()
    conn.close()
    return students

def save_attendance(date, subject, branch, semester, attendance_data):
    """Save attendance records to the database"""
    conn = get_db_connection()
    for record in attendance_data:
        conn.execute('INSERT INTO attendance (date, subject, branch, semester, student_name, student_usn, status) VALUES (?, ?, ?, ?, ?, ?, ?)',
                    (date, subject, branch, semester, record['name'], record['usn'], record['status']))
    conn.commit()
    conn.close()

def get_attendance_records(date=None, subject=None, branch=None, semester=None):
    """Retrieve attendance records with optional filters"""
    conn = get_db_connection()
    
    query = 'SELECT * FROM attendance'
    params = []
    conditions = []
    
    if date:
        conditions.append('date = ?')
        params.append(date)
    if subject:
        conditions.append('subject = ?')
        params.append(subject)
    if branch:
        conditions.append('branch = ?')
        params.append(branch)
    if semester:
        conditions.append('semester = ?')
        params.append(semester)
    
    if conditions:
        query += ' WHERE ' + ' AND '.join(conditions)
    
    query += ' ORDER BY date DESC, student_name'
    
    records = conn.execute(query, params).fetchall()
    conn.close()
    return records

def add_study_material(title, description, subject, branch, semester, material_type, file_path, file_name, file_size):
    """Add a new study material to the database"""
    conn = get_db_connection()
    try:
        conn.execute('''INSERT INTO study_materials 
                       (title, description, subject, branch, semester, material_type, file_path, file_name, file_size) 
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                    (title, description, subject, branch, semester, material_type, file_path, file_name, file_size))
        conn.commit()
        success = True
    except Exception as e:
        print(f"Error adding study material: {e}")
        success = False
    finally:
        conn.close()
    return success

def get_study_materials(branch=None, semester=None, subject=None):
    """Retrieve study materials with optional filters"""
    conn = get_db_connection()
    
    query = 'SELECT * FROM study_materials'
    params = []
    conditions = []
    
    if branch:
        conditions.append('branch = ?')
        params.append(branch)
    if semester:
        conditions.append('semester = ?')
        params.append(semester)
    if subject:
        conditions.append('subject = ?')
        params.append(subject)
    
    if conditions:
        query += ' WHERE ' + ' AND '.join(conditions)
    
    query += ' ORDER BY uploaded_at DESC'
    
    materials = conn.execute(query, params).fetchall()
    conn.close()
    return materials