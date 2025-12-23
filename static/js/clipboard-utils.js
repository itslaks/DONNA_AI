/**
 * clipboard-utils.js
 * Copy/paste functionality and clipboard utilities
 */

class ClipboardManager {
    constructor() {
        this.clipboardHistory = [];
        this.maxHistorySize = 50;
        this.init();
    }

    init() {
        // Add copy buttons to various elements
        this.addCopyButtons();
        
        // Add keyboard shortcuts
        this.setupKeyboardShortcuts();
        
        // Add right-click context menu
        this.setupContextMenu();
        
        // Monitor clipboard changes (if supported)
        this.monitorClipboard();
        
        // Add copy functionality to search results
        this.enhanceSearchResults();
    }

    async copyToClipboard(text, showNotification = true) {
        try {
            // Try modern clipboard API first
            if (navigator.clipboard && navigator.clipboard.writeText) {
                await navigator.clipboard.writeText(text);
            } else {
                // Fallback for older browsers
                const textArea = document.createElement('textarea');
                textArea.value = text;
                textArea.style.position = 'fixed';
                textArea.style.left = '-999999px';
                textArea.style.top = '-999999px';
                document.body.appendChild(textArea);
                textArea.focus();
                textArea.select();
                document.execCommand('copy');
                document.body.removeChild(textArea);
            }
            
            // Add to history
            this.addToHistory(text);
            
            if (showNotification) {
                this.showCopyNotification(text);
            }
            
            return true;
        } catch (err) {
            console.error('Failed to copy:', err);
            if (showNotification) {
                this.showError('Failed to copy to clipboard');
            }
            return false;
        }
    }

    async pasteFromClipboard() {
        try {
            if (navigator.clipboard && navigator.clipboard.readText) {
                return await navigator.clipboard.readText();
            } else {
                // Fallback - show paste input
                return this.showPasteInput();
            }
        } catch (err) {
            console.error('Failed to paste:', err);
            return this.showPasteInput();
        }
    }

    addToHistory(text) {
        // Avoid duplicates
        this.clipboardHistory = this.clipboardHistory.filter(item => item !== text);
        this.clipboardHistory.unshift(text);
        
        // Limit history size
        if (this.clipboardHistory.length > this.maxHistorySize) {
            this.clipboardHistory = this.clipboardHistory.slice(0, this.maxHistorySize);
        }
        
        // Save to localStorage
        try {
            localStorage.setItem('donna_clipboard_history', JSON.stringify(this.clipboardHistory));
        } catch (e) {
            console.warn('Failed to save clipboard history:', e);
        }
    }

    loadHistory() {
        try {
            const saved = localStorage.getItem('donna_clipboard_history');
            if (saved) {
                this.clipboardHistory = JSON.parse(saved);
            }
        } catch (e) {
            console.warn('Failed to load clipboard history:', e);
        }
    }

    addCopyButtons() {
        // Add copy buttons to code blocks, URLs, and text snippets
        const observer = new MutationObserver(() => {
            this.enhanceElements();
        });
        
        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
        
        // Initial enhancement
        this.enhanceElements();
    }

    enhanceElements() {
        // Add copy buttons to URLs
        document.querySelectorAll('a[href^="http"], .url, [data-url]').forEach(el => {
            if (!el.querySelector('.copy-btn')) {
                const url = el.href || el.getAttribute('data-url') || el.textContent.trim();
                if (url && url.startsWith('http')) {
                    this.addCopyButton(el, url, 'Copy URL');
                }
            }
        });

        // Add copy buttons to code blocks
        document.querySelectorAll('code, pre, .code-block').forEach(el => {
            if (!el.querySelector('.copy-btn')) {
                const text = el.textContent.trim();
                if (text) {
                    this.addCopyButton(el, text, 'Copy code');
                }
            }
        });

        // Add copy buttons to search results
        document.querySelectorAll('[data-result-id], .search-result, .result-item').forEach(el => {
            if (!el.querySelector('.copy-btn')) {
                const title = el.querySelector('.title, h3, h4')?.textContent || '';
                const snippet = el.querySelector('.snippet, .description')?.textContent || '';
                const url = el.querySelector('a')?.href || '';
                const text = `${title}\n${snippet}\n${url}`.trim();
                if (text) {
                    this.addCopyButton(el, text, 'Copy result');
                }
            }
        });
    }

