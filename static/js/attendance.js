// Attendance page JavaScript

let stream = null;
let capturedImage = null;

const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const preview = document.getElementById('preview');
const previewImage = document.getElementById('previewImage');
const startCameraBtn = document.getElementById('startCamera');
const scanBtn = document.getElementById('scanBtn');
const retryBtn = document.getElementById('retryBtn');
const fileInput = document.getElementById('fileInput');
const scanOverlay = document.getElementById('scanOverlay');
const statusCard = document.getElementById('statusCard');
const currentTimeElement = document.getElementById('currentTime');

// Update current time
function updateTime() {
    const now = new Date();
    const options = {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    };
    currentTimeElement.textContent = now.toLocaleDateString('en-US', options);
}

updateTime();
setInterval(updateTime, 1000);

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
        scanBtn.style.display = 'block';
        retryBtn.style.display = 'none';

        updateStatus('Camera Ready', 'Position your ear in the frame and click "Scan Ear"', 'info');
    } catch (error) {
        updateStatus('Camera Error', error.message, 'danger');
    }
});

// Scan ear
scanBtn.addEventListener('click', () => {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0);

    canvas.toBlob(async (blob) => {
        capturedImage = new File([blob], 'ear_scan.jpg', { type: 'image/jpeg' });
        previewImage.src = URL.createObjectURL(blob);

        // Stop camera
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
        }

        video.style.display = 'none';
        preview.style.display = 'block';
        scanBtn.style.display = 'none';
        retryBtn.style.display = 'block';

        // Show scanning animation
        scanOverlay.style.display = 'flex';

        // Process attendance
        await processAttendance(capturedImage);
    }, 'image/jpeg', 0.9);
});

// Retry scan
retryBtn.addEventListener('click', async () => {
    capturedImage = null;
    preview.style.display = 'none';
    scanOverlay.style.display = 'none';
    retryBtn.style.display = 'none';
    startCameraBtn.click();
});

// File input change
fileInput.addEventListener('change', async (e) => {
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
        scanBtn.style.display = 'none';
        retryBtn.style.display = 'block';
        scanOverlay.style.display = 'flex';

        // Process attendance
        await processAttendance(capturedImage);
    }
});

// Process attendance
async function processAttendance(imageFile) {
    const processingModal = new bootstrap.Modal(document.getElementById('processingModal'));
    processingModal.show();

    const formData = new FormData();
    formData.append('ear_image', imageFile);

    try {
        const response = await fetch('/api/mark_attendance', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        processingModal.hide();
        scanOverlay.style.display = 'none';

        if (data.success) {
            showSuccessModal(data);
            updateStatus(
                'Success!',
                `Welcome ${data.user.name}! Attendance marked successfully.`,
                'success'
            );
        } else {
            showErrorModal(data.message);
            updateStatus(
                'Recognition Failed',
                data.message || 'No matching user found. Please try again.',
                'danger'
            );
        }
    } catch (error) {
        processingModal.hide();
        scanOverlay.style.display = 'none';
        showErrorModal('Error: ' + error.message);
        updateStatus('Error', error.message, 'danger');
    }
}

// Show success modal
function showSuccessModal(data) {
    const modal = new bootstrap.Modal(document.getElementById('successModal'));
    const userInfo = document.getElementById('userInfo');
    const confidenceMeter = document.getElementById('confidenceMeter');
    const successTitle = document.getElementById('successTitle');

    successTitle.textContent = data.action === 'check-in' ? 'Check-In Successful!' : 'Check-Out Successful!';

    userInfo.innerHTML = `
        <div class="mb-2">
            <strong>Name:</strong> ${data.user.name}
        </div>
        <div class="mb-2">
            <strong>Employee ID:</strong> ${data.user.employee_id}
        </div>
        <div class="mb-2">
            <strong>Action:</strong> <span class="badge bg-${data.action === 'check-in' ? 'success' : 'warning'}">${data.action.toUpperCase()}</span>
        </div>
        <div class="mb-2">
            <strong>Time:</strong> ${new Date().toLocaleTimeString()}
        </div>
    `;

    confidenceMeter.innerHTML = `
        <div class="mb-2"><strong>Recognition Confidence</strong></div>
        <div class="progress">
            <div class="progress-bar bg-success" role="progressbar" style="width: ${data.confidence}%">
                ${data.confidence}%
            </div>
        </div>
    `;

    modal.show();
}

// Show error modal
function showErrorModal(message) {
    const modal = new bootstrap.Modal(document.getElementById('errorModal'));
    const errorMessage = document.getElementById('errorMessage');
    errorMessage.textContent = message;
    modal.show();
}

// Update status card
function updateStatus(title, message, type) {
    const icons = {
        info: 'fa-info-circle',
        success: 'fa-check-circle',
        danger: 'fa-times-circle',
        warning: 'fa-exclamation-circle'
    };

    const colors = {
        info: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        success: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
        danger: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
        warning: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)'
    };

    statusCard.style.background = colors[type] || colors.info;
    statusCard.innerHTML = `
        <div class="status-icon">
            <i class="fas ${icons[type] || icons.info}"></i>
        </div>
        <h5>${title}</h5>
        <p>${message}</p>
    `;
}

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }
});
