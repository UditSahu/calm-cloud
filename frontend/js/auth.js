// Authentication state management
function checkAuthState() {
    const authToken = localStorage.getItem('authToken');
    const userEmail = localStorage.getItem('userEmail');
    const userRole = localStorage.getItem('userRole');
    
    // Get all login buttons
    const loginButtons = document.querySelectorAll('.login-btn');
    
    if (authToken && userEmail) {
        // User is logged in - replace login buttons with appropriate dashboard button
        const dashboardUrl = userRole === 'admin' ? 'admin.html' : 'dashboard.html';
        const dashboardText = userRole === 'admin' ? 'Admin Panel' : 'Dashboard';
        const dashboardIcon = userRole === 'admin' ? 'fas fa-shield-alt' : 'fas fa-tachometer-alt';
        
        loginButtons.forEach(button => {
            button.href = dashboardUrl;
            button.innerHTML = `<i class="${dashboardIcon}"></i> ${dashboardText}`;
            button.classList.remove('login-btn');
            button.classList.add('dashboard-btn');
            button.style.background = userRole === 'admin' ? 
                'linear-gradient(135deg, #dc2626, #b91c1c)' : 
                'linear-gradient(135deg, #667eea, #764ba2)';
            button.style.color = 'white';
        });
    } else {
        // User is not logged in - ensure login buttons are correct
        loginButtons.forEach(button => {
            button.href = 'login.html';
            button.innerHTML = 'Login';
            button.classList.add('login-btn');
            button.classList.remove('dashboard-btn');
            button.style.background = '';
            button.style.color = '';
        });
    }
}

// Check auth state when page loads
document.addEventListener('DOMContentLoaded', checkAuthState);

// Function to logout user
function logout() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('userEmail');
    localStorage.removeItem('userRole');
    localStorage.removeItem('userName');
    localStorage.removeItem('userId');
    window.location.href = 'login.html';
}

// Function to redirect to appropriate dashboard based on role
function redirectToDashboard() {
    const userRole = localStorage.getItem('userRole');
    if (userRole === 'admin') {
        window.location.href = 'admin.html';
    } else {
        window.location.href = 'dashboard.html';
    }
}

// Function to check if user has admin role
function isAdmin() {
    return localStorage.getItem('userRole') === 'admin';
}

// Function to get current user info
function getCurrentUser() {
    return {
        id: localStorage.getItem('userId'),
        email: localStorage.getItem('userEmail'),
        name: localStorage.getItem('userName'),
        role: localStorage.getItem('userRole'),
        token: localStorage.getItem('authToken')
    };
}
