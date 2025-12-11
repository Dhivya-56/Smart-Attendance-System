import cv2
import numpy as np
from skimage.feature import hog
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
import pickle
import os

class EarRecognition:
    def __init__(self):
        self.scaler = StandardScaler()
        self.svm_model = None
        self.ear_cascade = None
        
        # Try to load Haar Cascade for ear detection
        # If not available, we'll use alternative detection
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        if os.path.exists(cascade_path):
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
    
    def preprocess_image(self, image_path):
        """Load and preprocess the ear image"""
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                return None
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply histogram equalization
            gray = cv2.equalizeHist(gray)
            
            # Resize to standard size
            gray = cv2.resize(gray, (128, 128))
            
            # Apply Gaussian blur to reduce noise
            gray = cv2.GaussianBlur(gray, (5, 5), 0)
            
            return gray
        
        except Exception as e:
            print(f"Error preprocessing image: {e}")
            return None
    
    def detect_ear_region(self, image_path):
        """Detect and extract ear region from image"""
        try:
            img = cv2.imread(image_path)
            if img is None:
                return None
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply edge detection to find ear contours
            edges = cv2.Canny(gray, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if len(contours) > 0:
                # Find the largest contour (assuming it's the ear)
                largest_contour = max(contours, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(largest_contour)
                
                # Add some padding
                padding = 20
                x = max(0, x - padding)
                y = max(0, y - padding)
                w = min(gray.shape[1] - x, w + 2 * padding)
                h = min(gray.shape[0] - y, h + 2 * padding)
                
                # Extract ear region
                ear_region = gray[y:y+h, x:x+w]
                
                # Resize to standard size
                ear_region = cv2.resize(ear_region, (128, 128))
                
                return ear_region
            else:
                # If no contours found, use the whole image
                return cv2.resize(gray, (128, 128))
        
        except Exception as e:
            print(f"Error detecting ear region: {e}")
            return None
    
    def extract_hog_features(self, image):
        """Extract HOG (Histogram of Oriented Gradients) features"""
        try:
            # HOG parameters
            orientations = 9
            pixels_per_cell = (8, 8)
            cells_per_block = (2, 2)
            
            # Extract HOG features
            features, hog_image = hog(
                image,
                orientations=orientations,
                pixels_per_cell=pixels_per_cell,
                cells_per_block=cells_per_block,
                block_norm='L2-Hys',
                visualize=True,
                transform_sqrt=True
            )
            
            return features
        
        except Exception as e:
            print(f"Error extracting HOG features: {e}")
            return None
    
    def extract_lbp_features(self, image):
        """Extract Local Binary Pattern features as additional features"""
        try:
            # LBP parameters
            radius = 3
            n_points = 8 * radius
            
            # Simple LBP implementation
            lbp = np.zeros_like(image)
            
            for i in range(radius, image.shape[0] - radius):
                for j in range(radius, image.shape[1] - radius):
                    center = image[i, j]
                    binary_string = ''
                    
                    # Compare with neighbors
                    neighbors = [
                        image[i-radius, j-radius], image[i-radius, j], image[i-radius, j+radius],
                        image[i, j+radius], image[i+radius, j+radius], image[i+radius, j],
                        image[i+radius, j-radius], image[i, j-radius]
                    ]
                    
                    for neighbor in neighbors:
                        binary_string += '1' if neighbor >= center else '0'
                    
                    lbp[i, j] = int(binary_string, 2)
            
            # Calculate histogram
            hist, _ = np.histogram(lbp.ravel(), bins=256, range=(0, 256))
            hist = hist.astype("float")
            hist /= (hist.sum() + 1e-7)
            
            return hist
        
        except Exception as e:
            print(f"Error extracting LBP features: {e}")
            return None
    
    def extract_features(self, image_path):
        """Extract combined features from ear image"""
        try:
            # Detect and extract ear region
            ear_region = self.detect_ear_region(image_path)
            
            if ear_region is None:
                # Fallback to simple preprocessing
                ear_region = self.preprocess_image(image_path)
            
            if ear_region is None:
                return None
            
            # Extract HOG features
            hog_features = self.extract_hog_features(ear_region)
            
            if hog_features is None:
                return None
            
            # Extract LBP features
            lbp_features = self.extract_lbp_features(ear_region)
            
            if lbp_features is None:
                # Use only HOG features
                return hog_features
            
            # Combine features
            combined_features = np.concatenate([hog_features, lbp_features])
            
            return combined_features
        
        except Exception as e:
            print(f"Error extracting features: {e}")
            return None
    
    def compare_features(self, features1, features2):
        """Compare two feature vectors and return similarity score"""
        try:
            # Ensure features are numpy arrays
            features1 = np.array(features1)
            features2 = np.array(features2)
            
            # Normalize features
            features1 = features1 / (np.linalg.norm(features1) + 1e-7)
            features2 = features2 / (np.linalg.norm(features2) + 1e-7)
            
            # Calculate cosine similarity
            similarity = np.dot(features1, features2)
            
            # Convert to 0-1 range
            similarity = (similarity + 1) / 2
            
            return similarity
        
        except Exception as e:
            print(f"Error comparing features: {e}")
            return 0.0
    
    def train_svm(self, features_list, labels):
        """Train SVM classifier with collected features"""
        try:
            # Convert to numpy arrays
            X = np.array(features_list)
            y = np.array(labels)
            
            # Normalize features
            X = self.scaler.fit_transform(X)
            
            # Train SVM
            self.svm_model = SVC(kernel='rbf', C=1.0, gamma='scale', probability=True)
            self.svm_model.fit(X, y)
            
            return True
        
        except Exception as e:
            print(f"Error training SVM: {e}")
            return False
    
    def predict(self, features):
        """Predict identity using trained SVM"""
        try:
            if self.svm_model is None:
                return None, 0.0
            
            # Normalize features
            features = self.scaler.transform([features])
            
            # Predict
            prediction = self.svm_model.predict(features)[0]
            probability = self.svm_model.predict_proba(features)[0]
            confidence = max(probability)
            
            return prediction, confidence
        
        except Exception as e:
            print(f"Error predicting: {e}")
            return None, 0.0
    
    def save_model(self, filepath):
        """Save trained model to file"""
        try:
            model_data = {
                'svm_model': self.svm_model,
                'scaler': self.scaler
            }
            with open(filepath, 'wb') as f:
                pickle.dump(model_data, f)
            return True
        except Exception as e:
            print(f"Error saving model: {e}")
            return False
    
    def load_model(self, filepath):
        """Load trained model from file"""
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            self.svm_model = model_data['svm_model']
            self.scaler = model_data['scaler']
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
