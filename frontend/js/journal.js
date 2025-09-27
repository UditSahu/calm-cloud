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

    async saveEntry(entryData) {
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
                this.showNotification('Entry saved successfully!', 'success');
                return true;
            } else {
                throw new Error('Failed to save entry');
            }
        } catch (error) {
            console.error('Error saving entry:', error);
            this.showNotification('Failed to save entry', 'error');
            return false;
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
                return true;
            } else {
                throw new Error('Failed to delete entry');
            }
        } catch (error) {
            console.error('Error deleting entry:', error);
            this.showNotification('Failed to delete entry', 'error');
            return false;
        }
    }

    async saveMoodCheck(moodData) {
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
                this.showNotification('Mood recorded successfully!', 'success');
                return true;
            } else {
                throw new Error('Failed to save mood check');
            }
        } catch (error) {
            console.error('Error saving mood check:', error);
            this.showNotification('Failed to save mood check', 'error');
            return false;
        }
    }

    async saveGratitude(gratitudeData) {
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
                this.showNotification('Gratitude practice saved!', 'success');
                return true;
            } else {
                throw new Error('Failed to save gratitude');
            }
        } catch (error) {
            console.error('Error saving gratitude:', error);
            this.showNotification('Failed to save gratitude practice', 'error');
            return false;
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
            .map(entry => new Date(entry.date))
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
            .sort((a, b) => new Date(b.date) - new Date(a.date))[0];
        
        return this.formatRelativeDate(new Date(lastEntry.date));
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
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    }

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

