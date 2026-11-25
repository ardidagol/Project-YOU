/**
 * Project YOU Style Utilities (style.js)
 * ======================================
 * Non-intrusive script helper for theme detection, toast alerts,
 * and keyboard shortcuts without altering or overriding style.css.
 */

// Storage keys
const THEME_STORAGE_KEY = 'theme';

// ============================================================================
// Dark Mode Helper (Only toggles data-theme attribute on <html>)
// ============================================================================
export function isDarkMode() {
  if (typeof document === 'undefined') return false;
  return document.documentElement.getAttribute('data-theme') === 'dark';
}

export function setDarkMode(enableDark) {
  if (typeof document === 'undefined') return;
  const html = document.documentElement;

  if (enableDark) {
    html.setAttribute('data-theme', 'dark');
    localStorage.setItem(THEME_STORAGE_KEY, 'dark');
  } else {
    html.removeAttribute('data-theme');
    localStorage.setItem(THEME_STORAGE_KEY, 'light');
  }

  window.dispatchEvent(new CustomEvent('style:themeChanged', {
    detail: { isDark: enableDark }
  }));
}

export function toggleDarkMode() {
  const current = isDarkMode();
  setDarkMode(!current);
  return !current;
}

export function restoreDarkMode() {
  if (typeof localStorage === 'undefined' || typeof document === 'undefined') return;
  const saved = localStorage.getItem(THEME_STORAGE_KEY);
  if (saved === 'dark') {
    document.documentElement.setAttribute('data-theme', 'dark');
  } else if (saved === 'light') {
    document.documentElement.removeAttribute('data-theme');
  }
}

// ============================================================================
// Modern Floating Toast Notification (Self-contained)
// ============================================================================
export function showToast(message, type = 'info', duration = 3000) {
  if (typeof document === 'undefined') return;

  let container = document.getElementById('studio-toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'studio-toast-container';
    container.style.cssText = `
      position: fixed;
      top: 24px;
      right: 24px;
      z-index: 99999;
      display: flex;
      flex-direction: column;
      gap: 10px;
      pointer-events: none;
    `;
    document.body.appendChild(container);
  }

  const isDark = isDarkMode();
  const colors = {
    success: '#10b981',
    error: '#ef4444',
    warning: '#f59e0b',
    info: '#0284c7'
  };

  const accent = colors[type] || colors.info;

  const toast = document.createElement('div');
  toast.style.cssText = `
    min-width: 250px;
    max-width: 380px;
    background: ${isDark ? '#0f2620' : '#ffffff'};
    color: ${isDark ? '#f1f5f9' : '#1a1a1a'};
    border-left: 4px solid ${accent};
    border-radius: 8px;
    padding: 12px 16px;
    font-size: 13.5px;
    font-weight: 500;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
    display: flex;
    align-items: center;
    gap: 10px;
    opacity: 0;
    transform: translateY(-8px);
    transition: all 0.25s ease;
    pointer-events: auto;
    border-top: 1px solid ${isDark ? 'rgba(59, 157, 130, 0.2)' : '#e9ecef'};
    border-right: 1px solid ${isDark ? 'rgba(59, 157, 130, 0.2)' : '#e9ecef'};
    border-bottom: 1px solid ${isDark ? 'rgba(59, 157, 130, 0.2)' : '#e9ecef'};
  `;

  toast.innerHTML = `
    <span style="flex: 1; line-height: 1.4;">${message}</span>
    <button style="background:none;border:none;color:${isDark ? '#7fa99d' : '#9ca3af'};cursor:pointer;font-size:16px;padding:0 2px;" onclick="this.parentElement.remove()">
      &times;
    </button>
  `;

  container.appendChild(toast);

  requestAnimationFrame(() => {
    toast.style.opacity = '1';
    toast.style.transform = 'translateY(0)';
  });

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(-8px)';
    setTimeout(() => toast.remove(), 250);
  }, duration);
}

// ============================================================================
// Clean up any legacy style overrides that might have been injected
// ============================================================================
export function cleanupLegacyOverrides() {
  if (typeof document === 'undefined') return;
  const legacyIds = [
    'axion-dynamic-font-override',
    'axion-color-theme-override',
    'color-theme-inline-override',
    'dynamic-font-override'
  ];
  legacyIds.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.remove();
  });

  // Remove any misplaced classes from container
  const container = document.querySelector('.app-container');
  if (container) {
    container.classList.remove('sidebar-collapsed');
  }
}

// ============================================================================
// Global Init
// ============================================================================
export function init() {
  if (typeof window === 'undefined') return;

  // Clean up any rogue styles from old attempts
  cleanupLegacyOverrides();

  // Restore dark mode
  restoreDarkMode();

  // Keyboard shortcut listener (Ctrl+K or Cmd+K for search)
  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'f')) {
      const searchInput = document.querySelector('.search-bar input');
      if (searchInput) {
        e.preventDefault();
        searchInput.focus();
        searchInput.select?.();
      }
    }
  });
}

// Auto-run non-intrusively in browser
if (typeof window !== 'undefined') {
  cleanupLegacyOverrides();
  restoreDarkMode();

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  window.StyleHelper = {
    init,
    isDarkMode,
    setDarkMode,
    toggleDarkMode,
    restoreDarkMode,
    showToast,
    cleanupLegacyOverrides
  };
}

export default {
  init,
  isDarkMode,
  setDarkMode,
  toggleDarkMode,
  restoreDarkMode,
  showToast,
  cleanupLegacyOverrides
};
