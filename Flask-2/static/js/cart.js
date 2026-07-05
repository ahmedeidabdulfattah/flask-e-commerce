document.addEventListener('DOMContentLoaded', () => {
  const cartButton = document.querySelector('[data-cart-button]');
  if (cartButton) {
    cartButton.addEventListener('click', () => {
      window.location.href = '/cart';
    });
  }
});
