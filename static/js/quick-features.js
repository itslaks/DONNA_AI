/**
 * quick-features.js
 * Small but handy everyday features
 */

class QuickFeatures {
    constructor() {
        this.init();
    }

    init() {
        // Auto-save search drafts
        this.setupAutoSave();
        
        // Quick search from selection
        this.setupQuickSearch();
        
        // Bookmark/favorite searches
        this.setupBookmarks();
        
        // Quick filters
        this.setupQuickFilters();
        
        // Drag and drop
        this.setupDragDrop();
        
        // Focus management
        this.setupFocusManagement();
        
        // Quick templates
        this.setupTemplates();
        
        // Time-saving shortcuts
        this.setupTimeSavers();
        
        // Quick preview
        this.setupQuickPreview();
        
        // Bulk actions
        this.setupBulkActions();
    }

    setupAutoSave() {
        // Auto-save search input
        const searchInput = document.querySelector('#search-query, input[type="search"], [data-search-input]');
        if (searchInput) {
            // Load saved draft
            const saved = localStorage.getItem('donna_search_draft');
            if (saved) {
                searchInput.value = saved;
            }
            
            // Save on input
            let saveTimeout;
            searchInput.addEventListener('input', (e) => {
                clearTimeout(saveTimeout);
                saveTimeout = setTimeout(() => {
                    localStorage.setItem('donna_search_draft', e.target.value);
                }, 500);
            });
            
            // Clear on successful search
            searchInput.addEventListener('search', () => {
                localStorage.removeItem('donna_search_draft');
            });
        }
    }

    setupQuickSearch() {
        // Double-click to search selected text
        document.addEventListener('dblclick', (e) => {
            const selection = window.getSelection().toString().trim();
            if (selection && selection.length > 2) {
                const searchInput = document.querySelector('#search-query, input[type="search"]');
                if (searchInput) {
                    searchInput.value = selection;
                    searchInput.focus();
                    // Trigger search
                    if (window.handleSearch) {
                        window.handleSearch();
                    }
                }
            }
        });
    }

    setupBookmarks() {
        // Bookmark searches
        this.loadBookmarks();
        
        // Add bookmark button to search results
        document.addEventListener('click', (e) => {
            if (e.target.closest('[data-bookmark-btn]')) {
                const searchId = e.target.closest('[data-bookmark-btn]').getAttribute('data-search-id');
                this.toggleBookmark(searchId);
            }
        });
    }

    toggleBookmark(searchId) {
        const bookmarks = JSON.parse(localStorage.getItem('donna_bookmarks') || '[]');
        const index = bookmarks.indexOf(searchId);
        
        if (index > -1) {
            bookmarks.splice(index, 1);
            this.showNotification('Bookmark removed', 'info');
        } else {
            bookmarks.push(searchId);
            this.showNotification('Bookmark added', 'success');
        }
        
        localStorage.setItem('donna_bookmarks', JSON.stringify(bookmarks));
        this.updateBookmarkButtons();
    }

    loadBookmarks() {
        const bookmarks = JSON.parse(localStorage.getItem('donna_bookmarks') || '[]');
        return bookmarks;
    }

    updateBookmarkButtons() {
        const bookmarks = this.loadBookmarks();
        document.querySelectorAll('[data-bookmark-btn]').forEach(btn => {
            const searchId = btn.getAttribute('data-search-id');
            if (bookmarks.includes(searchId)) {
                btn.innerHTML = '<i class="fa-solid fa-bookmark"></i>';
                btn.style.color = 'var(--orange-primary)';
            } else {
                btn.innerHTML = '<i class="fa-regular fa-bookmark"></i>';
                btn.style.color = 'var(--text-secondary)';
            }
        });
    }

