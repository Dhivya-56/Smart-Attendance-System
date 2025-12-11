# Quick Reference Guide - Smart Attendance System

## 🚀 Quick Start

### First Time Setup
```bash
# Run the setup script
setup.bat

# Or manually:
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Running the Application
```bash
# Option 1: Use start script
start.bat

# Option 2: Manual start
venv\Scripts\activate
python app.py
```

### Access URLs
- **Home**: http://localhost:5000
- **Register**: http://localhost:5000/register
- **Attendance**: http://localhost:5000/attendance
- **Admin**: http://localhost:5000/admin

## 🔑 Default Credentials

**Admin Login**
- Username: `admin`
- Password: `admin123`

⚠️ **Important**: Change these credentials in production!

## 📸 Image Capture Tips

### For Best Results:
1. ✅ Good, even lighting
2. ✅ Clear, focused image
3. ✅ Ear centered in frame
4. ✅ Plain background
5. ✅ No earrings/accessories
6. ✅ Hair away from ear

### Common Issues:
- ❌ Too dark/bright
- ❌ Blurry image
- ❌ Ear partially visible
- ❌ Cluttered background

## 🎯 Recognition Threshold

Default: **0.75** (75% similarity)

To adjust, edit `app.py`:
```python
# Line ~150
if best_score > 0.75:  # Change this value
```

- Higher value = More strict (fewer false positives)
- Lower value = More lenient (fewer false negatives)

## 📊 API Endpoints Quick Reference

### User Endpoints
```
POST /api/register
Body: FormData {
  name, email, employee_id, department, ear_image
}

POST /api/mark_attendance
Body: FormData {
  ear_image
}
```

### Admin Endpoints
```
POST /api/admin/login
Body: JSON {
  username, password
}

GET /api/users
Returns: List of all registered users

GET /api/attendance/records?date=YYYY-MM-DD
Returns: Attendance records for specified date
```

## 🗄️ Database Location

**File**: `attendance.db` (created automatically)

### Backup Database
```bash
copy attendance.db attendance_backup.db
```

### Reset Database
```bash
del attendance.db
# Restart app to recreate
```

## 🔧 Configuration Variables

### In `app.py`:
```python
app.secret_key = 'your-secret-key'  # Change this!
app.config['UPLOAD_FOLDER'] = 'uploads/ears'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
```

### In `ear_recognition.py`:
```python
# HOG parameters (line ~60)
orientations = 9
pixels_per_cell = (8, 8)
cells_per_block = (2, 2)

# Image size (line ~30)
gray = cv2.resize(gray, (128, 128))
```

## 🐛 Troubleshooting

### Camera Not Working
```
1. Check browser permissions (allow camera access)
2. Use HTTPS (required for camera in production)
3. Try different browser (Chrome recommended)
4. Check if camera is being used by another app
```

### Recognition Failing
```
1. Improve lighting conditions
2. Capture clearer, focused images
3. Lower threshold value (0.65-0.70)
4. Re-register with better quality image
```

### Import Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Or install individually
pip install Flask opencv-python numpy scikit-image scikit-learn
```

### Database Locked
```
1. Close all connections to database
2. Restart the application
3. If persists, delete and recreate database
```

## 📁 Directory Structure

```
ear-attendance-system/
├── app.py                    ← Main application
├── ear_recognition.py        ← ML module
├── requirements.txt          ← Dependencies
├── setup.bat                 ← Setup script
├── start.bat                 ← Start script
├── templates/                ← HTML files
├── static/
│   ├── css/                  ← Stylesheets
│   └── js/                   ← JavaScript files
└── uploads/ears/             ← Uploaded images
```

## 🎨 Customization

### Change Colors
Edit `static/css/style.css`:
```css
:root {
    --primary-color: #4f46e5;      /* Main color */
    --gradient-1: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
```

### Change Logo/Branding
Edit templates and update:
- Navbar brand text
- Page titles
- Footer text

### Add New Department
Edit `templates/register.html`:
```html
<option value="NewDept">New Department</option>
```

## 📈 Performance Tips

1. **Optimize Images**
   - Resize before upload
   - Use JPEG format
   - Compress to reduce size

2. **Database**
   - Regular backups
   - Clean old records
   - Index frequently queried fields

3. **Server**
   - Use production WSGI server
   - Enable caching
   - Implement rate limiting

## 🔒 Security Checklist

- [ ] Change default admin password
- [ ] Update secret key
- [ ] Enable HTTPS in production
- [ ] Implement password hashing
- [ ] Add CSRF protection
- [ ] Validate all inputs
- [ ] Limit file upload sizes
- [ ] Regular security audits

## 📞 Getting Help

### Check Logs
```python
# Add to app.py for debugging
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Common Error Messages

| Error | Solution |
|-------|----------|
| "No module named 'cv2'" | `pip install opencv-python` |
| "Could not detect ear" | Improve image quality/lighting |
| "No matching user found" | Lower threshold or re-register |
| "Database locked" | Restart application |

## 🎓 Learning Resources

- **OpenCV**: https://opencv.org/
- **scikit-learn**: https://scikit-learn.org/
- **Flask**: https://flask.palletsprojects.com/
- **Bootstrap**: https://getbootstrap.com/

## 📝 Version History

- **v1.0** - Initial release
  - Ear biometric recognition
  - HOG + SVM implementation
  - Admin dashboard
  - SQLite database

---

**Need more help?** Check DOCUMENTATION.md for detailed technical information.
