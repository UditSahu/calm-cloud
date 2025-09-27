// Journal functionality with backend integration
class JournalManager {
    constructor() {
        this.entries = [];
        this.moodChecks = [];
        this.gratitudeEntries = [];
        this.currentEditingId = null;
        this.selectedMood = null;
        this.apiBaseUrl = window.API_BASE_URL || 'http://localhost:8000';
        
        this.init();
    }

    async init() {
        await this.loadEntries();
        await this.updateStats();
        this.displayEntries();
        this.setupEventListeners();
        this.setupMoodSelector();
        this.setupCharacterCounter();
        this.setupFilters();
    }

    // API Methods
    async makeAuthenticatedRequest(url, options = {}) {
        const token = localStorage.getItem('authToken');
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        const response = await fetch(url, {
            ...options,
            headers
        });
        
        if (response.status === 401) {
            // Redirect to login if unauthorized
            window.location.href = '/login.html';
            return null;
        }
        
        return response;
    }

    async loadEntries() {
        try {
            const response = await this.makeAuthenticatedRequest(`${this.apiBaseUrl}/api/journal/entries`);
            if (response && response.ok) {
                this.entries = await response.json();
            }
        } catch (error) {
            console.error('Error loading entries:', error);
            this.showNotification('Failed to load journal entries', 'error');
        }
    }

    async loadStats() {
        try {
            const response = await this.makeAuthenticatedRequest(`${this.apiBaseUrl}/api/journal/stats`);
            if (response && response.ok) {
                return await response.json();
            }
        } catch (error) {
            console.error('Error loading stats:', error);
        }
        return null;
    }

