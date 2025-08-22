# Theme System Documentation

## Overview

The Fairgreen Service Management System now includes a comprehensive light/dark theme system that allows users to switch between themes dynamically. The theme preference is persisted in the browser's localStorage and maintained across sessions.

## Features

- **Dynamic Theme Switching**: Toggle between light and dark modes with a single click
- **Persistent Preferences**: Theme choice is saved in localStorage and restored on page load
- **Smooth Transitions**: 300ms CSS transitions for seamless theme switching
- **Accessibility**: Proper ARIA labels and keyboard navigation support
- **Comprehensive Coverage**: All UI components adapt to theme changes
- **Brand Consistency**: Fairgreen green (#28a745) branding maintained across both themes

## Architecture

### CSS Variables System

The theme system is built on CSS custom properties (variables) with two main scopes:

#### Light Theme (`:root`)
```css
:root {
    --bs-body-bg: #ffffff;
    --bs-body-color: #212529;
    --bs-card-bg: #ffffff;
    --bs-card-border-color: #dee2e6;
    /* ... other light theme variables */
}
```

#### Dark Theme (`[data-bs-theme="dark"]`)
```css
[data-bs-theme="dark"] {
    --bs-body-bg: #212529;
    --bs-body-color: #ffffff;
    --bs-card-bg: #343a40;
    --bs-card-border-color: #495057;
    /* ... other dark theme variables */
}
```

### Key CSS Variables

| Variable | Light Theme | Dark Theme | Purpose |
|----------|-------------|------------|---------|
| `--bs-body-bg` | #ffffff | #212529 | Page background |
| `--bs-body-color` | #212529 | #ffffff | Text color |
| `--bs-card-bg` | #ffffff | #343a40 | Card backgrounds |
| `--bs-navbar-bg` | #f8f9fa | #343a40 | Navigation bar |
| `--bs-footer-bg` | #f8f9fa | #343a40 | Footer background |
| `--bs-table-striped-bg` | #f8f9fa | #2c3034 | Striped table rows |
| `--fgl-green` | #28a745 | #28a745 | Brand green (consistent) |
| `--fgl-dark-green` | #1e7e34 | #1e7e34 | Dark brand green |

## Implementation Details

### JavaScript Theme Manager

Located in `static/js/custom.js`, the `Theme` object handles:

```javascript
const Theme = {
    key: 'fgl-theme',
    
    init() {
        // Load saved theme or default to 'dark'
        const stored = localStorage.getItem(this.key) || 'dark';
        document.documentElement.setAttribute('data-bs-theme', stored);
        this.updateToggleIcon(stored);
        this.updateTooltip(stored);
    },
    
    toggle() {
        // Switch between light and dark themes
        // Save preference to localStorage
        // Update UI elements
    }
    
    // ... other methods
};
```

### Theme Toggle Button

The theme toggle is implemented as a circular button in the navbar:

```html
<button 
    id="theme-toggle" 
    class="theme-toggle" 
    type="button" 
    data-bs-toggle="tooltip" 
    title="Switch theme"
    aria-label="Toggle theme"
>
    <i id="theme-toggle-icon" class="bi bi-sun"></i>
</button>
```

## Usage

### For Developers

#### Adding New Components

When adding new UI components, use the theme variables instead of hardcoded colors:

```css
/* Good - Uses theme variables */
.my-component {
    background-color: var(--bs-card-bg);
    border-color: var(--bs-card-border-color);
    color: var(--bs-body-color);
}

/* Bad - Hardcoded colors */
.my-component {
    background-color: #ffffff;
    border-color: #dee2e6;
    color: #212529;
}
```

#### Adding New Theme Variables

1. Define the variable in both `:root` and `[data-bs-theme="dark"]` scopes
2. Use descriptive names that indicate the component or purpose
3. Ensure sufficient contrast ratios for accessibility

```css
:root {
    --my-custom-bg: #f8f9fa;
    --my-custom-text: #495057;
}

[data-bs-theme="dark"] {
    --my-custom-bg: #343a40;
    --my-custom-text: #adb5bd;
}
```

### For Users

1. **Theme Toggle**: Click the sun/moon icon in the top-right of the navbar
2. **Automatic Persistence**: Your theme choice is remembered across browser sessions
3. **Smooth Transitions**: Theme changes are animated for a pleasant experience

## Component Coverage

### Fully Themed Components

- ✅ Body and main content areas
- ✅ Navigation bar and menus
- ✅ Cards and containers
- ✅ Tables (including striped rows)
- ✅ Forms and input fields
- ✅ Alerts and notifications
- ✅ Buttons (except status badges for visibility)
- ✅ Dropdowns and modals
- ✅ Footer
- ✅ Signature pad
- ✅ Tooltips and popovers

### Status Badges

Status badges maintain their original colors for clear visual distinction:
- Pending: Yellow (#ffc107)
- In Progress: Cyan (#0dcaf0) 
- Completed: Green (#28a745)
- Under Repair: Orange (#fd7e14)

## Browser Support

The theme system works on all modern browsers that support:
- CSS Custom Properties (variables)
- localStorage API
- Modern JavaScript (ES6+)

### Tested Browsers
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Accessibility

- **ARIA Labels**: Theme toggle has proper `aria-label`
- **Keyboard Navigation**: Toggle button is keyboard accessible
- **Contrast Ratios**: All theme combinations meet WCAG 2.1 AA standards
- **Visual Feedback**: Hover and focus states are clearly indicated
- **Screen Readers**: Theme changes are announced appropriately

## Performance

- **CSS Variables**: Minimal performance impact, changes are instant
- **localStorage**: Theme preference is cached locally
- **Transitions**: Smooth 300ms transitions without blocking UI
- **No Flash**: Theme is applied immediately on page load

## Troubleshooting

### Common Issues

1. **Theme not persisting**: Check if localStorage is enabled in the browser
2. **Some elements not themed**: Ensure they use CSS variables instead of hardcoded colors
3. **Poor contrast**: Verify color combinations meet accessibility standards

### Debug Mode

Add this to browser console to debug theme state:
```javascript
console.log('Current theme:', document.documentElement.getAttribute('data-bs-theme'));
console.log('Stored theme:', localStorage.getItem('fgl-theme'));
```

## Future Enhancements

- **System Theme Detection**: Automatically use user's OS theme preference
- **High Contrast Mode**: Additional theme for accessibility
- **Custom Themes**: Allow users to create custom color schemes
- **Theme API**: Server-side theme preference storage for authenticated users

## Files Modified

- `static/css/custom.css`: Theme variables and component styles
- `static/js/custom.js`: Theme management JavaScript
- `templates/base/base.html`: Theme toggle button and alerts container
