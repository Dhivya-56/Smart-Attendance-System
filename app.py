from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import sqlite3
import cv2
import numpy as np
from datetime import datetime
import os
import pickle
from werkzeug.utils import secure_filename
from ear_recognition import EarRecognition
import base64

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'
app.config['UPLOAD_FOLDER'] = 'uploads/ears'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize ear recognition system
ear_recognizer = EarRecognition()

# Database initialization
def init_db():
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        employee_id TEXT UNIQUE NOT NULL,
        department TEXT,
        ear_features BLOB,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Attendance table
    c.execute('''CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        check_in TIMESTAMP,
        check_out TIMESTAMP,
        date DATE,
        status TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Admin table
    c.execute('''CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )''')
    
    # Insert default admin (password: admin123)
    c.execute("INSERT OR IGNORE INTO admins (username, password) VALUES (?, ?)", 
              ('admin', 'admin123'))
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin_login():
    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/attendance')
def attendance():
    return render_template('attendance.html')

@app.route('/api/admin/login', methods=['POST'])
def admin_login_api():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    c.execute("SELECT * FROM admins WHERE username=? AND password=?", (username, password))
    admin = c.fetchone()
    conn.close()
    
    if admin:
        session['admin_logged_in'] = True
        return jsonify({'success': True, 'message': 'Login successful'})
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/api/register', methods=['POST'])
def register_user():
    try:
        name = request.form.get('name')
        email = request.form.get('email')
        employee_id = request.form.get('employee_id')
        department = request.form.get('department')
        
        # Get the uploaded ear image
        if 'ear_image' not in request.files:
            return jsonify({'success': False, 'message': 'No image uploaded'}), 400
        
        file = request.files['ear_image']
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No image selected'}), 400
        
        # Save the image
        filename = secure_filename(f"{employee_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract ear features
        features = ear_recognizer.extract_features(filepath)
        
        if features is None:
            os.remove(filepath)
            return jsonify({'success': False, 'message': 'Could not detect ear in image'}), 400
        
        # Store in database
        conn = sqlite3.connect('attendance.db')
        c = conn.cursor()
        
        # Serialize features
        features_blob = pickle.dumps(features)
        
        c.execute('''INSERT INTO users (name, email, employee_id, department, ear_features) 
                     VALUES (?, ?, ?, ?, ?)''',
                  (name, email, employee_id, department, features_blob))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'User registered successfully'})
    
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Email or Employee ID already exists'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/mark_attendance', methods=['POST'])
def mark_attendance():
    try:
        # Get the uploaded ear image
        if 'ear_image' not in request.files:
            return jsonify({'success': False, 'message': 'No image uploaded'}), 400
        
        file = request.files['ear_image']
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No image selected'}), 400
        
        # Save temporary image
        temp_filename = secure_filename(f"temp_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg")
        temp_filepath = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)
        file.save(temp_filepath)
        
        # Extract features from uploaded image
        features = ear_recognizer.extract_features(temp_filepath)
        
        if features is None:
            os.remove(temp_filepath)
            return jsonify({'success': False, 'message': 'Could not detect ear in image'}), 400
        
        # Compare with all registered users
        conn = sqlite3.connect('attendance.db')
        c = conn.cursor()
        c.execute("SELECT id, name, employee_id, ear_features FROM users")
        users = c.fetchall()
        
        best_match = None
        best_score = 0
        
        for user in users:
            user_id, name, emp_id, stored_features_blob = user
            stored_features = pickle.loads(stored_features_blob)
            
            # Compare features
            score = ear_recognizer.compare_features(features, stored_features)
            
            if score > best_score:
                best_score = score
                best_match = (user_id, name, emp_id)
        
        # Threshold for recognition (adjust as needed)
        if best_score > 0.75:
            user_id, name, emp_id = best_match
            
            # Check if already marked attendance today
            today = datetime.now().date()
            c.execute('''SELECT id, check_in, check_out FROM attendance 
                        WHERE user_id=? AND date=?''', (user_id, today))
            attendance_record = c.fetchone()
            
            if attendance_record:
                # Update check-out time
                c.execute('''UPDATE attendance SET check_out=?, status=? 
                            WHERE id=?''', 
                         (datetime.now(), 'Present', attendance_record[0]))
                action = 'check-out'
            else:
                # Create new attendance record
                c.execute('''INSERT INTO attendance (user_id, check_in, date, status) 
                            VALUES (?, ?, ?, ?)''',
                         (user_id, datetime.now(), today, 'Present'))
                action = 'check-in'
            
            conn.commit()
            conn.close()
            os.remove(temp_filepath)
            
            return jsonify({
                'success': True,
                'message': f'Attendance marked successfully',
                'user': {'name': name, 'employee_id': emp_id},
                'action': action,
                'confidence': round(best_score * 100, 2)
            })
        else:
            conn.close()
            os.remove(temp_filepath)
            return jsonify({'success': False, 'message': 'No matching user found'}), 404
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/attendance/records', methods=['GET'])
def get_attendance_records():
    try:
        date = request.args.get('date', datetime.now().date())
        
        conn = sqlite3.connect('attendance.db')
        c = conn.cursor()
        c.execute('''SELECT u.name, u.employee_id, u.department, 
                            a.check_in, a.check_out, a.status
                     FROM attendance a
                     JOIN users u ON a.user_id = u.id
                     WHERE a.date = ?
                     ORDER BY a.check_in DESC''', (date,))
        
        records = c.fetchall()
        conn.close()
        
        attendance_list = []
        for record in records:
            attendance_list.append({
                'name': record[0],
                'employee_id': record[1],
                'department': record[2],
                'check_in': record[3],
                'check_out': record[4],
                'status': record[5]
            })
        
        return jsonify({'success': True, 'records': attendance_list})
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/users', methods=['GET'])
def get_users():
    try:
        conn = sqlite3.connect('attendance.db')
        c = conn.cursor()
        c.execute("SELECT id, name, email, employee_id, department, created_at FROM users")
        users = c.fetchall()
        conn.close()
        
        user_list = []
        for user in users:
            user_list.append({
                'id': user[0],
                'name': user[1],
                'email': user[2],
                'employee_id': user[3],
                'department': user[4],
                'created_at': user[5]
            })
        
        return jsonify({'success': True, 'users': user_list})
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize database
    init_db()
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)
