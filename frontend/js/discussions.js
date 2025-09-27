// Discussions Page JavaScript

// Global variables
let currentPosts = [];
let filteredPosts = [];
let currentView = 'list';

// Initialize the page
document.addEventListener('DOMContentLoaded', function() {
    initializeDiscussions();
    setupEventListeners();
    loadPosts();
    updateStats();
});

// Initialize discussions functionality
function initializeDiscussions() {
    // Set up view toggle
    const viewButtons = document.querySelectorAll('.view-btn');
    viewButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const view = this.dataset.view;
            switchView(view);
        });
    });

    // Set up category cards
    const categoryCards = document.querySelectorAll('.category-card');
    categoryCards.forEach(card => {
        card.addEventListener('click', function() {
            const category = this.dataset.category;
            filterByCategory(category);
        });
    });

    // Set up mobile menu
    setupMobileMenu();
}

// Setup event listeners
function setupEventListeners() {
    // Filter inputs
    document.getElementById('categoryFilter').addEventListener('change', filterPosts);
    document.getElementById('sortFilter').addEventListener('change', sortPosts);
    document.getElementById('searchInput').addEventListener('input', searchPosts);

    // Modal close events
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('modal')) {
            closeModal(e.target.id);
        }
    });

    // Escape key to close modals
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeAllModals();
        }
    });
}

// Toggle filters section
function toggleFilters() {
    const filtersSection = document.getElementById('filtersSection');
    filtersSection.classList.toggle('active');
}

// Filter posts by category
function filterByCategory(category) {
    document.getElementById('categoryFilter').value = category;
    filterPosts();
    
    // Scroll to discussions feed
    document.querySelector('.discussions-feed').scrollIntoView({
        behavior: 'smooth'
    });
}

// Filter posts based on current filters
function filterPosts() {
    const categoryFilter = document.getElementById('categoryFilter').value;
    const searchTerm = document.getElementById('searchInput').value.toLowerCase();
    
    filteredPosts = currentPosts.filter(post => {
        const matchesCategory = !categoryFilter || post.category === categoryFilter;
        const matchesSearch = !searchTerm || 
            post.title.toLowerCase().includes(searchTerm) || 
            post.excerpt.toLowerCase().includes(searchTerm) ||
            post.author.toLowerCase().includes(searchTerm);
        
        return matchesCategory && matchesSearch;
    });
    
    sortPosts();
    renderPosts();
}

// Sort posts based on selected criteria
function sortPosts() {
    const sortBy = document.getElementById('sortFilter').value;
    
    filteredPosts.sort((a, b) => {
        switch (sortBy) {
            case 'newest':
                return new Date(b.date) - new Date(a.date);
            case 'oldest':
                return new Date(a.date) - new Date(b.date);
            case 'popular':
                return b.likes - a.likes;
            case 'replies':
                return b.replies - a.replies;
            default:
                return 0;
        }
    });
    
    renderPosts();
}

// Search posts
function searchPosts() {
    filterPosts();
}

// Clear all filters
function clearFilters() {
    document.getElementById('categoryFilter').value = '';
    document.getElementById('sortFilter').value = 'newest';
    document.getElementById('searchInput').value = '';
    
    filteredPosts = [...currentPosts];
    sortPosts();
    renderPosts();
}

