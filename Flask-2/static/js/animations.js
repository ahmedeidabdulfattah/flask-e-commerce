document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-animate]').forEach((element, index) => {
    element.animate([
      { opacity: 0, transform: 'translateY(12px)' },
      { opacity: 1, transform: 'translateY(0)' }
    ], {
      duration: 420,
      delay: index * 80,
      fill: 'forwards'
    });
  });
});
