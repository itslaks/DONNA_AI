export const ThemeManager = {
  init(element) {
    const saved = localStorage.getItem('donna_theme');
    if (saved === 'light') {
      element.classList.add('light-theme');
    }
  },
  
  toggle(element) {
    element.classList.toggle('light-theme');
    const isLight = element.classList.contains('light-theme');
    localStorage.setItem('donna_theme', isLight ? 'light' : 'dark');
  }
};