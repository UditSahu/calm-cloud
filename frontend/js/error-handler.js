/**
 * Global Error Handler for CalmCloud
 * Provides consistent error handling across the application
 */

// Global error handler for unhandled promise rejections
window.addEventListener('unhandledrejection', function(event) {
    console.error('Unhandled promise rejection:', event.reason);
    showErrorNotification('An unexpected error occurred. Please try again.');
    event.preventDefault();
});

// Global error handler for JavaScript errors
window.addEventListener('error', function(event) {
    console.error('JavaScript error:', event.error);
    showErrorNotification('A technical error occurred. Please refresh the page.');
});

// Enhanced fetch wrapper with retry logic
window.fetchWithRetry = async (url, options = {}, maxRetries = 3) => {
    let lastError;
    
    for (let i = 0; i <= maxRetries; i++) {
        try {
            const response = await fetch(url, {
                ...options,
                timeout: 30000 // 30 second timeout
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return response;
        } catch (error) {
            lastError = error;
            
            // Don't retry on client errors (4xx)
            if (error.message.includes('HTTP 4')) {
                throw error;
            }
            
            // Wait before retrying (exponential backoff)
            if (i < maxRetries) {
                await new Promise(resolve => setTimeout(resolve, Math.pow(2, i) * 1000));
                console.log(`Retrying request (${i + 1}/${maxRetries})...`);
            }
        }
    }
    
    throw lastError;
};

// Enhanced API request function with better error handling
window.safeApiRequest = async (endpoint, options = {}) => {
    try {
        const url = window.buildApiUrl ? window.buildApiUrl(endpoint) : endpoint;
        const token = localStorage.getItem('authToken');
        
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
                ...(token && { 'Authorization': `Bearer ${token}` })
            }
        };
        
        const finalOptions = {
            ...defaultOptions,
            ...options,
            headers: {
                ...defaultOptions.headers,
                ...options.headers
            }
        };
        
        const response = await window.fetchWithRetry(url, finalOptions);
        
        // Handle different content types
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
            return await response.json();
        }
        
        return await response.text();
        
    } catch (error) {
        console.error(`API Request failed for ${endpoint}:`, error);
        
        // Handle specific error types
        if (error.message.includes('HTTP 401')) {
            handleAuthError();
            throw new Error('Authentication required. Please log in again.');
        } else if (error.message.includes('HTTP 403')) {
            throw new Error('You do not have permission to perform this action.');
        } else if (error.message.includes('HTTP 404')) {
            throw new Error('The requested resource was not found.');
        } else if (error.message.includes('HTTP 500')) {
            throw new Error('Server error. Please try again later.');
        } else if (error.name === 'TypeError' && error.message.includes('fetch')) {
            throw new Error('Network error. Please check your connection.');
        }
        
        throw error;
    }
};

// Handle authentication errors
function handleAuthError() {
    // Clear stored auth data
    localStorage.removeItem('authToken');
    localStorage.removeItem('userEmail');
    localStorage.removeItem('userRole');
    localStorage.removeItem('userName');
    localStorage.removeItem('userId');
    
    // Show notification
    showErrorNotification('Your session has expired. Please log in again.');
    
    // Redirect to login after a short delay
    setTimeout(() => {
        window.location.href = 'login.html';
    }, 2000);
}

// Show error notification
function showErrorNotification(message, duration = 5000) {
    // Try to use existing notification system
    if (typeof showNotification === 'function') {
        showNotification(message, 'error');
        return;
    }
    
    // Fallback notification system
    const notification = document.createElement('div');
    notification.className = 'error-notification';
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #dc3545;
        color: white;
        padding: 16px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        z-index: 10000;
        max-width: 400px;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-size: 14px;
        line-height: 1.4;
        animation: slideIn 0.3s ease;
    `;
    
    notification.innerHTML = `
        <div style="display: flex; align-items: center; gap: 8px;">
            <i class="fas fa-exclamation-circle" style="font-size: 16px;"></i>
            <span>${message}</span>
            <button onclick="this.parentElement.parentElement.remove()" 
                    style="background: none; border: none; color: white; margin-left: 8px; cursor: pointer; font-size: 18px;">×</button>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Auto-remove after duration
    setTimeout(() => {
        if (notification.parentElement) {
            notification.remove();
        }
    }, duration);
}

// Show success notification
function showSuccessNotification(message, duration = 3000) {
    if (typeof showNotification === 'function') {
        showNotification(message, 'success');
        return;
    }
    
    // Fallback success notification
    const notification = document.createElement('div');
    notification.className = 'success-notification';
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #28a745;
        color: white;
        padding: 16px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        z-index: 10000;
        max-width: 400px;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-size: 14px;
        line-height: 1.4;
        animation: slideIn 0.3s ease;
    `;
    
    notification.innerHTML = `
        <div style="display: flex; align-items: center; gap: 8px;">
            <i class="fas fa-check-circle" style="font-size: 16px;"></i>
            <span>${message}</span>
            <button onclick="this.parentElement.parentElement.remove()" 
                    style="background: none; border: none; color: white; margin-left: 8px; cursor: pointer; font-size: 18px;">×</button>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        if (notification.parentElement) {
            notification.remove();
        }
    }, duration);
}

// Add CSS animation for notifications
if (!document.getElementById('notification-styles')) {
    const style = document.createElement('style');
    style.id = 'notification-styles';
    style.textContent = `
        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
    `;
    document.head.appendChild(style);
}

console.log('🛡️ Error handler loaded');