// Switch between list and grid view
function switchView(view) {
    currentView = view;
    
    // Update active button
    document.querySelectorAll('.view-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-view="${view}"]`).classList.add('active');
    
    // Update container class
    const container = document.getElementById('postsContainer');
    if (view === 'grid') {
        container.classList.add('grid-view');
    } else {
        container.classList.remove('grid-view');
    }
}

// Load posts (simulate API call)
function loadPosts() {
    // Simulate loading existing posts from the HTML
    const postElements = document.querySelectorAll('.discussion-post');
    currentPosts = Array.from(postElements).map((element, index) => {
        return {
            id: index + 1,
            title: element.querySelector('.post-title').textContent,
            excerpt: element.querySelector('.post-excerpt').textContent,
            author: element.querySelector('.author-name').textContent,
            category: element.dataset.category,
            date: element.dataset.date,
            likes: parseInt(element.querySelector('.stat-item:first-child span').textContent.split(' ')[0]),
            replies: parseInt(element.querySelector('.stat-item:nth-child(2) span').textContent.split(' ')[0]),
            views: parseInt(element.querySelector('.stat-item:last-child span').textContent.split(' ')[0]),
            element: element
        };
    });
    
    filteredPosts = [...currentPosts];
    sortPosts();
}

// Render posts
function renderPosts() {
    const container = document.getElementById('postsContainer');
    
    // Clear container
    container.innerHTML = '';
    
    // Add filtered posts
    filteredPosts.forEach(post => {
        container.appendChild(post.element);
    });
    
    // Show no results message if needed
    if (filteredPosts.length === 0) {
        container.innerHTML = `
            <div class="no-results">
                <i class="fas fa-search"></i>
                <h3>No discussions found</h3>
                <p>Try adjusting your filters or search terms.</p>
                <button class="btn btn-primary" onclick="clearFilters()">
                    <i class="fas fa-refresh"></i>
                    Clear Filters
                </button>
            </div>
        `;
    }
}

// Update community stats
function updateStats() {
    // Simulate real-time stats updates
    const stats = {
        totalPosts: 247,
        activeMembers: 89,
        totalSupport: '1.2k',
        todayPosts: 12
    };
    
    document.getElementById('totalPosts').textContent = stats.totalPosts;
    document.getElementById('activeMembers').textContent = stats.activeMembers;
    document.getElementById('totalSupport').textContent = stats.totalSupport;
    document.getElementById('todayPosts').textContent = stats.todayPosts;
}

// Toggle like on a post
function toggleLike(button) {
    const post = button.closest('.discussion-post');
    const likeCount = post.querySelector('.stat-item:first-child span');
    const currentLikes = parseInt(likeCount.textContent.split(' ')[0]);
    
    if (button.classList.contains('liked')) {
        // Unlike
        button.classList.remove('liked');
        likeCount.textContent = `${currentLikes - 1} likes`;
        showNotification('Like removed', 'info');
    } else {
        // Like
        button.classList.add('liked');
        likeCount.textContent = `${currentLikes + 1} likes`;
        showNotification('Post liked! 💜', 'success');
    }
}

// Open new post modal
function openNewPostModal() {
    document.getElementById('newPostModal').classList.add('active');
    document.body.style.overflow = 'hidden';
}

// Open post detail modal
function openPostModal(button) {
    const post = button.closest('.discussion-post');
    const title = post.querySelector('.post-title').textContent;
    const author = post.querySelector('.author-name').textContent;
    const time = post.querySelector('.post-time').textContent;
    const category = post.querySelector('.post-category').textContent.trim();
    const excerpt = post.querySelector('.post-excerpt').textContent;
    const likes = post.querySelector('.stat-item:first-child span').textContent;
    const replies = post.querySelector('.stat-item:nth-child(2) span').textContent;
    const views = post.querySelector('.stat-item:last-child span').textContent;
    
    const modalContent = `
        <div class="post-meta">
            <div class="author">${author}</div>
            <div class="category">${category}</div>
            <div class="time">${time}</div>
        </div>
        
        <div class="post-content-full">
            <p>${excerpt}</p>
            <p>This is where the full post content would appear. In a real application, this would be loaded from the database with the complete post content, including any formatting, images, or other media.</p>
        </div>
        
        <div class="post-stats">
            <div class="stat">
                <i class="fas fa-heart"></i>
                <span>${likes}</span>
            </div>
            <div class="stat">
                <i class="fas fa-comment"></i>
                <span>${replies}</span>
            </div>
            <div class="stat">
                <i class="fas fa-eye"></i>
                <span>${views}</span>
            </div>
        </div>
        
        <div class="post-actions">
            <button class="btn-like" onclick="toggleLike(this)">
                <i class="fas fa-heart"></i>
                Like
            </button>
        </div>
        
        <div class="reply-section">
            <h4>Replies</h4>
            <div class="replies-list">
                <div class="reply-item">
                    <div class="reply-header">
                        <div class="reply-author">
                            <i class="fas fa-user"></i>
                            Dr. Sarah Wilson
                        </div>
                        <div class="reply-time">1 hour ago</div>
                    </div>
                    <div class="reply-content">
                        <p>Thank you for sharing this. It takes courage to open up about anxiety. Have you tried any breathing exercises or mindfulness techniques?</p>
                    </div>
                    <div class="reply-actions">
                        <button class="btn-like">
                            <i class="fas fa-heart"></i>
                            5
                        </button>
                    </div>
                </div>
                
                <div class="reply-item">
                    <div class="reply-header">
                        <div class="reply-author">
                            <i class="fas fa-user"></i>
                            Alex R.
                        </div>
                        <div class="reply-time">30 minutes ago</div>
                    </div>
                    <div class="reply-content">
                        <p>I completely understand what you're going through. What helped me was creating a pre-exam routine that I could rely on. Would you like me to share what worked for me?</p>
                    </div>
                    <div class="reply-actions">
                        <button class="btn-like">
                            <i class="fas fa-heart"></i>
                            3
                        </button>
                    </div>
                </div>
            </div>
            
            <div class="reply-form">
                <textarea class="form-textarea" placeholder="Share your thoughts and support..."></textarea>
                <button class="btn btn-primary">
                    <i class="fas fa-paper-plane"></i>
                    Post Reply
                </button>
            </div>
        </div>
    `;
    
    document.getElementById('modalPostTitle').textContent = title;
    document.getElementById('postDetailContent').innerHTML = modalContent;
    document.getElementById('postDetailModal').classList.add('active');
    document.body.style.overflow = 'hidden';
}

// Share post
function sharePost(button) {
    const post = button.closest('.discussion-post');
    const title = post.querySelector('.post-title').textContent;
    
    if (navigator.share) {
        navigator.share({
            title: `CalmCloud Discussion: ${title}`,
            text: 'Check out this discussion on CalmCloud',
            url: window.location.href
        });
    } else {
        // Fallback - copy to clipboard
        navigator.clipboard.writeText(window.location.href).then(() => {
            showNotification('Link copied to clipboard!', 'success');
        });
    }
}

// Submit new post
function submitNewPost(event) {
    event.preventDefault();
    
    const title = document.getElementById('postTitle').value;
    const category = document.getElementById('postCategory').value;
    const content = document.getElementById('postContent').value;
    const anonymous = document.getElementById('anonymousPost').checked;
    const allowReplies = document.getElementById('allowReplies').checked;
    
    // Validate form
    if (!title || !category || !content) {
        showNotification('Please fill in all required fields', 'warning');
        return;
    }
    
    // Simulate post creation
    const newPost = {
        title: title,
        category: category,
        content: content,
        author: anonymous ? 'Anonymous' : 'You',
        time: 'Just now',
        likes: 0,
        replies: 0,
        views: 1
    };
    
    // Add to posts (in real app, this would be an API call)
    addNewPostToDOM(newPost);
    
    // Close modal and reset form
    closeModal('newPostModal');
    document.getElementById('newPostForm').reset();
    
    showNotification('Discussion posted successfully! 🎉', 'success');
}

// Add new post to DOM
function addNewPostToDOM(post) {
    const postsContainer = document.getElementById('postsContainer');
    const categoryClass = post.category;
    const categoryIcon = getCategoryIcon(post.category);
    const categoryName = getCategoryName(post.category);
    
    const postHTML = `
        <article class="discussion-post" data-category="${categoryClass}" data-date="${new Date().toISOString().split('T')[0]}">
            <div class="post-header">
                <div class="author-info">
                    <div class="author-avatar">
                        <i class="fas fa-user"></i>
                    </div>
                    <div class="author-details">
                        <h4 class="author-name">${post.author}</h4>
                        <span class="post-time">${post.time}</span>
                    </div>
                </div>
                <div class="post-category ${categoryClass}">
                    <i class="${categoryIcon}"></i>
                    ${categoryName}
                </div>
            </div>
            
            <div class="post-content">
                <h3 class="post-title">${post.title}</h3>
                <p class="post-excerpt">${post.content.substring(0, 200)}${post.content.length > 200 ? '...' : ''}</p>
            </div>
            
            <div class="post-stats">
                <div class="stat-item">
                    <i class="fas fa-heart"></i>
                    <span>${post.likes} likes</span>
                </div>
                <div class="stat-item">
                    <i class="fas fa-comment"></i>
                    <span>${post.replies} replies</span>
                </div>
                <div class="stat-item">
                    <i class="fas fa-eye"></i>
                    <span>${post.views} views</span>
                </div>
            </div>
            
            <div class="post-actions">
                <button class="action-btn like-btn" onclick="toggleLike(this)">
                    <i class="fas fa-heart"></i>
                    Like
                </button>
                <button class="action-btn reply-btn" onclick="openPostModal(this)">
                    <i class="fas fa-comment"></i>
                    Reply
                </button>
                <button class="action-btn share-btn" onclick="sharePost(this)">
                    <i class="fas fa-share"></i>
                    Share
                </button>
            </div>
        </article>
    `;
    
    postsContainer.insertAdjacentHTML('afterbegin', postHTML);
    
    // Update posts array
    loadPosts();
    updateStats();
}

// Get category icon
function getCategoryIcon(category) {
    const icons = {
        'anxiety': 'fas fa-heart-pulse',
        'depression': 'fas fa-cloud-rain',
        'relationships': 'fas fa-people-group',
        'academic': 'fas fa-graduation-cap',
        'self-care': 'fas fa-spa',
        'general': 'fas fa-hands-helping'
    };
    return icons[category] || 'fas fa-comment';
}

// Get category name
function getCategoryName(category) {
    const names = {
        'anxiety': 'Anxiety & Stress',
        'depression': 'Depression Support',
        'relationships': 'Relationships',
        'academic': 'Academic Pressure',
        'self-care': 'Self Care',
        'general': 'General Support'
    };
    return names[category] || 'General';
}

// Load more posts
function loadMorePosts() {
    // Simulate loading more posts
    showNotification('Loading more discussions...', 'info');
    
    // In a real app, this would make an API call
    setTimeout(() => {
        showNotification('No more discussions to load', 'info');
    }, 1000);
}

// Close modal
function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
    document.body.style.overflow = 'auto';
}

