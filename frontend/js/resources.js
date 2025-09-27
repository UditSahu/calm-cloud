// Resources Page JavaScript

// Category switching functionality
function showCategory(category) {
    console.log('Switching to category:', category);
    
    // Hide all resource grids
    document.querySelectorAll('.resources-grid').forEach(grid => {
        grid.classList.remove('active');
        grid.style.display = 'none';
    });
    
    // Remove active class from all tabs
    document.querySelectorAll('.tab-btn').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Show selected category
    const targetGrid = document.getElementById(category + '-resources');
    const targetTab = document.querySelector(`[data-category="${category}"]`);
    
    if (targetGrid) {
        targetGrid.classList.add('active');
        targetGrid.style.display = 'grid';
    }
    if (targetTab) {
        targetTab.classList.add('active');
    }
    
}

// Initialize the page with backend data loading
document.addEventListener('DOMContentLoaded', function() {
    // Load resources from backend first
    loadResourcesFromBackend();
    
    // Initialize search functionality
    initializeSearch();
});

// Load resources from backend
async function loadResourcesFromBackend() {
    try {
        const response = await fetch(buildApiUrl('/api/resources'));
        if (response.ok) {
            const resources = await response.json();
            console.log('Loaded resources from backend:', resources);
            
            // Organize resources by category and update the UI
            organizeResourcesByCategory(resources);
        } else {
            console.warn('Resources API not available, using static content');
            initializeStaticCategories();
        }
    } catch (error) {
        console.error('Error loading resources:', error);
        initializeStaticCategories();
    }
}

// Organize backend resources by category
function organizeResourcesByCategory(resources) {
    const categories = {};
    
    // Group resources by category
    resources.forEach(resource => {
        const category = resource.category.toLowerCase().replace(/\s+/g, '');
        if (!categories[category]) {
            categories[category] = [];
        }
        categories[category].push(resource);
    });
    
    // Update each category grid with real data
    Object.keys(categories).forEach(category => {
        const grid = document.getElementById(category + '-resources');
        if (grid) {
            updateResourceGrid(grid, categories[category]);
        }
    });
    
    // Show first category by default
    const firstCategory = Object.keys(categories)[0] || 'stress';
    showCategory(firstCategory);
}

// Update resource grid with backend data
function updateResourceGrid(grid, resources) {
    grid.innerHTML = resources.map(resource => `
        <div class="resource-card" data-category="${resource.category}">
            <div class="resource-icon">
                <i class="fas fa-${getResourceIcon(resource.resource_type)}"></i>
            </div>
            <div class="resource-content">
                <h3>${resource.title}</h3>
                <p>${resource.description}</p>
                <div class="resource-meta">
                    <span class="resource-type">${resource.resource_type}</span>
                    <span class="resource-views">${resource.view_count || 0} views</span>
                </div>
            </div>
            <div class="resource-actions">
                <button class="btn btn-primary" onclick="viewResource('${resource.id}', '${resource.url}')">
                    <i class="fas fa-external-link-alt"></i>
                    View Resource
                </button>
            </div>
        </div>
    `).join('');
}

// Get appropriate icon for resource type
function getResourceIcon(type) {
    const icons = {
        'article': 'file-alt',
        'video': 'play-circle',
        'podcast': 'podcast',
        'tool': 'tools',
        'guide': 'book',
        'default': 'file'
    };
    return icons[type] || icons.default;
}

