/**
 * CalmCloud Configuration
 * Centralized configuration for API endpoints and app settings
 */

// Determine the API base URL based on environment
const getApiBaseUrl = () => {
    // Check if we're in development (localhost)
    if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
        return 'http://localhost:8000';
    }
    
    // For production, use the same origin
    return window.location.origin;
};

// Configuration object
window.CalmCloudConfig = {
    // API Configuration
    API_BASE_URL: getApiBaseUrl(),
    
    // API Endpoints
    ENDPOINTS: {
        AUTH: {
            LOGIN: '/api/auth/login',
            REGISTER: '/api/auth/register',
            CREATE_ADMIN: '/api/auth/create-admin-user'
        },
        USERS: {
            ME: '/api/users/me',
            LIST: '/api/users'
        },
        APPOINTMENTS: {
            CREATE: '/api/appointments',
            LIST: '/api/appointments',
            MY_APPOINTMENTS: '/api/appointments/my-appointments',
            ADMIN_LIST: '/api/admin/appointments'
        },
        ADMIN: {
            STATS: '/api/admin/stats',
            USERS: '/api/admin/users',
            APPOINTMENTS: '/api/admin/appointments',
            ACTIVITY: '/api/admin/activity'
        },
        CHAT: {
            START_SESSION: '/api/chat/start-session',
            SESSIONS: '/api/chat/sessions',
            MESSAGE: '/api/chat/sessions',
            AI_STATUS: '/api/chat/ai-status'
        },
        FORUM: {
            CATEGORIES: '/api/forum/categories',
            POSTS: '/api/forum/posts',
            REPLIES: '/api/forum/replies'
        },
        DASHBOARD: {
            ANALYTICS: '/api/dashboard/analytics'
        },
        SCREENING: {
            SUBMIT: '/api/screening/submit',
            RESULTS: '/api/screening/results'
        },
        RESOURCES: {
            LIST: '/api/resources',
            CATEGORIES: '/api/resources/categories'
        }
    },
    
    // App Settings
    SETTINGS: {
        TOKEN_KEY: 'authToken',
        USER_KEY: 'userEmail',
        ROLE_KEY: 'userRole',
        DARK_MODE_KEY: 'chatDarkMode',
        REQUEST_TIMEOUT: 30000, // 30 seconds
        RETRY_ATTEMPTS: 3
    }
};

// Helper function to build full API URL
window.buildApiUrl = (endpoint) => {
    return window.CalmCloudConfig.API_BASE_URL + endpoint;
};

// Helper function for making API requests with error handling
window.apiRequest = async (endpoint, options = {}) => {
    const url = window.buildApiUrl(endpoint);
    const token = localStorage.getItem(window.CalmCloudConfig.SETTINGS.TOKEN_KEY);
    
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
            ...(token && { 'Authorization': `Bearer ${token}` })
        },
        timeout: window.CalmCloudConfig.SETTINGS.REQUEST_TIMEOUT
    };
    
    const finalOptions = {
        ...defaultOptions,
        ...options,
        headers: {
            ...defaultOptions.headers,
            ...options.headers
        }
    };
    
    try {
        const response = await fetch(url, finalOptions);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
            return await response.json();
        }
        
        return await response.text();
    } catch (error) {
        console.error(`API Request failed for ${endpoint}:`, error);
        throw error;
    }
};

console.log('🔧 CalmCloud Config loaded:', window.CalmCloudConfig.API_BASE_URL);