    setupQuickFilters() {
        // Quick filter buttons
        const filterContainer = document.createElement('div');
        filterContainer.className = 'quick-filters';
        filterContainer.style.cssText = `
            position: fixed;
            bottom: 20px;
            left: 20px;
            display: flex;
            gap: 10px;
            z-index: 1000;
        `;
        
        const filters = [
            { label: 'All', filter: 'all' },
            { label: 'Dark Web', filter: 'dark' },
            { label: 'Surface', filter: 'surface' },
            { label: 'Recent', filter: 'recent' },
        ];
        
        filters.forEach(filter => {
            const btn = document.createElement('button');
            btn.textContent = filter.label;
            btn.className = 'quick-filter-btn';
            btn.style.cssText = `
                padding: 8px 16px;
                background: var(--bg-tertiary);
                border: 1px solid var(--border-color);
                border-radius: 20px;
                color: var(--text-primary);
                cursor: pointer;
                font-size: 12px;
                transition: all 0.2s;
            `;
            
            btn.addEventListener('click', () => {
                this.applyFilter(filter.filter);
                document.querySelectorAll('.quick-filter-btn').forEach(b => {
                    b.style.background = 'var(--bg-tertiary)';
                    b.style.borderColor = 'var(--border-color)';
                });
                btn.style.background = 'var(--orange-primary)';
                btn.style.borderColor = 'var(--orange-primary)';
            });
            
            filterContainer.appendChild(btn);
        });
        
        // Only show if there are results
        const observer = new MutationObserver(() => {
            const hasResults = document.querySelectorAll('.search-result, [data-result]').length > 0;
            filterContainer.style.display = hasResults ? 'flex' : 'none';
        });
        
        observer.observe(document.body, { childList: true, subtree: true });
        document.body.appendChild(filterContainer);
    }

    applyFilter(filter) {
        const results = document.querySelectorAll('.search-result, [data-result]');
        results.forEach(result => {
            const type = result.getAttribute('data-type') || result.className;
            let show = false;
            
            switch (filter) {
                case 'all':
                    show = true;
                    break;
                case 'dark':
                    show = type.includes('dark') || result.querySelector('[data-dark]');
                    break;
                case 'surface':
                    show = type.includes('surface') || !type.includes('dark');
                    break;
                case 'recent':
                    show = result.getAttribute('data-recent') === 'true';
                    break;
            }
            
            result.style.display = show ? '' : 'none';
        });
    }

    setupDragDrop() {
        // Drag and drop files or text
        const dropZone = document.createElement('div');
        dropZone.className = 'drag-drop-zone';
        dropZone.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: 9999;
            pointer-events: none;
            opacity: 0;
            transition: opacity 0.3s;
            background: rgba(255, 107, 53, 0.1);
            border: 3px dashed var(--orange-primary);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            color: var(--orange-primary);
        `;
        dropZone.innerHTML = '<div>Drop to search or upload</div>';
        document.body.appendChild(dropZone);
        
        document.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.style.pointerEvents = 'all';
            dropZone.style.opacity = '1';
        });
        
        document.addEventListener('dragleave', () => {
            dropZone.style.opacity = '0';
            dropZone.style.pointerEvents = 'none';
        });
        
        document.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.style.opacity = '0';
            dropZone.style.pointerEvents = 'none';
            
            const files = Array.from(e.dataTransfer.files);
            const text = e.dataTransfer.getData('text');
            
            if (text) {
                // Search dropped text
                const searchInput = document.querySelector('#search-query, input[type="search"]');
                if (searchInput) {
                    searchInput.value = text;
                    if (window.handleSearch) {
                        window.handleSearch();
                    }
                }
            } else if (files.length > 0) {
                // Handle file upload
                this.handleFileDrop(files);
            }
        });
    }

    handleFileDrop(files) {
        files.forEach(file => {
            if (file.type.startsWith('text/')) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    const text = e.target.result;
                    const searchInput = document.querySelector('#search-query, input[type="search"]');
                    if (searchInput) {
                        searchInput.value = text.substring(0, 500); // Limit length
                        if (window.handleSearch) {
                            window.handleSearch();
                        }
                    }
                };
                reader.readAsText(file);
            }
        });
    }

    setupFocusManagement() {
        // Better focus management
        document.addEventListener('keydown', (e) => {
            // Tab navigation enhancement
            if (e.key === 'Tab') {
                const focusable = document.querySelectorAll(
                    'a[href], button, textarea, input, select, [tabindex]:not([tabindex="-1"])'
                );
                const first = focusable[0];
                const last = focusable[focusable.length - 1];
                
                if (e.shiftKey && document.activeElement === first) {
                    e.preventDefault();
                    last.focus();
                } else if (!e.shiftKey && document.activeElement === last) {
                    e.preventDefault();
                    first.focus();
                }
            }
            
            // Escape to close modals
            if (e.key === 'Escape') {
                const modals = document.querySelectorAll('.modal, [data-modal]');
                modals.forEach(modal => {
                    if (modal.style.display !== 'none') {
                        modal.style.display = 'none';
                    }
                });
            }
        });
    }

    setupTemplates() {
        // Quick search templates
        const templates = [
            { name: 'Email Search', query: 'email:"@example.com"' },
            { name: 'IP Search', query: 'ip:192.168.1.1' },
            { name: 'Domain Search', query: 'domain:example.com' },
            { name: 'File Type', query: 'filetype:pdf' },
        ];
        
        // Store templates
        localStorage.setItem('donna_templates', JSON.stringify(templates));
        
        // Add template button
        const templateBtn = document.createElement('button');
        templateBtn.className = 'template-btn';
        templateBtn.innerHTML = '<i class="fa-solid fa-file-lines"></i> Templates';
        templateBtn.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            padding: 12px 20px;
            background: var(--orange-primary);
            border: none;
            border-radius: 8px;
            color: white;
            cursor: pointer;
            z-index: 1000;
            box-shadow: 0 4px 12px rgba(255, 107, 53, 0.3);
        `;
        
        templateBtn.addEventListener('click', () => {
            this.showTemplatesMenu();
        });
        
        document.body.appendChild(templateBtn);
    }

