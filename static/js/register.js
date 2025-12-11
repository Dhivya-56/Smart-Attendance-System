// Registration page JavaScript

let stream = null;
let capturedImage = null;

const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const preview = document.getElementById('preview');
const previewImage = document.getElementById('previewImage');
const startCameraBtn = document.getElementById('startCamera');
const captureBtn = document.getElementById('captureBtn');
const retakeBtn = document.getElementById('retakeBtn');
const fileInput = document.getElementById('fileInput');
const registrationForm = document.getElementById('registrationForm');
const alertContainer = document.getElementById('alertContainer');

// Start camera
startCameraBtn.addEventListener('click', async () => {
    try {
        stream = await navigator.mediaDevices.getUserMedia({
            video: {
                width: { ideal: 1280 },
                height: { ideal: 720 }
            }
        });
        video.srcObject = stream;
        video.style.display = 'block';
        preview.style.display = 'none';
        startCameraBtn.style.display = 'none';
        captureBtn.style.display = 'block';
        retakeBtn.style.display = 'none';
    } catch (error) {
        showAlert('Error accessing camera: ' + error.message, 'danger');
    }
});

// Capture image
captureBtn.addEventListener('click', () => {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0);

    canvas.toBlob((blob) => {
        capturedImage = new File([blob], 'ear_capture.jpg', { type: 'image/jpeg' });
        previewImage.src = URL.createObjectURL(blob);

        // Stop camera
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
        }

        video.style.display = 'none';
        preview.style.display = 'block';
        captureBtn.style.display = 'none';
        retakeBtn.style.display = 'block';
    }, 'image/jpeg', 0.9);
});

// Retake image
retakeBtn.addEventListener('click', async () => {
    capturedImage = null;
    preview.style.display = 'none';
    retakeBtn.style.display = 'none';
    startCameraBtn.click();
});

// File input change
fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        capturedImage = file;
        previewImage.src = URL.createObjectURL(file);

        // Stop camera if running
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
        }

        video.style.display = 'none';
        preview.style.display = 'block';
        startCameraBtn.style.display = 'none';
        captureBtn.style.display = 'none';
        retakeBtn.style.display = 'block';
    }
});

// Form submission
registrationForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    if (!capturedImage) {
        showAlert('Please capture or upload an ear image', 'warning');
        return;
    }

    const formData = new FormData(registrationForm);
    formData.set('ear_image', capturedImage);

    // Show loading modal
    const loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));
    loadingModal.show();

    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        loadingModal.hide();

        if (data.success) {
            showAlert('Registration successful! You can now mark attendance.', 'success');
            registrationForm.reset();
            capturedImage = null;
            preview.style.display = 'none';
            retakeBtn.style.display = 'none';
            startCameraBtn.style.display = 'block';

            // Redirect after 2 seconds
            setTimeout(() => {
                window.location.href = '/attendance';
            }, 2000);
        } else {
            showAlert(data.message || 'Registration failed', 'danger');
        }
    } catch (error) {
        loadingModal.hide();
        showAlert('Error: ' + error.message, 'danger');
    }
});

// Show alert function
function showAlert(message, type) {
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    alertContainer.innerHTML = '';
    alertContainer.appendChild(alert);

    // Auto dismiss after 5 seconds
    setTimeout(() => {
        alert.remove();
    }, 5000);
}

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }
});