saveMoodCheck() {
    if (!this.selectedMood) {
        this.showNotification('Please select a mood!', 'warning');
        return;
    saveMoodCheck() {
        if (!this.selectedMood) {
            this.showNotification('Please select a mood!', 'warning');
            return;
        }
        
        const note = document.getElementById('moodNote').value.trim();
        
        const moodCheck = {
            id: this.generateId(),
            mood: this.selectedMood,
            note: note || null,
            date: new Date().toISOString()
        };
        
        this.moodChecks.push(moodCheck);
        localStorage.setItem('moodChecks', JSON.stringify(this.moodChecks));
        
        this.closeMoodModal();
        this.showNotification('Mood recorded successfully!', 'success');
        
        // Reset selected mood
        this.selectedMood = null;
    }

    saveGratitude() {
        const gratitude1 = document.getElementById('gratitude1').value.trim();
        const gratitude2 = document.getElementById('gratitude2').value.trim();
        const gratitude3 = document.getElementById('gratitude3').value.trim();
        
        if (!gratitude1 && !gratitude2 && !gratitude3) {
            this.showNotification('Please fill in at least one gratitude item!', 'warning');
            return;
        }
        
        const gratitudeEntry = {
            id: this.generateId(),
            items: [gratitude1, gratitude2, gratitude3].filter(item => item),
            date: new Date().toISOString()
        };
        
        this.gratitudeEntries.push(gratitudeEntry);
        localStorage.setItem('gratitudeEntries', JSON.stringify(this.gratitudeEntries));
        
        // Also create a journal entry for gratitude
        const gratitudeText = gratitudeEntry.items.map((item, index) => 
            `${index + 1}. ${item}`
        ).join('\n');
        
        const journalEntry = {
            id: this.generateId(),
            title: 'Gratitude Practice',
            content: `Today I'm grateful for:\n\n${gratitudeText}`,
            mood: '4', // Happy mood for gratitude
            tags: 'gratitude, positive',
            isPrivate: true,
            date: new Date().toISOString(),
            lastModified: new Date().toISOString()
        };
        
        this.entries.push(journalEntry);
        this.saveToStorage();
        this.updateStats();
        this.displayEntries();
        
        this.closeGratitudeModal();
        this.showNotification('Gratitude practice saved!', 'success');
        
        // Clear form
        document.getElementById('gratitude1').value = '';
        document.getElementById('gratitude2').value = '';
        document.getElementById('gratitude3').value = '';
    }

    generateId() {
        return Date.now().toString(36) + Math.random().toString(36).substr(2);
    }

    saveToStorage() {
        localStorage.setItem('journalEntries', JSON.stringify(this.entries));
    }

    showNotification(message, type = 'info') {
        const container = document.getElementById('notificationContainer');
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        
        const icon = type === 'success' ? 'check-circle' : 
                    type === 'warning' ? 'exclamation-triangle' : 
                    type === 'error' ? 'times-circle' : 'info-circle';
        
        notification.innerHTML = `
            <i class="fas fa-${icon}"></i>
            <span>${message}</span>
        `;
        
        container.appendChild(notification);
        
        // Trigger animation
        setTimeout(() => notification.classList.add('show'), 100);
        
        // Remove after 3 seconds
        setTimeout(() => {
            notification.classList.remove('show');
            setTimeout(() => container.removeChild(notification), 300);
        }, 3000);
    }

    closeAllModals() {
        document.querySelectorAll('.journal-modal').forEach(modal => {
            modal.classList.remove('show');
        });
        this.currentEditingId = null;
        this.selectedMood = null;
    }

    closeModal() {
        document.getElementById('journalModal').classList.remove('show');
        this.resetForm();
    }

    closeMoodModal() {
        document.getElementById('moodModal').classList.remove('show');
        this.resetMoodForm();
    }

    closeGratitudeModal() {
        document.getElementById('gratitudeModal').classList.remove('show');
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
    document.getElementById('modalTitle').textContent = 'New Journal Entry';
    document.getElementById('journalModal').classList.add('show');
    journalManager.resetForm();
}

function moodCheck() {
    document.getElementById('moodModal').classList.add('show');
    journalManager.resetMoodForm();
}

function gratitudePractice() {
    document.getElementById('gratitudeModal').classList.add('show');
}

function reflectionPrompt() {
    const prompts = [
        "What challenged me today and how did I handle it?",
        "What am I most proud of this week?",
        "How have I grown as a person recently?",
        "What would I tell my younger self?",
        "What brings me the most joy in life?",
        "How can I be kinder to myself?",
        "What are three things I learned today?",
        "How do I want to feel tomorrow?",
        "What am I looking forward to?",
        "How can I make tomorrow better than today?"
    ];
    
    const randomPrompt = prompts[Math.floor(Math.random() * prompts.length)];
    
    document.getElementById('modalTitle').textContent = 'Reflection Prompt';
    document.getElementById('entryTitle').value = 'Daily Reflection';
    document.getElementById('entryContent').value = `Prompt: ${randomPrompt}\n\nMy thoughts:\n`;
    document.getElementById('journalModal').classList.add('show');
    
    // Focus on content area after the prompt
    setTimeout(() => {
        const textarea = document.getElementById('entryContent');
        textarea.focus();
        textarea.setSelectionRange(textarea.value.length, textarea.value.length);
    }, 100);
}

function viewEntry(entryId) {
    const entry = journalManager.entries.find(e => e.id === entryId);
    if (!entry) return;
    
    journalManager.currentEditingId = entryId;
    
    document.getElementById('modalTitle').textContent = 'Edit Journal Entry';
    document.getElementById('entryTitle').value = entry.title || '';
    document.getElementById('entryContent').value = entry.content;
    document.getElementById('moodRating').value = entry.mood || '';
    document.getElementById('tags').value = entry.tags || '';
    document.getElementById('isPrivate').checked = entry.isPrivate;
    
    // Update character count
    document.getElementById('charCount').textContent = entry.content.length;
    
    // Select mood if exists
    if (entry.mood) {
        document.querySelectorAll('.mood-option').forEach(opt => {
            opt.classList.remove('selected');
            if (opt.dataset.mood === entry.mood) {
                opt.classList.add('selected');
            }
        });
    }
    
    document.getElementById('journalModal').classList.add('show');
}

function viewInsights() {
    // This could be expanded to show analytics/insights
    journalManager.showNotification('Insights feature coming soon!', 'info');
}

function closeModal() {
    journalManager.closeModal();
}

function closeMoodModal() {
    journalManager.closeMoodModal();
}

function closeGratitudeModal() {
    journalManager.closeGratitudeModal();
}

function saveEntry() {
    journalManager.saveEntry();
}

function saveMoodCheck() {
    journalManager.saveMoodCheck();
}

function saveGratitude() {
    journalManager.saveGratitude();
}

// Initialize journal manager when page loads
let journalManager;
document.addEventListener('DOMContentLoaded', () => {
    journalManager = new JournalManager();
});
