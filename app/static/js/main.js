document.addEventListener('DOMContentLoaded', () => {

  // ── Auto-dismiss alerts ─────────────────────────────
  document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
      alert.style.transition = 'opacity 0.5s, transform 0.5s';
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-8px)';
      setTimeout(() => alert.remove(), 500);
    }, 4500);
  });

  // ── Category filter pills ───────────────────────────
  document.querySelectorAll('.pill').forEach(pill => {
    pill.addEventListener('click', () => {
      document.querySelectorAll('.pill').forEach(p => p.classList.remove('active'));
      pill.classList.add('active');
    });
  });

  // ── Back to top button ──────────────────────────────
  const backToTop = document.getElementById('backToTop');
  if (backToTop) {
    window.addEventListener('scroll', () => {
      backToTop.classList.toggle('visible', window.scrollY > 400);
    });
  }

  // ── Sticky navbar shadow ────────────────────────────
  const navbar = document.querySelector('.navbar');
  if (navbar) {
    window.addEventListener('scroll', () => {
      navbar.style.boxShadow = window.scrollY > 10
        ? '0 2px 20px rgba(0,0,0,0.12)'
        : '0 1px 10px rgba(0,0,0,0.06)';
    });
  }

  // ── Star rating hover ───────────────────────────────
  // CSS handles this via sibling selectors, JS enhances feedback
  document.querySelectorAll('.star-label').forEach((label, idx, all) => {
    label.addEventListener('mouseenter', () => {
      all.forEach((l, i) => {
        l.style.color = i >= idx ? '#f0a500' : '#ddd';
      });
    });
    label.addEventListener('mouseleave', () => {
      all.forEach(l => l.style.color = '');
    });
  });

});

// ── Category filter redirect ────────────────────────
function filterProducts(cat) {
  if (cat === 'all') window.location.href = '/products';
  else window.location.href = '/search?q=' + encodeURIComponent(cat);
}
