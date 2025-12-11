// Admin dashboard JavaScript

const logoutBtn = document.getElementById('logoutBtn');
const dateFilter = document.getElementById('dateFilter');
const filterBtn = document.getElementById('filterBtn');
const attendanceTableBody = document.getElementById('attendanceTableBody');
const usersTableBody = document.getElementById('usersTableBody');

// Set default date to today
dateFilter.valueAsDate = new Date();

// Load initial data
loadDashboardStats();
loadAttendanceRecords();
loadUsers();

// Logout
logoutBtn.addEventListener('click', () => {
    if (confirm('Are you sure you want to logout?')) {
        window.location.href = '/admin';
    }
});

// Filter attendance
filterBtn.addEventListener('click', () => {
    loadAttendanceRecords();
});

// Load dashboard statistics
async function loadDashboardStats() {
    try {
        const usersResponse = await fetch('/api/users');
        const usersData = await usersResponse.json();

        const attendanceResponse = await fetch(`/api/attendance/records?date=${dateFilter.value}`);
        const attendanceData = await attendanceResponse.json();

        if (usersData.success) {
            document.getElementById('totalUsers').textContent = usersData.users.length;
        }

        if (attendanceData.success) {
            const presentCount = attendanceData.records.length;
            const totalUsers = usersData.users.length;
            const absentCount = totalUsers - presentCount;
            const attendanceRate = totalUsers > 0 ? ((presentCount / totalUsers) * 100).toFixed(1) : 0;

            document.getElementById('presentToday').textContent = presentCount;
            document.getElementById('absentToday').textContent = absentCount;
            document.getElementById('attendanceRate').textContent = attendanceRate + '%';
        }
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load attendance records
async function loadAttendanceRecords() {
    try {
        attendanceTableBody.innerHTML = `
            <tr>
                <td colspan="6" class="text-center">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                </td>
            </tr>
        `;

        const response = await fetch(`/api/attendance/records?date=${dateFilter.value}`);
        const data = await response.json();

        if (data.success) {
            if (data.records.length === 0) {
                attendanceTableBody.innerHTML = `
                    <tr>
                        <td colspan="6" class="text-center text-muted">
                            <i class="fas fa-inbox fa-3x mb-3 d-block"></i>
                            No attendance records found for this date
                        </td>
                    </tr>
                `;
            } else {
                attendanceTableBody.innerHTML = data.records.map(record => `
                    <tr>
                        <td><strong>${record.employee_id}</strong></td>
                        <td>${record.name}</td>
                        <td><span class="badge bg-info">${record.department}</span></td>
                        <td>${formatTime(record.check_in)}</td>
                        <td>${record.check_out ? formatTime(record.check_out) : '<span class="text-muted">Not yet</span>'}</td>
                        <td><span class="badge bg-success">${record.status}</span></td>
                    </tr>
                `).join('');
            }

            // Update stats
            loadDashboardStats();
        }
    } catch (error) {
        console.error('Error loading attendance:', error);
        attendanceTableBody.innerHTML = `
            <tr>
                <td colspan="6" class="text-center text-danger">
                    Error loading attendance records
                </td>
            </tr>
        `;
    }
}

// Load users
async function loadUsers() {
    try {
        usersTableBody.innerHTML = `
            <tr>
                <td colspan="6" class="text-center">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                </td>
            </tr>
        `;

        const response = await fetch('/api/users');
        const data = await response.json();

        if (data.success) {
            if (data.users.length === 0) {
                usersTableBody.innerHTML = `
                    <tr>
                        <td colspan="6" class="text-center text-muted">
                            <i class="fas fa-users-slash fa-3x mb-3 d-block"></i>
                            No users registered yet
                        </td>
                    </tr>
                `;
            } else {
                usersTableBody.innerHTML = data.users.map(user => `
                    <tr>
                        <td>${user.id}</td>
                        <td><strong>${user.employee_id}</strong></td>
                        <td>${user.name}</td>
                        <td>${user.email}</td>
                        <td><span class="badge bg-primary">${user.department}</span></td>
                        <td>${formatDate(user.created_at)}</td>
                    </tr>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading users:', error);
        usersTableBody.innerHTML = `
            <tr>
                <td colspan="6" class="text-center text-danger">
                    Error loading users
                </td>
            </tr>
        `;
    }
}

// Format time
function formatTime(timestamp) {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit',
        hour12: true
    });
}

// Format date
function formatDate(timestamp) {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// Auto-refresh every 30 seconds
setInterval(() => {
    loadDashboardStats();

    // Only refresh attendance if on attendance tab
    const attendanceTab = document.getElementById('attendance-tab');
    if (attendanceTab.classList.contains('active')) {
        loadAttendanceRecords();
    }
}, 30000);