// View resource and track view count
async function viewResource(resourceId, url) {
    try {
        // Track view count
        await fetch(buildApiUrl(`/api/resources/${resourceId}/view`), {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('authToken')}`
            }
        });
        
        // Open resource
        window.open(url, '_blank');
    } catch (error) {
        console.error('Error tracking resource view:', error);
        // Still open the resource even if tracking fails
        window.open(url, '_blank');
    }
}

// Fallback to static categories if backend not available
function initializeStaticCategories() {
    // Ensure all grids are hidden first
    document.querySelectorAll('.resources-grid').forEach(grid => {
        grid.classList.remove('active');
        grid.style.display = 'none';
    });
    
    // Remove active from all tabs
    document.querySelectorAll('.tab-btn').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Show stress category by default
    showCategory('stress');
}

// Save/bookmark resource functionality
function saveResource(button) {
    const icon = button.querySelector('i');
    const resourceCard = button.closest('.resource-card');
    const resourceTitle = resourceCard.querySelector('h3').textContent;
    
    if (icon.classList.contains('fas')) {
        icon.classList.remove('fas');
        icon.classList.add('far');
        button.title = 'Remove from saved';
        showNotification(`Removed "${resourceTitle}" from saved resources`, 'info');
        
        // Remove from localStorage
        removeFromSaved(resourceTitle);
    } else {
        icon.classList.remove('far');
        icon.classList.add('fas');
        button.title = 'Save resource';
        showNotification(`Saved "${resourceTitle}" to your resources`, 'success');
        
        // Add to localStorage
        addToSaved(resourceTitle);
    }
}

// Interactive resource functions
function startBreathingExercise() {
    showModal('Breathing Exercise', `
        <div class="breathing-exercise">
            <div class="breathing-circle" id="breathingCircle">
                <div class="breathing-text" id="breathingText">Get Ready</div>
            </div>
            <div class="breathing-instructions">
                <p>Follow the circle to breathe in and out</p>
                <button class="btn btn-primary" onclick="startBreathingAnimation()">Start Exercise</button>
                <button class="btn btn-outline" onclick="closeModal()">Close</button>
            </div>
        </div>
    `);
}

function startBreathingAnimation() {
    const circle = document.getElementById('breathingCircle');
    const text = document.getElementById('breathingText');
    let cycle = 0;
    const maxCycles = 5;
    
    function breatheCycle() {
        if (cycle >= maxCycles) {
            text.textContent = 'Complete!';
            setTimeout(() => {
                showNotification('Breathing exercise completed!', 'success');
                closeModal();
            }, 2000);
            return;
        }
        
        // Breathe in
        text.textContent = 'Breathe In';
        circle.style.transform = 'scale(1.5)';
        circle.style.background = 'linear-gradient(135deg, #667eea, #764ba2)';
        
        setTimeout(() => {
            // Hold
            text.textContent = 'Hold';
            
            setTimeout(() => {
                // Breathe out
                text.textContent = 'Breathe Out';
                circle.style.transform = 'scale(1)';
                circle.style.background = 'linear-gradient(135deg, #a8edea, #fed6e3)';
                
                setTimeout(() => {
                    cycle++;
                    breatheCycle();
                }, 4000);
            }, 2000);
        }, 4000);
    }
    
    breatheCycle();
}

function playAudio(type) {
    showModal('Audio Guide', `
        <div class="audio-player">
            <div class="audio-info">
                <h3>${getAudioTitle(type)}</h3>
                <p>This audio guide will help you relax and focus.</p>
            </div>
            <div class="audio-controls">
                <button class="btn btn-primary audio-btn" onclick="toggleAudio('${type}')">
                    <i class="fas fa-play"></i> Play
                </button>
                <div class="audio-progress">
                    <div class="progress-bar">
                        <div class="progress-fill" id="audioProgress"></div>
                    </div>
                    <span class="time-display">0:00 / ${getAudioDuration(type)}</span>
                </div>
            </div>
            <button class="btn btn-outline" onclick="closeModal()">Close</button>
        </div>
    `);
}

function getAudioTitle(type) {
    const titles = {
        'pmr': 'Progressive Muscle Relaxation',
        'bedtime': 'Bedtime Relaxation Routine',
        'body-scan': 'Body Scan Meditation'
    };
    return titles[type] || 'Audio Guide';
}

function getAudioDuration(type) {
    const durations = {
        'pmr': '15:00',
        'bedtime': '12:00',
        'body-scan': '18:00'
    };
    return durations[type] || '10:00';
}

function openGuide(type) {
    const guides = {
        'cognitive': {
            title: 'Cognitive Restructuring Guide',
            content: `
                <h3>Understanding Cognitive Restructuring</h3>
                <p>Cognitive restructuring is a technique that helps you identify and challenge negative thought patterns.</p>
                
                <h4>Steps to Cognitive Restructuring:</h4>
                <ol>
                    <li><strong>Identify the Thought:</strong> Notice negative or unhelpful thoughts</li>
                    <li><strong>Examine the Evidence:</strong> Look for proof for and against the thought</li>
                    <li><strong>Consider Alternatives:</strong> Think of more balanced perspectives</li>
                    <li><strong>Develop New Thoughts:</strong> Create more helpful, realistic thoughts</li>
                </ol>
                
                <h4>Common Thinking Errors:</h4>
                <ul>
                    <li>All-or-nothing thinking</li>
                    <li>Catastrophizing</li>
                    <li>Mind reading</li>
                    <li>Emotional reasoning</li>
                </ul>
            `
        },
        'communication': {
            title: 'Communication Skills Guide',
            content: `
                <h3>Effective Communication Strategies</h3>
                <p>Good communication is the foundation of healthy relationships.</p>
                
                <h4>Active Listening:</h4>
                <ul>
                    <li>Give your full attention</li>
                    <li>Avoid interrupting</li>
                    <li>Ask clarifying questions</li>
                    <li>Reflect back what you heard</li>
                </ul>
                
                <h4>Expressing Yourself:</h4>
                <ul>
                    <li>Use "I" statements</li>
                    <li>Be specific and clear</li>
                    <li>Express feelings appropriately</li>
                    <li>Stay focused on the issue</li>
                </ul>
            `
        }
    };
    
    const guide = guides[type];
    if (guide) {
        showModal(guide.title, guide.content + '<button class="btn btn-primary" onclick="closeModal()">Close</button>');
    }
}

function playVideo(type) {
    showModal('Video Player', `
        <div class="video-player">
            <div class="video-placeholder">
                <i class="fas fa-play-circle"></i>
                <h3>Stress Management Techniques</h3>
                <p>This video covers evidence-based stress reduction methods.</p>
            </div>
            <div class="video-controls">
                <button class="btn btn-primary">
                    <i class="fas fa-play"></i> Play Video
                </button>
                <button class="btn btn-outline" onclick="closeModal()">Close</button>
            </div>
        </div>
    `);
}

function startGrounding() {
    showModal('5-4-3-2-1 Grounding Exercise', `
        <div class="grounding-exercise">
            <div class="grounding-step" id="groundingStep">
                <h3>5-4-3-2-1 Grounding Technique</h3>
                <p>This exercise helps you focus on the present moment using your senses.</p>
                <button class="btn btn-primary" onclick="startGroundingSteps()">Begin Exercise</button>
                <button class="btn btn-outline" onclick="closeModal()">Close</button>
            </div>
        </div>
    `);
}

function startGroundingSteps() {
    const steps = [
        { count: 5, sense: 'things you can see', instruction: 'Look around and name 5 things you can see' },
        { count: 4, sense: 'things you can touch', instruction: 'Notice 4 things you can feel or touch' },
        { count: 3, sense: 'things you can hear', instruction: 'Listen for 3 different sounds around you' },
        { count: 2, sense: 'things you can smell', instruction: 'Identify 2 scents or smells' },
        { count: 1, sense: 'thing you can taste', instruction: 'Notice 1 taste in your mouth' }
    ];
    
    let currentStep = 0;
    const stepElement = document.getElementById('groundingStep');
    
    function showStep() {
        if (currentStep >= steps.length) {
            stepElement.innerHTML = `
                <h3>Exercise Complete!</h3>
                <p>Great job! You've successfully completed the 5-4-3-2-1 grounding exercise.</p>
                <button class="btn btn-primary" onclick="closeModal()">Finish</button>
            `;
            return;
        }
        
        const step = steps[currentStep];
        stepElement.innerHTML = `
            <h3>Step ${currentStep + 1}: ${step.count} ${step.sense}</h3>
            <p>${step.instruction}</p>
            <button class="btn btn-primary" onclick="nextGroundingStep()">Next</button>
            <button class="btn btn-outline" onclick="closeModal()">Stop</button>
        `;
    }
    
    window.nextGroundingStep = function() {
        currentStep++;
        showStep();
    };
    
    showStep();
}

// Search functionality
function initializeSearch() {
    const searchInput = document.getElementById('resourceSearch');
    if (searchInput) {
        searchInput.addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase();
            filterResources(searchTerm);
        });
    }
}

function filterResources(searchTerm) {
    const allCards = document.querySelectorAll('.resource-card');
    let visibleCount = 0;
    
    allCards.forEach(card => {
        const title = card.querySelector('h3').textContent.toLowerCase();
        const description = card.querySelector('p').textContent.toLowerCase();
        
        if (title.includes(searchTerm) || description.includes(searchTerm)) {
            card.style.display = 'block';
            visibleCount++;
        } else {
            card.style.display = 'none';
        }
    });
    
    if (searchTerm && visibleCount === 0) {
        showNotification('No resources found matching your search', 'info');
    }
}

// Modal functionality
function showModal(title, content) {
    const modal = document.createElement('div');
    modal.className = 'resource-modal';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>${title}</h3>
                <button onclick="closeModal()" class="close-btn">&times;</button>
            </div>
            <div class="modal-body">
                ${content}
            </div>
        </div>
    `;
    document.body.appendChild(modal);
    
    // Close modal when clicking outside
    modal.addEventListener('click', function(e) {
        if (e.target === modal) {
            closeModal();
        }
    });
}

function closeModal() {
    const modal = document.querySelector('.resource-modal');
    if (modal) {
        modal.remove();
    }
}

// Notification system
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'warning' ? 'exclamation-triangle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Local storage functions for saved resources
function addToSaved(resourceTitle) {
    let saved = JSON.parse(localStorage.getItem('savedResources') || '[]');
    if (!saved.includes(resourceTitle)) {
        saved.push(resourceTitle);
        localStorage.setItem('savedResources', JSON.stringify(saved));
    }
}

function removeFromSaved(resourceTitle) {
    let saved = JSON.parse(localStorage.getItem('savedResources') || '[]');
    saved = saved.filter(title => title !== resourceTitle);
    localStorage.setItem('savedResources', JSON.stringify(saved));
}

// Placeholder functions for other interactive elements
function openArticle(type) {
    showModal('Article', `
        <h3>Understanding ${type.charAt(0).toUpperCase() + type.slice(1)}</h3>
        <p>This comprehensive article provides detailed information about ${type}.</p>
        <p>Content would be loaded here...</p>
        <button class="btn btn-primary" onclick="closeModal()">Close</button>
    `);
}

function openChecklist(type) {
    showModal(`${type.charAt(0).toUpperCase() + type.slice(1)} Checklist`, `
        <div class="checklist">
            <h3>Daily ${type.charAt(0).toUpperCase() + type.slice(1)} Checklist</h3>
            <div class="checklist-items">
                <label><input type="checkbox"> Item 1</label>
                <label><input type="checkbox"> Item 2</label>
                <label><input type="checkbox"> Item 3</label>
            </div>
            <button class="btn btn-primary" onclick="closeModal()">Close</button>
        </div>
    `);
}

function startWorkshop(type) {
    showModal('Workshop', `
        <h3>${type.charAt(0).toUpperCase() + type.slice(1)} Workshop</h3>
        <p>This interactive workshop will guide you through ${type} techniques.</p>
        <button class="btn btn-primary">Start Workshop</button>
        <button class="btn btn-outline" onclick="closeModal()">Close</button>
    `);
}

function openToolkit(type) {
    showModal('Toolkit', `
        <h3>${type.charAt(0).toUpperCase() + type.slice(1)} Toolkit</h3>
        <p>Access comprehensive tools and resources for ${type}.</p>
        <button class="btn btn-primary">Open Toolkit</button>
        <button class="btn btn-outline" onclick="closeModal()">Close</button>
    `);
}

function startMindfulWalk() {
    showModal('Mindful Walking Guide', `
        <div class="mindful-walk">
            <h3>Mindful Walking Exercise</h3>
            <p>This guided exercise will help you practice mindfulness while walking.</p>
            <div class="walk-instructions">
                <ol>
                    <li>Find a quiet place to walk</li>
                    <li>Start walking slowly</li>
                    <li>Focus on your breath</li>
                    <li>Notice your surroundings</li>
                </ol>
            </div>
            <button class="btn btn-primary">Begin Walking</button>
            <button class="btn btn-outline" onclick="closeModal()">Close</button>
        </div>
    `);
}
