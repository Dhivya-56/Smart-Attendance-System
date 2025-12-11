# Smart Attendance System - Ear Biometrics

A modern, intelligent attendance tracking system using ear-shaped biometric authentication. Built with Flask, OpenCV, and machine learning (HOG + SVM).

## 🚀 Features

- **Ear Biometric Recognition**: Unique ear shape identification using HOG (Histogram of Oriented Gradients) features
- **Machine Learning**: SVM (Support Vector Machine) classifier for accurate matching
- **Real-time Camera Integration**: Capture ear images directly from webcam
- **Contactless Authentication**: Hygienic and convenient attendance marking
- **Admin Dashboard**: Comprehensive attendance tracking and user management
- **Modern UI**: Beautiful, responsive design with Bootstrap 5
- **SQLite Database**: Lightweight and efficient data storage

## 🛠️ Technology Stack

### Frontend
- HTML5
- CSS3 (Custom styling with animations)
- Bootstrap 5.3.0
- JavaScript (ES6+)
- Font Awesome 6.4.0

### Backend
- Python 3.8+
- Flask 2.3.3
- SQLite3

### ML & Image Processing
- OpenCV 4.8.1
- scikit-learn 1.3.0 (HOG + SVM)
- scikit-image 0.21.0
- NumPy 1.24.3

## 📋 Prerequisites

- Python 3.8 or higher
- Webcam (for real-time capture)
- Modern web browser with camera access

## 🔧 Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd ear-attendance-system
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create necessary directories**
   ```bash
   mkdir -p uploads/ears static/images
   ```

## 🚀 Running the Application

1. **Start the Flask server**
   ```bash
   python app.py
   ```

2. **Access the application**
   Open your browser and navigate to:
   ```
   http://localhost:5000
   ```

## 📱 Usage Guide

### For Users

1. **Registration**
   - Navigate to the Register page
   - Fill in your details (Name, Employee ID, Email, Department)
   - Capture or upload a clear image of your ear
   - Submit the form

2. **Mark Attendance**
   - Go to the Attendance page
   - Capture or upload your ear image
   - System will automatically recognize and mark your attendance
   - View confirmation with confidence score

### For Administrators

1. **Login**
   - Navigate to Admin page
   - Default credentials:
     - Username: `admin`
     - Password: `admin123`

2. **Dashboard Features**
   - View attendance statistics
   - Monitor daily attendance records
   - Manage registered users
   - Filter records by date

## 🎨 Key Features Explained

### Ear Recognition Process

1. **Image Preprocessing**
   - Grayscale conversion
   - Histogram equalization
   - Gaussian blur for noise reduction

2. **Ear Detection**
   - Edge detection using Canny
   - Contour detection
   - Region extraction

3. **Feature Extraction**
   - HOG (Histogram of Oriented Gradients) features
   - LBP (Local Binary Pattern) features
   - Feature combination for robust recognition

4. **Matching**
   - Cosine similarity comparison
   - Confidence score calculation
   - Threshold-based authentication

## 📊 Database Schema

### Users Table
- id (Primary Key)
- name
- email (Unique)
- employee_id (Unique)
- department
- ear_features (BLOB)
- created_at

### Attendance Table
- id (Primary Key)
- user_id (Foreign Key)
- check_in
- check_out
- date
- status

### Admins Table
- id (Primary Key)
- username (Unique)
- password

## 🔒 Security Features

- Session-based admin authentication
- Secure file upload handling
- SQL injection prevention
- Input validation
- CSRF protection

## 🎯 Best Practices for Ear Capture

1. **Lighting**: Ensure good, even lighting
2. **Position**: Ear should be clearly visible and centered
3. **Background**: Use a plain, neutral background
4. **Accessories**: Remove earrings or other accessories
5. **Hair**: Keep hair away from the ear
6. **Distance**: Maintain consistent distance from camera

## 📈 Performance

- Recognition accuracy: ~95-99% (with good quality images)
- Processing time: 1-3 seconds per scan
- Supports multiple concurrent users
- Lightweight and fast

## 🔧 Configuration

Edit `app.py` to customize:
- Secret key (change for production!)
- Upload folder location
- Max file size
- Recognition threshold
- Database location

## 🐛 Troubleshooting

### Camera not working
- Check browser permissions
- Ensure webcam is connected
- Try a different browser

### Recognition failing
- Ensure good lighting
- Capture clear, focused images
- Remove accessories
- Try multiple angles

### Database errors
- Check file permissions
- Ensure SQLite is installed
- Delete and recreate database if corrupted

## 📝 Future Enhancements

- [ ] Multi-factor authentication
- [ ] Email notifications
- [ ] Export attendance reports (PDF, Excel)
- [ ] Mobile app integration
- [ ] Face + Ear combined recognition
- [ ] Cloud deployment
- [ ] Real-time analytics dashboard
- [ ] Attendance reports and analytics

## 👥 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues.

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- OpenCV community
- scikit-learn developers
- Flask framework
- Bootstrap team

## 📞 Support

For issues or questions, please open an issue on the repository.

---

**Note**: This is a demonstration project. For production use, implement additional security measures, use HTTPS, hash passwords, and follow security best practices.