    addCopyButton(parent, text, tooltip = 'Copy') {
        const btn = document.createElement('button');
        btn.className = 'copy-btn';
        btn.innerHTML = '<i class="fa-solid fa-copy"></i>';
        btn.title = tooltip;
        btn.style.cssText = `
            position: absolute;
            top: 8px;
            right: 8px;
            background: rgba(255, 107, 53, 0.1);
            border: 1px solid rgba(255, 107, 53, 0.3);
            border-radius: 6px;
            padding: 6px 10px;
            color: var(--orange-primary);
            cursor: pointer;
            opacity: 0;
            transition: all 0.2s;
            z-index: 10;
            font-size: 12px;
        `;
        
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            this.copyToClipboard(text);
            btn.innerHTML = '<i class="fa-solid fa-check"></i>';
            setTimeout(() => {
                btn.innerHTML = '<i class="fa-solid fa-copy"></i>';
            }, 2000);
        });
        
        // Show on hover
        if (parent.style.position !== 'absolute' && parent.style.position !== 'relative') {
            parent.style.position = 'relative';
        }
        
        parent.addEventListener('mouseenter', () => {
            btn.style.opacity = '1';
        });
        
        parent.addEventListener('mouseleave', () => {
            btn.style.opacity = '0';
        });
        
        parent.appendChild(btn);
    }

    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + C on selected text - enhanced copy
            if ((e.ctrlKey || e.metaKey) && e.key === 'c') {
                const selection = window.getSelection().toString();
                if (selection && selection.length > 0) {
                    // Store selection for quick access
                    this.addToHistory(selection);
                }
            }
            
            // Ctrl/Cmd + Shift + C - Copy current page URL
            if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'C') {
                e.preventDefault();
                this.copyToClipboard(window.location.href, true);
            }
            
            // Ctrl/Cmd + Shift + V - Paste and search
            if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'V') {
                e.preventDefault();
                this.pasteAndSearch();
            }
            
            // Ctrl/Cmd + K then C - Quick copy menu
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                setTimeout(() => {
                    if (e.shiftKey) {
                        this.showQuickCopyMenu();
                    }
                }, 100);
            }
        });
    }

    setupContextMenu() {
        document.addEventListener('contextmenu', (e) => {
            const target = e.target;
            const selection = window.getSelection().toString();
            
            // Show custom context menu for selected text
            if (selection && selection.length > 0) {
                e.preventDefault();
                this.showContextMenu(e, selection, target);
            }
        });
    }

    showContextMenu(e, text, target) {
        // Remove existing menu
        const existing = document.querySelector('.custom-context-menu');
        if (existing) existing.remove();
        
        const menu = document.createElement('div');
        menu.className = 'custom-context-menu';
        menu.style.cssText = `
            position: fixed;
            left: ${e.clientX}px;
            top: ${e.clientY}px;
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 8px 0;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5);
            z-index: 10000;
            min-width: 200px;
        `;
        
        const items = [
            { label: 'Copy', icon: 'fa-copy', action: () => this.copyToClipboard(text) },
            { label: 'Copy as URL', icon: 'fa-link', action: () => this.copyToClipboard(text, true) },
            { label: 'Search this', icon: 'fa-search', action: () => this.searchText(text) },
            { label: 'Add to notes', icon: 'fa-note-sticky', action: () => this.addToNotes(text) },
        ];
        
        items.forEach(item => {
            const menuItem = document.createElement('div');
            menuItem.style.cssText = `
                padding: 10px 20px;
                cursor: pointer;
                display: flex;
                align-items: center;
                gap: 10px;
                color: var(--text-primary);
                transition: background 0.2s;
            `;
            menuItem.innerHTML = `<i class="fa-solid ${item.icon}"></i> ${item.label}`;
            menuItem.addEventListener('mouseenter', () => {
                menuItem.style.background = 'var(--bg-tertiary)';
            });
            menuItem.addEventListener('mouseleave', () => {
                menuItem.style.background = 'transparent';
            });
            menuItem.addEventListener('click', () => {
                item.action();
                menu.remove();
            });
            menu.appendChild(menuItem);
        });
        
        document.body.appendChild(menu);
        
        // Close on click outside
        setTimeout(() => {
            document.addEventListener('click', function closeMenu() {
                menu.remove();
                document.removeEventListener('click', closeMenu);
            }, { once: true });
        }, 100);
    }

    async pasteAndSearch() {
        const text = await this.pasteFromClipboard();
        if (text && window.UI && window.UI.searchInput) {
            window.UI.searchInput.value = text;
            window.UI.searchInput.focus();
            // Trigger search if there's a search function
            if (window.handleSearch) {
                window.handleSearch();
            }
        }
    }

    searchText(text) {
        if (window.UI && window.UI.searchInput) {
            window.UI.searchInput.value = text;
            window.UI.searchInput.focus();
            if (window.handleSearch) {
                window.handleSearch();
            }
        }
    }

    addToNotes(text) {
        // Create or update notes
        const notes = JSON.parse(localStorage.getItem('donna_notes') || '[]');
        notes.push({
            text: text,
            timestamp: new Date().toISOString(),
            id: Date.now()
        });
        localStorage.setItem('donna_notes', JSON.stringify(notes));
        this.showNotification('Added to notes', 'success');
    }

    showQuickCopyMenu() {
        // Show clipboard history
        const menu = document.createElement('div');
        menu.className = 'quick-copy-menu';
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
            max-width: 500px;
            max-height: 400px;
            overflow-y: auto;
        `;
        
        menu.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                <h3 style="color: var(--orange-primary); margin: 0;">Clipboard History</h3>
                <button class="close-btn" style="background: transparent; border: none; color: var(--text-secondary); cursor: pointer; font-size: 20px;">×</button>
            </div>
            <div class="clipboard-items"></div>
        `;
        
        const itemsContainer = menu.querySelector('.clipboard-items');
        this.loadHistory();
        
        if (this.clipboardHistory.length === 0) {
            itemsContainer.innerHTML = '<p style="color: var(--text-muted); text-align: center; padding: 20px;">No clipboard history</p>';
        } else {
            this.clipboardHistory.slice(0, 10).forEach((item, index) => {
                const itemEl = document.createElement('div');
                itemEl.style.cssText = `
                    padding: 12px;
                    margin-bottom: 8px;
                    background: var(--bg-tertiary);
                    border-radius: 8px;
                    cursor: pointer;
                    transition: all 0.2s;
                    border: 1px solid transparent;
                `;
                itemEl.innerHTML = `
                    <div style="color: var(--text-primary); font-size: 14px; margin-bottom: 4px;">
                        ${item.substring(0, 100)}${item.length > 100 ? '...' : ''}
                    </div>
                    <div style="color: var(--text-muted); font-size: 12px;">
                        Click to copy
                    </div>
                `;
                itemEl.addEventListener('click', () => {
                    this.copyToClipboard(item);
                    menu.remove();
                });
                itemEl.addEventListener('mouseenter', () => {
                    itemEl.style.borderColor = 'var(--orange-primary)';
                    itemEl.style.background = 'var(--bg-secondary)';
                });
                itemsContainer.appendChild(itemEl);
            });
        }
        
        menu.querySelector('.close-btn').addEventListener('click', () => menu.remove());
        document.body.appendChild(menu);
    }

    showPasteInput() {
        return new Promise((resolve) => {
            const modal = document.createElement('div');
            modal.style.cssText = `
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0, 0, 0, 0.7);
                z-index: 10000;
                display: flex;
                align-items: center;
                justify-content: center;
            `;
            
            const input = document.createElement('textarea');
            input.placeholder = 'Paste text here (Ctrl/Cmd + V)';
            input.style.cssText = `
                width: 500px;
                height: 200px;
                padding: 20px;
                background: var(--bg-secondary);
                border: 1px solid var(--border-color);
                border-radius: 12px;
                color: var(--text-primary);
                font-size: 14px;
                resize: vertical;
            `;
            
            const btn = document.createElement('button');
            btn.textContent = 'Use Text';
            btn.style.cssText = `
                margin-top: 10px;
                padding: 10px 20px;
                background: var(--orange-primary);
                border: none;
                border-radius: 8px;
                color: white;
                cursor: pointer;
            `;
            
            const container = document.createElement('div');
            container.appendChild(input);
            container.appendChild(btn);
            modal.appendChild(container);
            document.body.appendChild(modal);
            
            input.focus();
            
            btn.addEventListener('click', () => {
                resolve(input.value);
                modal.remove();
            });
            
            input.addEventListener('keydown', (e) => {
                if (e.key === 'Escape') {
                    resolve('');
                    modal.remove();
                }
            });
        });
    }

    enhanceSearchResults() {
        // This will be called when search results are displayed
        // Already handled by enhanceElements() via MutationObserver
    }

    monitorClipboard() {
        // Monitor clipboard changes (limited browser support)
        if (navigator.clipboard && navigator.clipboard.readText) {
            setInterval(async () => {
                try {
                    const text = await navigator.clipboard.readText();
                    if (text && !this.clipboardHistory.includes(text)) {
                        this.addToHistory(text);
                    }
                } catch (e) {
                    // Clipboard access denied or not available
                }
            }, 5000); // Check every 5 seconds
        }
    }

    showCopyNotification(text) {
        if (window.Toast) {
            const preview = text.length > 50 ? text.substring(0, 50) + '...' : text;
            window.Toast.success(`Copied: ${preview}`, 2000);
        } else {
            // Fallback notification
            const notification = document.createElement('div');
            notification.style.cssText = `
                position: fixed;
                bottom: 20px;
                right: 20px;
                background: var(--success);
                color: white;
                padding: 12px 20px;
                border-radius: 8px;
                z-index: 10000;
                animation: slide-in-blurred-right 0.3s;
            `;
            notification.textContent = '✓ Copied to clipboard';
            document.body.appendChild(notification);
            setTimeout(() => notification.remove(), 2000);
        }
    }

    showError(message) {
        if (window.Toast) {
            window.Toast.error(message);
        }
    }

    showNotification(message, type = 'info') {
        if (window.Toast) {
            window.Toast[type](message);
        }
    }
}

// Initialize clipboard manager
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.clipboardManager = new ClipboardManager();
    });
} else {
    window.clipboardManager = new ClipboardManager();
}

export default ClipboardManager;