    showTemplatesMenu() {
        const templates = JSON.parse(localStorage.getItem('donna_templates') || '[]');
        
        const menu = document.createElement('div');
        menu.className = 'templates-menu';
        menu.style.cssText = `
            position: fixed;
            bottom: 80px;
            right: 20px;
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 15px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5);
            z-index: 10000;
            min-width: 250px;
        `;
        
        templates.forEach(template => {
            const item = document.createElement('div');
            item.style.cssText = `
                padding: 10px;
                margin-bottom: 8px;
                background: var(--bg-tertiary);
                border-radius: 8px;
                cursor: pointer;
                transition: all 0.2s;
            `;
            item.innerHTML = `
                <div style="font-weight: 600; color: var(--text-primary); margin-bottom: 4px;">
                    ${template.name}
                </div>
                <div style="font-size: 12px; color: var(--text-muted);">
                    ${template.query}
                </div>
            `;
            
            item.addEventListener('click', () => {
                const searchInput = document.querySelector('#search-query, input[type="search"]');
                if (searchInput) {
                    searchInput.value = template.query;
                    searchInput.focus();
                }
                menu.remove();
            });
            
            item.addEventListener('mouseenter', () => {
                item.style.background = 'var(--bg-primary)';
                item.style.border = '1px solid var(--orange-primary)';
            });
            
            menu.appendChild(item);
        });
        
        document.body.appendChild(menu);
        
        setTimeout(() => {
            document.addEventListener('click', function closeMenu() {
                menu.remove();
                document.removeEventListener('click', closeMenu);
            }, { once: true });
        }, 100);
    }

