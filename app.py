from flask import Flask, render_template, request, redirect, url_for, session, flash
import database as db
import os
from werkzeug.utils import secure_filename
from datetime import datetime
from dataset import create_dataset
from recognition import Recognise
from recognition2 import Recognise2
import telepot
import requests

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Initialize database
db.init_db()

# Configuration
UPLOAD_FOLDER = 'static/uploads/study_materials'
ALLOWED_EXTENSIONS = {
    'pdf': ['pdf'],
    'video': ['mp4', 'avi', 'mov', 'mkv'],
    'audio': ['mp3', 'wav', 'ogg', 'm4a']
}
MAX_FILE_SIZES = {
    'pdf': 10 * 1024 * 1024,  # 10MB
    'video': 100 * 1024 * 1024,  # 100MB
    'audio': 50 * 1024 * 1024  # 50MB
}

# Login required decorator
def login_required(f):
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename, material_type):
    """Check if file extension is allowed for the material type"""
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS.get(material_type, [])

@app.route('/upload_material', methods=['GET', 'POST'])
def upload_material():
    if request.method == 'POST':
        # Get form data
        title = request.form['title']
        description = request.form['description']
        subject = request.form['subject']
        branch = request.form['branch']
        semester = request.form['semester']
        material_type = request.form['material_type']
        
        # Check if file was uploaded
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return render_template('upload_material.html')
        
        file = request.files['file']
        
        if file.filename == '':
            flash('No file selected', 'error')
            return render_template('upload_material.html')
        
        # Validate file
        if not allowed_file(file.filename, material_type):
            flash(f'Invalid file type for {material_type.upper()}', 'error')
            return render_template('upload_material.html')
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > MAX_FILE_SIZES.get(material_type, 0):
            flash(f'File too large. Maximum size for {material_type} is {MAX_FILE_SIZES[material_type] // (1024*1024)}MB', 'error')
            return render_template('upload_material.html')
        
        # Save file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = secure_filename(f"{timestamp}_{file.filename}")
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        
        try:
            file.save(file_path)
            
            # Save to database
            success = db.add_study_material(
                title=title,
                description=description,
                subject=subject,
                branch=branch,
                semester=int(semester),
                material_type=material_type,
                file_path=file_path,
                file_name=filename,
                file_size=file_size
            )
            
            if success:
                flash('Study material uploaded successfully!', 'success')
                return redirect('/upload_material')
            else:
                flash('Error saving to database', 'error')
                # Remove the uploaded file if database save failed
                if os.path.exists(file_path):
                    os.remove(file_path)
                
        except Exception as e:
            flash(f'Error uploading file: {str(e)}', 'error')
    
    return render_template('upload_material.html')

@app.route('/study_materials')
def study_materials():
    """Display all study materials with optional filtering"""
    branch = request.args.get('branch')
    semester = request.args.get('semester')
    subject = request.args.get('subject')
    print(branch, semester, subject)
    materials = db.get_study_materials(branch=branch, semester=semester, subject=subject)
    
    return render_template('study_materials.html', materials=materials)

@app.route('/delete_material/<int:material_id>')
def delete_material(material_id):
    """Delete study material"""
    conn = db.get_db_connection()
    material = conn.execute('SELECT * FROM study_materials WHERE id = ?', (material_id,)).fetchone()
    
    if material:
        # Delete file from filesystem
        if os.path.exists(material['file_path']):
            os.remove(material['file_path'])
        
        # Delete from database
        conn.execute('DELETE FROM study_materials WHERE id = ?', (material_id,))
        conn.commit()
        flash('Study material deleted successfully', 'success')
    else:
        flash('Material not found', 'error')
    
    conn.close()
    return redirect('/study_materials')

# Routes
@app.route('/')
def index():
    return render_template('index.html')

# Routes
@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username =='admin' and password == 'admin123':
            session['logged_in'] = True
            session['username'] = username
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid credentials. Please try again.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return render_template('index.html')

@app.route('/addstudent', methods=['GET', 'POST'])
@login_required
def addstudent():
    if request.method == 'POST':
        name = request.form['name']
        usn = request.form['usn'].upper()
        phone = request.form['phone']
        email = request.form['email']
        branch = request.form['branch']
        semester = request.form['semester']
        
        create_dataset(usn)
        success = db.add_student(name, usn, phone, email, branch, semester)
        
        if success:
            flash('Student added successfully!', 'success')
        else:
            flash('USN already exists. Please use a different USN.', 'danger')
        
        return redirect(url_for('addstudent'))
    
    return render_template('addstudent.html')

@app.route('/students')
@login_required
def students():
    students = db.get_all_students()
    return render_template('students.html', students=students)

@app.route('/get_notice_data')
def get_notice_data():
    try:
        TOKEN = "7965108887:AAFSHK2cqhF7Zkuxzv3MGKWooXJtjkUhaac"
        bot = telepot.Bot(TOKEN)
        url = f"https://api.telegram.org/bot{TOKEN}/getUpdates?offset=-1"
        message = requests.get(url).json()

        try:
            text = message['result'][0]['message']['text']
            return {'type': 'text', 'content': text}
        except:
            file_id = message['result'][0]['message']['photo'][0]['file_id']
            bot.download_file(file_id, 'static/image2.jpg')
            return {'type': 'image', 'content': 'static/image2.jpg'}
    except:
        return {'type': 'text', 'content': 'WELCOME'}
    
@app.route('/notice')
def notice():      
    return render_template('notice.html')
    
@app.route('/delete_student/<usn>')
@login_required
def delete_student(usn):
    db.delete_student(usn)
    flash('Student deleted successfully!', 'success')
    return redirect(url_for('students'))

@app.route('/student')
def student():
    name = Recognise2()
    if name != 'unknown':
        return render_template('study_materials.html')
    else:
        flash('Unknown person detected', 'error')
        return render_template('index.html')

@app.route('/shome')
def shome():
    return render_template('study_materials.html')

@app.route('/chatbot')
def chatbot():
    os.system("python main.py")
    return render_template('index.html')

@app.route('/recognition', methods=['GET', 'POST'])
@login_required
def recognition():
    if request.method == 'POST':
        subject = request.form['subject']
        branch = request.form['branch']
        semester = request.form['semester']
        
        # Get all students in the selected branch and semester
        students = db.get_students_by_branch_semester(branch, semester)
        
        # Simulate recognition - randomly mark some students as present
        present_students = Recognise()

        # Prepare attendance data
        today = datetime.now().strftime('%Y-%m-%d')
        attendance_data = []
        attendance_data2 = []
        for student in students:
            status = 'Present' if student['usn'] in present_students else 'Absent'
            attendance_data.append({
                'name': student['name'],
                'usn': student['usn'],
                'status': status
            })
            
            attendance_data2.append({
                'Date': today,
                'Subject': subject,
                'Branch': branch,
                'Semester': semester,
                'Name': student['name'],
                'USN': student['usn'],
                'Status': status
            })
        
        # Save attendance to database
        db.save_attendance(today, subject, branch, semester, attendance_data)
        
        import pandas as pd
        df = pd.DataFrame(attendance_data2)
        filename = f"attendance_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.csv"
        df.to_csv(filename, index=False)
        print(f"Attendance saved to {filename}")
        
        return render_template('recognition.html', 
                              attendance=attendance_data, 
                              subject=subject, 
                              branch=branch, 
                              semester=semester,
                              date=today)
    
    return render_template('recognition.html')

@app.route('/video')
def video():
    return render_template('video.html')

@app.route('/leadership')
def leadership():
    return render_template('leadership.html')

@app.route('/gallery')
def gallery():
    return render_template('gallery.html')

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)