    setupEventListeners() {
        // Modal close events
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('journal-modal')) {
                this.closeAllModals();
            }
        });

        // Escape key to close modals
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.closeAllModals();
            }
        });
    }

    setupMoodSelector() {
        const moodOptions = document.querySelectorAll('.mood-option');
        moodOptions.forEach(option => {
            option.addEventListener('click', () => {
                const mood = option.dataset.mood;
                const container = option.closest('.mood-selector');
                
                // Remove selected class from siblings
                container.querySelectorAll('.mood-option').forEach(opt => {
                    opt.classList.remove('selected');
                });
                
                // Add selected class to clicked option
                option.classList.add('selected');
                
                // Update selected mood
                this.selectedMood = mood;
                
                // Update hidden input if exists
                const moodInput = document.getElementById('moodRating');
                if (moodInput) {
                    moodInput.value = mood;
                }

                // Enable save button in mood modal
                const saveMoodBtn = document.getElementById('saveMoodBtn');
                if (saveMoodBtn) {
                    saveMoodBtn.disabled = false;
                }

                // Show mood note section in mood modal
                const moodNote = document.querySelector('.mood-note');
                if (moodNote && container.classList.contains('large')) {
                    moodNote.style.display = 'block';
                }
            });
        });
    }

    setupCharacterCounter() {
        const textarea = document.getElementById('entryContent');
        const charCount = document.getElementById('charCount');
        
        if (textarea && charCount) {
            textarea.addEventListener('input', () => {
                charCount.textContent = textarea.value.length;
            });
        }
    }

    setupFilters() {
        const moodFilter = document.getElementById('moodFilter');
        const dateFilter = document.getElementById('dateFilter');
        
        if (moodFilter) {
            moodFilter.addEventListener('change', () => this.displayEntries());
        }
        
        if (dateFilter) {
            dateFilter.addEventListener('change', () => this.displayEntries());
        }
    }

    async updateStats() {
        try {
            const stats = await this.loadStats();
            if (stats) {
                document.getElementById('totalEntries').textContent = stats.total_entries;
                document.getElementById('currentStreak').textContent = stats.current_streak;
                document.getElementById('averageMood').textContent = stats.average_mood ? 
                    this.getMoodEmoji(Math.round(stats.average_mood)) : '--';
                document.getElementById('lastEntry').textContent = stats.last_entry_date ? 
                    this.formatRelativeDate(new Date(stats.last_entry_date)) : 'Never';
            } else {
                // Fallback to local calculation
                document.getElementById('totalEntries').textContent = this.entries.length;
                document.getElementById('currentStreak').textContent = this.calculateStreak();
                document.getElementById('averageMood').textContent = this.calculateAverageMood();
                document.getElementById('lastEntry').textContent = this.getLastEntryDate();
            }
        } catch (error) {
            console.error('Error updating stats:', error);
            // Fallback to local calculation
            document.getElementById('totalEntries').textContent = this.entries.length;
            document.getElementById('currentStreak').textContent = this.calculateStreak();
            document.getElementById('averageMood').textContent = this.calculateAverageMood();
            document.getElementById('lastEntry').textContent = this.getLastEntryDate();
        }
    }

    getMoodEmoji(moodRating) {
        const moodEmojis = ['', '😢', '🙁', '😐', '🙂', '😊'];
        return moodEmojis[moodRating] || '--';
    }

    calculateStreak() {
        if (this.entries.length === 0) return 0;
        
        const today = new Date();
        const sortedEntries = this.entries
            .map(entry => new Date(entry.created_at))
            .sort((a, b) => b - a);
        
        let streak = 0;
        let currentDate = new Date(today);
        
        for (const entryDate of sortedEntries) {
            const daysDiff = Math.floor((currentDate - entryDate) / (1000 * 60 * 60 * 24));
            
            if (daysDiff <= 1) {
                streak++;
                currentDate = new Date(entryDate);
            } else {
                break;
            }
        }
        
        return streak;
    }

    calculateAverageMood() {
        const entriesWithMood = this.entries.filter(entry => entry.mood_rating);
        if (entriesWithMood.length === 0) return '--';
        
        const sum = entriesWithMood.reduce((acc, entry) => acc + parseInt(entry.mood_rating), 0);
        const avg = sum / entriesWithMood.length;
        
        const moodEmojis = ['', '😢', '🙁', '😐', '🙂', '😊'];
        return moodEmojis[Math.round(avg)] || '--';
    }

    getLastEntryDate() {
        if (this.entries.length === 0) return 'Never';
        
        const lastEntry = this.entries
            .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))[0];
        
        return this.formatRelativeDate(new Date(lastEntry.created_at));
    }

    formatRelativeDate(date) {
        const now = new Date();
        const diffTime = Math.abs(now - date);
        const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24));
        
        if (diffDays === 0) return 'Today';
        if (diffDays === 1) return 'Yesterday';
        if (diffDays < 7) return `${diffDays} days ago`;
        if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`;
        return `${Math.floor(diffDays / 30)} months ago`;
    }

    displayEntries() {
        const entriesList = document.getElementById('entriesList');
        const moodFilter = document.getElementById('moodFilter').value;
        const dateFilter = document.getElementById('dateFilter').value;
        
        let filteredEntries = [...this.entries];
        
        // Apply mood filter
        if (moodFilter !== 'all') {
            filteredEntries = filteredEntries.filter(entry => entry.mood_rating === parseInt(moodFilter));
        }
        
        // Apply date filter
        if (dateFilter !== 'all') {
            const now = new Date();
            filteredEntries = filteredEntries.filter(entry => {
                const entryDate = new Date(entry.created_at);
                const diffTime = now - entryDate;
                const diffDays = diffTime / (1000 * 60 * 60 * 24);
                
                switch (dateFilter) {
                    case 'week': return diffDays <= 7;
                    case 'month': return diffDays <= 30;
                    case 'year': return diffDays <= 365;
                    default: return true;
                }
            });
        }
        
        // Sort by date (newest first)
        filteredEntries.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
        
        if (filteredEntries.length === 0) {
            entriesList.innerHTML = `
                <div class="no-entries">
                    <div class="no-entries-icon">
                        <i class="fas fa-book-open"></i>
                    </div>
                    <h3>No entries found</h3>
                    <p>Try adjusting your filters or create a new entry!</p>
                    <button class="btn btn-primary" onclick="createNewEntry()">
                        <i class="fas fa-plus"></i>
                        Create Entry
                    </button>
                </div>
            `;
            return;
        }
        
        entriesList.innerHTML = filteredEntries.map(entry => this.createEntryHTML(entry)).join('');
    }

    createEntryHTML(entry) {
        const moodEmojis = ['', '😢', '🙁', '😐', '🙂', '😊'];
        const moodEmoji = entry.mood_rating ? moodEmojis[entry.mood_rating] : '';
        
        const tags = entry.tags && entry.tags.length > 0 ? entry.tags.map(tag => 
            `<span class="entry-tag">${tag.trim()}</span>`
        ).join('') : '';
        
        return `
            <div class="entry-card" onclick="viewEntry('${entry.id}')">
                <div class="entry-header">
                    <div>
                        <div class="entry-title">${entry.title || 'Untitled Entry'}</div>
                        <div class="entry-date">${this.formatDate(new Date(entry.created_at))}</div>
                    </div>
                    <div class="entry-mood">${moodEmoji}</div>
                </div>
                <div class="entry-content">${this.truncateText(entry.content, 200)}</div>
                ${tags ? `<div class="entry-tags">${tags}</div>` : ''}
                <div class="entry-actions">
                    <button class="btn-icon" onclick="event.stopPropagation(); editEntry(${entry.id})" title="Edit">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn-icon btn-danger" onclick="event.stopPropagation(); deleteEntryConfirm(${entry.id})" title="Delete">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `;
    }

    formatDate(date) {
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    }

    truncateText(text, maxLength) {
        if (text.length <= maxLength) return text;
        return text.substring(0, maxLength) + '...';
    }

    async saveEntry() {
        const title = document.getElementById('entryTitle').value.trim();
        const content = document.getElementById('entryContent').value.trim();
        const moodRating = document.getElementById('moodRating').value;
        const tags = document.getElementById('tags').value.trim();
        const isPrivate = document.getElementById('isPrivate').checked;
        
        if (!content) {
            this.showNotification('Please write something in your entry!', 'warning');
            return;
        }
        
        const entryData = {
            title: title || null,
            content: content,
            mood_rating: moodRating ? parseInt(moodRating) : null,
            tags: tags ? tags.split(',').map(tag => tag.trim()).filter(tag => tag) : [],
            is_private: isPrivate
        };
        
        try {
            const url = this.currentEditingId 
                ? `${this.apiBaseUrl}/api/journal/entries/${this.currentEditingId}`
                : `${this.apiBaseUrl}/api/journal/entries`;
            
            const method = this.currentEditingId ? 'PUT' : 'POST';
            
            const response = await this.makeAuthenticatedRequest(url, {
                method,
                body: JSON.stringify(entryData)
            });
            
            if (response && response.ok) {
                const savedEntry = await response.json();
                
                if (this.currentEditingId) {
                    // Update existing entry
                    const index = this.entries.findIndex(e => e.id === this.currentEditingId);
                    if (index !== -1) {
                        this.entries[index] = savedEntry;
                    }
                } else {
                    // Add new entry
                    this.entries.unshift(savedEntry);
                }
                
                this.displayEntries();
                await this.updateStats();
                this.closeModal();
                this.showNotification('Entry saved successfully!', 'success');
            } else {
                throw new Error('Failed to save entry');
            }
        } catch (error) {
            console.error('Error saving entry:', error);
            this.showNotification('Failed to save entry', 'error');
        }
    }

    async saveMoodCheck() {
        if (!this.selectedMood) {
            this.showNotification('Please select a mood!', 'warning');
            return;
        }
        
        const note = document.getElementById('moodNote').value.trim();
        
        const moodData = {
            mood_rating: parseInt(this.selectedMood),
            note: note || null
        };
        
        try {
            const response = await this.makeAuthenticatedRequest(
                `${this.apiBaseUrl}/api/journal/mood-check`,
                {
                    method: 'POST',
                    body: JSON.stringify(moodData)
                }
            );
            
            if (response && response.ok) {
                const savedMood = await response.json();
                this.moodChecks.unshift(savedMood);
                await this.updateStats();
                this.closeMoodModal();
                this.showNotification('Mood recorded successfully!', 'success');
                this.selectedMood = null;
            } else {
                throw new Error('Failed to save mood check');
            }
        } catch (error) {
            console.error('Error saving mood check:', error);
            this.showNotification('Failed to save mood check', 'error');
        }
    }

    async saveGratitude() {
        const gratitude1 = document.getElementById('gratitude1').value.trim();
        const gratitude2 = document.getElementById('gratitude2').value.trim();
        const gratitude3 = document.getElementById('gratitude3').value.trim();
        
        const gratitudeItems = [gratitude1, gratitude2, gratitude3].filter(item => item);
        
        if (gratitudeItems.length === 0) {
            this.showNotification('Please write at least one thing you\'re grateful for', 'warning');
            return;
        }
        
        const gratitudeData = {
            gratitude_items: gratitudeItems
        };
        
        try {
            const response = await this.makeAuthenticatedRequest(
                `${this.apiBaseUrl}/api/journal/gratitude`,
                {
                    method: 'POST',
                    body: JSON.stringify(gratitudeData)
                }
            );
            
            if (response && response.ok) {
                const savedGratitude = await response.json();
                this.gratitudeEntries.unshift(savedGratitude);
                this.closeGratitudeModal();
                this.showNotification('Gratitude practice saved!', 'success');
                
                // Clear form
                document.getElementById('gratitude1').value = '';
                document.getElementById('gratitude2').value = '';
                document.getElementById('gratitude3').value = '';
            } else {
                throw new Error('Failed to save gratitude');
            }
        } catch (error) {
            console.error('Error saving gratitude:', error);
            this.showNotification('Failed to save gratitude practice', 'error');
        }
    }

    async deleteEntry(entryId) {
        try {
            const response = await this.makeAuthenticatedRequest(
                `${this.apiBaseUrl}/api/journal/entries/${entryId}`,
                { method: 'DELETE' }
            );
            
            if (response && response.ok) {
                this.entries = this.entries.filter(e => e.id !== entryId);
                this.displayEntries();
                await this.updateStats();
                this.showNotification('Entry deleted successfully!', 'success');
            } else {
                throw new Error('Failed to delete entry');
            }
        } catch (error) {
            console.error('Error deleting entry:', error);
            this.showNotification('Failed to delete entry', 'error');
        }
    }

    showNotification(message, type = 'info') {
        const container = document.getElementById('notificationContainer') || document.body;
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <i class="fas fa-${this.getNotificationIcon(type)}"></i>
                <span>${message}</span>
            </div>
            <button class="notification-close" onclick="this.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        `;
        
        container.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 5000);
    }

    getNotificationIcon(type) {
        switch (type) {
            case 'success': return 'check-circle';
            case 'error': return 'exclamation-circle';
            case 'warning': return 'exclamation-triangle';
            default: return 'info-circle';
        }
    }

    closeAllModals() {
        const modals = document.querySelectorAll('.journal-modal');
        modals.forEach(modal => {
            modal.style.display = 'none';
        });
        this.currentEditingId = null;
        this.selectedMood = null;
    }

    closeModal() {
        document.getElementById('journalModal').style.display = 'none';
        this.resetForm();
    }

    closeMoodModal() {
        document.getElementById('moodModal').style.display = 'none';
        this.resetMoodForm();
    }

    closeGratitudeModal() {
        document.getElementById('gratitudeModal').style.display = 'none';
    }

    resetForm() {
        document.getElementById('journalForm').reset();
        document.getElementById('charCount').textContent = '0';
        document.querySelectorAll('.mood-option').forEach(opt => {
            opt.classList.remove('selected');
        });
        this.currentEditingId = null;
    }

    resetMoodForm() {
        document.querySelectorAll('#moodModal .mood-option').forEach(opt => {
            opt.classList.remove('selected');
        });
        document.getElementById('moodNote').value = '';
        document.getElementById('saveMoodBtn').disabled = true;
        document.querySelector('.mood-note').style.display = 'none';
        this.selectedMood = null;
    }
}