    setupTimeSavers() {
        // Quick actions
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + . - Quick actions menu
            if ((e.ctrlKey || e.metaKey) && e.key === '.') {
                e.preventDefault();
                this.showQuickActions();
            }
            
            // Ctrl/Cmd + B - Toggle bookmarks panel
            if ((e.ctrlKey || e.metaKey) && e.key === 'b') {
                e.preventDefault();
                this.toggleBookmarksPanel();
            }
            
            // Ctrl/Cmd + F - Enhanced find (search in page)
            if ((e.ctrlKey || e.metaKey) && e.key === 'f' && !e.shiftKey) {
                // Let default behavior work, but enhance it
                setTimeout(() => {
                    const findInput = document.querySelector('input[type="search"]:not(#search-query)');
                    if (findInput) {
                        findInput.style.cssText += `
                            background: var(--bg-secondary) !important;
                            border: 2px solid var(--orange-primary) !important;
                            color: var(--text-primary) !important;
                        `;
                    }
                }, 100);
            }
        });
    }

    showQuickActions() {
        const actions = [
            { label: 'New Search', icon: 'fa-search', key: 'Ctrl+K', action: () => {
                const input = document.querySelector('#search-query');
                if (input) input.focus();
            }},
            { label: 'Bookmarks', icon: 'fa-bookmark', key: 'Ctrl+B', action: () => this.toggleBookmarksPanel() },
            { label: 'History', icon: 'fa-clock', key: 'Ctrl+H', action: () => {
                if (window.switchView) window.switchView('reports');
            }},
            { label: 'Export', icon: 'fa-download', key: 'Ctrl+E', action: () => {
                if (window.ExportManager) {
                    // Trigger export
                }
            }},
        ];
        
        // Show quick actions menu (similar to templates menu)
        const menu = document.createElement('div');
        menu.className = 'quick-actions-menu';
        menu.style.cssText = `
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.7);
            z-index: 10000;
            min-width: 300px;
        `;
        
        menu.innerHTML = '<h3 style="color: var(--orange-primary); margin-bottom: 15px;">Quick Actions</h3>';
        
        actions.forEach(action => {
            const item = document.createElement('div');
            item.style.cssText = `
                padding: 12px;
                margin-bottom: 8px;
                background: var(--bg-tertiary);
                border-radius: 8px;
                cursor: pointer;
                display: flex;
                justify-content: space-between;
                align-items: center;
                transition: all 0.2s;
            `;
            item.innerHTML = `
                <div style="display: flex; align-items: center; gap: 10px;">
                    <i class="fa-solid ${action.icon}" style="color: var(--orange-primary);"></i>
                    <span style="color: var(--text-primary);">${action.label}</span>
                </div>
                <span style="color: var(--text-muted); font-size: 12px;">${action.key}</span>
            `;
            
            item.addEventListener('click', () => {
                action.action();
                menu.remove();
            });
            
            item.addEventListener('mouseenter', () => {
                item.style.background = 'var(--bg-primary)';
                item.style.border = '1px solid var(--orange-primary)';
            });
            
            menu.appendChild(item);
        });
        
        document.body.appendChild(menu);
        
        setTimeout(() => {
            document.addEventListener('click', function closeMenu() {
                menu.remove();
                document.removeEventListener('click', closeMenu);
            }, { once: true });
        }, 100);
    }

    toggleBookmarksPanel() {
        // Toggle bookmarks sidebar
        const panel = document.getElementById('bookmarks-panel');
        if (!panel) {
            this.createBookmarksPanel();
        } else {
            panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
        }
    }

    createBookmarksPanel() {
        const panel = document.createElement('div');
        panel.id = 'bookmarks-panel';
        panel.style.cssText = `
            position: fixed;
            right: 0;
            top: 0;
            width: 300px;
            height: 100vh;
            background: var(--bg-secondary);
            border-left: 1px solid var(--border-color);
            z-index: 1000;
            padding: 20px;
            overflow-y: auto;
        `;
        
        panel.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                <h3 style="color: var(--orange-primary); margin: 0;">Bookmarks</h3>
                <button class="close-bookmarks" style="background: transparent; border: none; color: var(--text-secondary); cursor: pointer;">×</button>
            </div>
            <div class="bookmarks-list"></div>
        `;
        
        const bookmarks = this.loadBookmarks();
        const list = panel.querySelector('.bookmarks-list');
        
        if (bookmarks.length === 0) {
            list.innerHTML = '<p style="color: var(--text-muted); text-align: center;">No bookmarks yet</p>';
        }
        
        panel.querySelector('.close-bookmarks').addEventListener('click', () => {
            panel.style.display = 'none';
        });
        
        document.body.appendChild(panel);
    }

    setupQuickPreview() {
        // Quick preview on hover
        document.addEventListener('mouseover', (e) => {
            const link = e.target.closest('a[href^="http"]');
            if (link && e.ctrlKey) {
                // Show preview (simplified)
                this.showLinkPreview(link.href, e);
            }
        });
    }

    showLinkPreview(url, event) {
        // Simplified preview - could be enhanced with iframe
        const preview = document.createElement('div');
        preview.className = 'link-preview';
        preview.style.cssText = `
            position: fixed;
            left: ${event.clientX + 20}px;
            top: ${event.clientY}px;
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 15px;
            max-width: 300px;
            z-index: 10000;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5);
        `;
        preview.innerHTML = `<div style="color: var(--text-primary);">${url}</div>`;
        document.body.appendChild(preview);
        
        setTimeout(() => preview.remove(), 3000);
    }

    setupBulkActions() {
        // Select multiple items
        let isSelectMode = false;
        
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + Shift + S - Toggle select mode
            if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'S') {
                e.preventDefault();
                isSelectMode = !isSelectMode;
                document.body.classList.toggle('select-mode', isSelectMode);
                this.showNotification(isSelectMode ? 'Select mode enabled' : 'Select mode disabled', 'info');
            }
        });
    }

    showNotification(message, type = 'info') {
        if (window.Toast) {
            window.Toast[type](message);
        }
    }
}

// Initialize quick features
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.quickFeatures = new QuickFeatures();
    });
} else {
    window.quickFeatures = new QuickFeatures();
}

export default QuickFeatures;

