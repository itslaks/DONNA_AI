/**
 * Keyboard Shortcuts Handler
 * Provides keyboard navigation and shortcuts for DONNA AI
 */

const shortcuts = {
  'ctrl+k': { action: 'focusSearch', description: 'Focus search input' },
  'ctrl+/': { action: 'showShortcuts', description: 'Show keyboard shortcuts' },
  'escape': { action: 'closeModals', description: 'Close modals/dialogs' },
  'ctrl+enter': { action: 'submitSearch', description: 'Submit search' },
  'ctrl+h': { action: 'goHome', description: 'Go to home' },
  'ctrl+a': { action: 'goAnalytics', description: 'Go to analytics' },
  'ctrl+r': { action: 'goReports', description: 'Go to reports' },
};

let shortcutHandlers = {};

export function initKeyboardShortcuts() {
  // Register shortcut handlers
  shortcutHandlers = {
    focusSearch: () => {
      // Prefer the main DONNA search box, then fall back to any visible text input
      const searchInput =
        document.getElementById('search-query') ||
        document.getElementById('search-input') ||
        document.querySelector('input[type="text"][placeholder*="search" i]');
      if (searchInput) {
        searchInput.focus();
        searchInput.select();
        if (window.Toast) {
          window.Toast.info('Search input focused', { duration: 2000 });
        }
      }
    },
    
    showShortcuts: () => {
      showShortcutsModal();
    },
    
    closeModals: () => {
      const modals = document.querySelectorAll('[style*="position: fixed"]');
      modals.forEach(modal => {
        if (modal.style.zIndex === '10000' || modal.style.zIndex === '1000') {
          modal.remove();
        }
      });
    },
    
    submitSearch: (e) => {
      e.preventDefault();
      const searchForm = document.querySelector('form[onsubmit*="handleSearchSubmit"]') ||
                         document.querySelector('form');
      if (searchForm) {
        const submitBtn = searchForm.querySelector('button[type="submit"]');
        if (submitBtn && !submitBtn.disabled) {
          submitBtn.click();
        }
      }
    },
    
    goHome: (e) => {
      e.preventDefault();
      if (window.switchView) {
        window.switchView('home');
      }
    },
    
    goAnalytics: (e) => {
      e.preventDefault();
      if (window.switchView) {
        window.switchView('analytics');
      }
    },
    
    goReports: (e) => {
      e.preventDefault();
      if (window.switchView) {
        window.switchView('reports');
      }
    },
  };
  
  // Add keyboard event listener
  document.addEventListener('keydown', handleKeyboardShortcut);
  
  // Show hint on first load
  setTimeout(() => {
    if (!localStorage.getItem('donna_shortcuts_shown')) {
      showShortcutHint();
      localStorage.setItem('donna_shortcuts_shown', 'true');
    }
  }, 3000);
}

function handleKeyboardShortcut(e) {
  // Build shortcut string
  const parts = [];
  if (e.ctrlKey || e.metaKey) parts.push('ctrl');
  if (e.altKey) parts.push('alt');
  if (e.shiftKey) parts.push('shift');
  
  // Handle special keys
  if (e.key === 'Escape') {
    parts.push('escape');
  } else if (e.key === 'Enter') {
    parts.push('enter');
  } else if (e.key.length === 1) {
    parts.push(e.key.toLowerCase());
  } else {
    return; // Not a recognized shortcut
  }
  
  const shortcut = parts.join('+');
  const handler = shortcuts[shortcut];
  
  if (handler && shortcutHandlers[handler.action]) {
    e.preventDefault();
    shortcutHandlers[handler.action](e);
  }
}

function showShortcutsModal() {
  const modal = document.createElement('div');
  modal.style.cssText = `
    position: fixed; top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0, 0, 0, 0.8); backdrop-filter: blur(10px);
    z-index: 10000; display: flex; align-items: center; justify-content: center;
    padding: 20px; animation: fadeInScale 0.3s;
  `;
  
  const shortcutList = Object.entries(shortcuts).map(([key, value]) => {
    const keyDisplay = key.split('+').map(k => {
      if (k === 'ctrl') return navigator.platform.includes('Mac') ? '⌘' : 'Ctrl';
      if (k === 'alt') return 'Alt';
      if (k === 'shift') return 'Shift';
      if (k === 'escape') return 'Esc';
      if (k === 'enter') return 'Enter';
      return k.toUpperCase();
    }).join(' + ');
    
    return `
      <div style="display: flex; justify-content: space-between; align-items: center; padding: 12px; border-bottom: 1px solid rgba(255, 107, 53, 0.1);">
        <span style="color: var(--text-secondary);">${value.description}</span>
        <span class="keyboard-shortcut">
          ${keyDisplay.split(' + ').map(k => `<kbd>${k}</kbd>`).join(' + ')}
        </span>
      </div>
    `;
  }).join('');
  
  modal.innerHTML = `
    <div style="background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: 16px; padding: 24px; max-width: 600px; width: 100%; max-height: 80vh; overflow-y: auto; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
        <h2 style="margin: 0; color: var(--orange-primary); display: flex; align-items: center; gap: 12px;">
          <i class="fa-solid fa-keyboard"></i>
          Keyboard Shortcuts
        </h2>
        <button onclick="this.closest('[style*=\"position: fixed\"]').remove()" 
                style="background: transparent; border: none; color: var(--text-secondary); font-size: 24px; cursor: pointer; padding: 0; width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; border-radius: 8px; transition: all 0.3s;"
                onmouseover="this.style.background='rgba(255,107,53,0.1)'; this.style.color='var(--orange-primary)'"
                onmouseout="this.style.background='transparent'; this.style.color='var(--text-secondary)'">
          <i class="fa-solid fa-times"></i>
        </button>
      </div>
      <div style="background: rgba(255, 107, 53, 0.05); border-radius: 12px; overflow: hidden;">
        ${shortcutList}
      </div>
      <div style="margin-top: 20px; padding: 12px; background: rgba(255, 107, 53, 0.1); border-radius: 8px; text-align: center; color: var(--text-secondary); font-size: 12px;">
        <i class="fa-solid fa-info-circle" style="margin-right: 6px;"></i>
        Press <kbd style="padding: 2px 6px; background: rgba(255, 107, 53, 0.2); border: 1px solid rgba(255, 107, 53, 0.3); border-radius: 4px; color: var(--orange-primary);">Esc</kbd> to close
      </div>
    </div>
  `;
  
  modal.addEventListener('click', (e) => {
    if (e.target === modal) modal.remove();
  });
  
  // Close on Escape
  const closeOnEscape = (e) => {
    if (e.key === 'Escape') {
      modal.remove();
      document.removeEventListener('keydown', closeOnEscape);
    }
  };
  document.addEventListener('keydown', closeOnEscape);
  
  document.body.appendChild(modal);
}

function showShortcutHint() {
  if (window.Toast) {
    window.Toast.info('💡 Press Ctrl+/ to see keyboard shortcuts', { duration: 5000 });
  }
}