// Global functions for HTML onclick events
function createNewEntry() {
    journalManager.currentEditingId = null;
    document.getElementById('modalTitle').textContent = 'New Journal Entry';
    document.getElementById('journalForm').reset();
    document.getElementById('moodRating').value = '';
    
    // Clear mood selection
    document.querySelectorAll('.mood-option').forEach(option => {
        option.classList.remove('selected');
    });
    
    document.getElementById('journalModal').style.display = 'flex';
}

function closeModal() {
    journalManager.closeModal();
}

function saveEntry() {
    journalManager.saveEntry();
}

function viewEntry(entryId) {
    const entry = journalManager.entries.find(e => e.id === parseInt(entryId));
    if (!entry) return;
    
    journalManager.currentEditingId = entry.id;
    document.getElementById('modalTitle').textContent = 'Edit Journal Entry';
    document.getElementById('entryTitle').value = entry.title || '';
    document.getElementById('entryContent').value = entry.content;
    document.getElementById('moodRating').value = entry.mood_rating || '';
    document.getElementById('tags').value = entry.tags ? entry.tags.join(', ') : '';
    document.getElementById('isPrivate').checked = entry.is_private;
    
    // Set mood selection
    document.querySelectorAll('.mood-option').forEach(option => {
        option.classList.remove('selected');
        if (option.dataset.mood === String(entry.mood_rating)) {
            option.classList.add('selected');
        }
    });
    
    // Update character count
    document.getElementById('charCount').textContent = entry.content.length;
    
    document.getElementById('journalModal').style.display = 'flex';
}

