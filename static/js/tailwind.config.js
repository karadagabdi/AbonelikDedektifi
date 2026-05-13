tailwind.config = {
    darkMode: 'class',
    theme: {
        extend: {
            colors: {
                'lm-primary': '#17243d', 'lm-on-primary': '#ffffff',
                'lm-primary-container': '#d7e2ff', 'lm-on-primary-container': '#0d1b34',
                'lm-secondary': '#a6392f', 'lm-on-secondary': '#ffffff',
                'lm-secondary-container': '#ffdad5', 'lm-on-secondary-container': '#410001',
                'lm-surface': '#fbf8fb', 'lm-on-surface': '#1b1b1d',
                'lm-surface-variant': '#e4e2e4', 'lm-on-surface-variant': '#45474d',
                'lm-background': '#fbf8fb', 'lm-on-background': '#1b1b1d',
                'lm-outline': '#75777e', 'lm-outline-variant': '#c5c6ce',
                'lm-error': '#ba1a1a', 'lm-error-container': '#ffdad6',
                'lm-on-error': '#ffffff', 'lm-success': '#2e7d32',
                'lm-success-container': '#e8f5e9',

                'dm-primary': '#E8E6E1', 'dm-on-primary': '#1A1D23',
                'dm-primary-container': '#2d3a54', 'dm-on-primary-container': '#97a4c3',
                'dm-secondary': '#FF7B6C', 'dm-on-secondary': '#1A1D23',
                'dm-secondary-container': '#FF7B6C', 'dm-on-secondary-container': '#1A1D23',
                'dm-surface': '#1e1e1e', 'dm-on-surface': '#E8E6E1',
                'dm-surface-variant': '#2a2a2a', 'dm-on-surface-variant': '#E8E6E1',
                'dm-background': '#000000', 'dm-on-background': '#E8E6E1',
                'dm-outline': '#3a3f4b', 'dm-outline-variant': '#3a3f4b',
                'dm-error': '#ff5449', 'dm-error-container': '#93000a',
                'dm-on-error': '#ffffff', 'dm-success': '#4caf50',
                'dm-success-container': '#1b5e20',
            },
            fontFamily: { 'sans': ['Hanken Grotesk', 'system-ui', 'sans-serif'] },
            spacing: { 'base': '8px', 'element': '16px', 'section': '32px', 'container': '24px' },
            borderRadius: { 'card': '16px', 'button': '12px', 'chip': '9999px' },
            fontSize: {
                'display': ['32px', { lineHeight: '40px', letterSpacing: '-0.02em', fontWeight: '700' }],
                'headline': ['24px', { lineHeight: '32px', letterSpacing: '-0.01em', fontWeight: '600' }],
                'title': ['18px', { lineHeight: '24px', fontWeight: '600' }],
                'body': ['16px', { lineHeight: '24px', fontWeight: '400' }],
                'small': ['14px', { lineHeight: '20px', fontWeight: '400' }],
                'label': ['12px', { lineHeight: '16px', letterSpacing: '0.05em', fontWeight: '600' }],
                'micro': ['10px', { lineHeight: '12px', fontWeight: '600' }],
            },
            boxShadow: {
                'card': '0 2px 8px rgba(0,0,0,0.04)',
                'card-dark': '0 2px 8px rgba(0,0,0,0.2)',
                'fab': '0 4px 12px rgba(0,0,0,0.15)',
                'nav': '0 -2px 8px rgba(0,0,0,0.04)',
            }
        }
    }
}
