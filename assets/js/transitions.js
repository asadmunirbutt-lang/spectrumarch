/* High-Craft Transitions Helper */

(function() {
  'use strict';

  // 1. LIQUID HEART - Favorite/Donation Button
  document.addEventListener('click', (e) => {
    if (e.target.classList.contains('liquid-heart')) {
      e.target.classList.toggle('active');
    }
  });

  // 2. TOGGLE SQUASH - Accordion Helper
  document.addEventListener('toggle', (e) => {
    if (e.target.tagName === 'DETAILS') {
      const toggle = e.target.querySelector('.toggle-squash');
      if (toggle) {
        toggle.setAttribute('aria-expanded', e.target.open);
      }
    }
  });

  // 3. ORIGIN-AWARE MENU
  document.addEventListener('click', (e) => {
    if (e.target.classList.contains('menu-trigger')) {
      const menu = e.target.nextElementSibling;
      if (menu && menu.classList.contains('menu-origin-aware')) {
        menu.classList.toggle('active');
        e.stopPropagation();
      }
    }
  });

  // Close menus when clicking outside
  document.addEventListener('click', () => {
    document.querySelectorAll('.menu-origin-aware.active').forEach(menu => {
      menu.classList.remove('active');
    });
  });

  // 4. TAP PILL GLIDE - Filter Pills
  document.addEventListener('click', (e) => {
    if (e.target.classList.contains('pill-glide')) {
      // Remove active from siblings
      e.target.parentElement.querySelectorAll('.pill-glide.active').forEach(pill => {
        if (pill !== e.target) pill.classList.remove('active');
      });
      e.target.classList.toggle('active');
    }
  });

  // 5. BUTTON TO PROGRESS - Form Submit
  document.addEventListener('click', (e) => {
    if (e.target.classList.contains('btn-progress')) {
      e.target.disabled = true;
      setTimeout(() => {
        e.target.disabled = false;
      }, 600);
    }
  });

  // 6. SEARCH EXPAND
  document.addEventListener('click', (e) => {
    if (e.target.classList.contains('search-expand-icon')) {
      const searchEl = e.target.closest('.search-expand');
      searchEl.classList.toggle('active');
      const input = searchEl.querySelector('input');
      if (input && searchEl.classList.contains('active')) {
        input.focus();
      }
    }
  });

  // Handle Escape key
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      document.querySelectorAll('.search-expand.active').forEach(el => {
        el.classList.remove('active');
      });
      document.querySelectorAll('.menu-origin-aware.active').forEach(el => {
        el.classList.remove('active');
      });
    }
  });

  // Respects prefers-reduced-motion
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.documentElement.style.setProperty('--animation-duration', '0.01ms');
  }
})();