function editEntry(entryId) {
    viewEntry(entryId);
}

function deleteEntryConfirm(entryId) {
    if (confirm('Are you sure you want to delete this entry? This action cannot be undone.')) {
        journalManager.deleteEntry(entryId);
    }
}

function moodCheck() {
    document.getElementById('moodModal').style.display = 'flex';
    
    // Clear previous selection
    document.querySelectorAll('#moodModal .mood-option').forEach(option => {
        option.classList.remove('selected');
    });
    
    document.getElementById('saveMoodBtn').disabled = true;
    document.querySelector('.mood-note').style.display = 'none';
    document.getElementById('moodNote').value = '';
}

function closeMoodModal() {
    journalManager.closeMoodModal();
}

function saveMoodCheck() {
    journalManager.saveMoodCheck();
}

function gratitudePractice() {
    document.getElementById('gratitudeModal').style.display = 'flex';
    document.getElementById('gratitude1').value = '';
    document.getElementById('gratitude2').value = '';
    document.getElementById('gratitude3').value = '';
}

function closeGratitudeModal() {
    journalManager.closeGratitudeModal();
}

function saveGratitude() {
    journalManager.saveGratitude();
}

async function reflectionPrompt() {
    try {
        const response = await journalManager.makeAuthenticatedRequest(
            `${journalManager.apiBaseUrl}/api/journal/reflection-prompts`
        );
        
        if (response && response.ok) {
            const data = await response.json();
            const prompts = data.prompts;
            
            if (prompts && prompts.length > 0) {
                const randomPrompt = prompts[Math.floor(Math.random() * prompts.length)];
                
                // Pre-fill the journal entry with the prompt
                createNewEntry();
                document.getElementById('entryTitle').value = 'Reflection';
                document.getElementById('entryContent').value = `Prompt: ${randomPrompt}\n\nMy thoughts:\n`;
                document.getElementById('entryContent').focus();
                
                // Position cursor after the prompt
                const textarea = document.getElementById('entryContent');
                textarea.setSelectionRange(textarea.value.length, textarea.value.length);
            }
        }
    } catch (error) {
        console.error('Error loading reflection prompts:', error);
        journalManager.showNotification('Failed to load reflection prompts', 'error');
    }
}

function viewInsights() {
    journalManager.showNotification('Insights feature coming soon!', 'info');
}

// Initialize when DOM is loaded
let journalManager;
document.addEventListener('DOMContentLoaded', function() {
    journalManager = new JournalManager();
});