// Close all modals
function closeAllModals() {
    document.querySelectorAll('.modal').forEach(modal => {
        modal.classList.remove('active');
    });
    document.body.style.overflow = 'auto';
}

// Show notification
function showNotification(message, type = 'info') {
    // Remove existing notifications
    document.querySelectorAll('.notification').forEach(n => n.remove());
    
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    
    const icon = type === 'success' ? 'fas fa-check-circle' : 
                 type === 'warning' ? 'fas fa-exclamation-triangle' : 
                 'fas fa-info-circle';
    
    notification.innerHTML = `
        <i class="${icon}"></i>
        <span>${message}</span>
    `;
    
    document.body.appendChild(notification);
    
    // Show notification
    setTimeout(() => notification.classList.add('show'), 100);
    
    // Hide notification after 3 seconds
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Setup mobile menu
function setupMobileMenu() {
    const hamburger = document.querySelector('.hamburger');
    const navMenu = document.querySelector('.nav-menu');
    
    if (hamburger && navMenu) {
        hamburger.addEventListener('click', function() {
            hamburger.classList.toggle('active');
            navMenu.classList.toggle('active');
        });
        
        // Close menu when clicking on a link
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', () => {
                hamburger.classList.remove('active');
                navMenu.classList.remove('active');
            });
        });
    }
}

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Add loading states
function showLoading(element) {
    element.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
    element.disabled = true;
}

function hideLoading(element, originalText) {
    element.innerHTML = originalText;
    element.disabled = false;
}

// Initialize tooltips (if needed)
function initializeTooltips() {
    // Add tooltip functionality if needed
}

// Export functions for global use
window.toggleFilters = toggleFilters;
window.filterPosts = filterPosts;
window.sortPosts = sortPosts;
window.searchPosts = searchPosts;
window.clearFilters = clearFilters;
window.toggleLike = toggleLike;
window.openNewPostModal = openNewPostModal;
window.openPostModal = openPostModal;
window.sharePost = sharePost;
window.submitNewPost = submitNewPost;
window.loadMorePosts = loadMorePosts;
window.closeModal = closeModal;
