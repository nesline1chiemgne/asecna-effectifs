/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        asecna: {
          // ---- Palette corporate (style AdminLTE / Bootstrap 5) ------------------
          bg: '#F6F9FC',
          card: '#FFFFFF',
          border: '#DEE2E6',
          text: '#212529',
          muted: '#6C757D',
          primary: '#0D47A1',
          'primary-hover': '#0B3E8F',
          blue: '#1976D2',
          'blue-light': '#E7F0FE',
          orange: '#F57C00',
          success: '#198754',
          danger:  '#DC3545',
          warning: '#FFC107',
          info:    '#0DCAF0',

          // ---- Palette dark mode (AdminLTE v4 dark) ------------------------------
          'dark-bg':      '#212529',
          'dark-card':    '#2A2E33',
          'dark-border':  '#3B4048',
          'dark-text':    '#E9ECEF',
          'dark-muted':   '#ADB5BD',
          'dark-sidebar': '#191C20',
          'dark-hover':   '#343A40',

          // ---- Alias legacy (conserves pour ne pas casser les composants) --------
          'blue-dark': '#0D47A1',
          gold: '#F57C00',
          'gold-light': '#FFB74D',
          navy: '#F6F9FC',
          'navy-soft': '#EEF2F7',
          surface: '#FFFFFF',
          'surface-light': '#FFFFFF',
          cream: '#F6F9FC',
          'cream-soft': '#EEF2F7',
        },
      },
      boxShadow: {
        card: '0 1px 2px 0 rgba(0, 0, 0, 0.06), 0 1px 3px 0 rgba(0, 0, 0, 0.08)',
        'card-hover': '0 4px 12px -2px rgba(0, 0, 0, 0.08)',
        sidebar: '2px 0 6px -2px rgba(0, 0, 0, 0.04)',
        'card-dark': '0 1px 2px 0 rgba(0, 0, 0, 0.4), 0 1px 3px 0 rgba(0, 0, 0, 0.5)',
      },
      animation: {
        'fade-in': 'fadeIn 0.25s ease-in-out',
        'slide-up': 'slideUp 0.25s ease-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { transform: 'translateY(8px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
      },
    },
  },
  plugins: [],
}
