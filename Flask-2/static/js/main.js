document.addEventListener('DOMContentLoaded', () => {
  const navLinks = document.querySelectorAll('a');
  navLinks.forEach((link) => {
    link.addEventListener('click', () => {
      if (link.getAttribute('href') === '#') {
        link.setAttribute('href', '#');
      }
    });
  });
});
