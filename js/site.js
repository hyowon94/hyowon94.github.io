// ---- Language (EN / KO) ----
const root = document.documentElement;
function setLang(l) {
  root.dataset.lang = l; root.lang = l;
  try { localStorage.setItem('lang', l); } catch {}
}
(function initLang() {
  let saved = null;
  try { saved = localStorage.getItem('lang'); } catch {}
  const fromHash = location.hash === '#ko' ? 'ko' : location.hash === '#en' ? 'en' : null;
  const browser = (navigator.language || '').toLowerCase().startsWith('ko') ? 'ko' : 'en';
  setLang(fromHash || saved || browser);
})();
document.getElementById('lang-toggle')?.addEventListener('click', () => {
  setLang(root.dataset.lang === 'en' ? 'ko' : 'en');
});

// ---- Top bar underline on scroll ----
const bar = document.querySelector('.topbar');
if (bar) addEventListener('scroll', () => bar.classList.toggle('scrolled', scrollY > 10), { passive: true });

// ---- Copy email ----
const copyBtn = document.getElementById('copy-email');
const toast = document.getElementById('toast');
function showToast(msg) {
  if (!toast) return;
  toast.textContent = msg; toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 1800);
}
copyBtn?.addEventListener('click', async () => {
  const ko = root.dataset.lang === 'ko';
  try { await navigator.clipboard.writeText(copyBtn.dataset.email); showToast(ko ? '이메일 주소를 복사했습니다' : 'Email address copied'); }
  catch { showToast(copyBtn.dataset.email); }
});

// ---- Placeholders for photos that are not there yet ----
document.querySelectorAll('img[data-ph]').forEach(img => {
  img.addEventListener('error', () => {
    const ph = document.createElement('div');
    ph.className = 'ph'; ph.textContent = img.dataset.ph;
    if (img.classList.contains('avatar')) ph.classList.add('avatar');
    img.replaceWith(ph);
  });
});

// ---- CV page: print / save as PDF ----
document.getElementById('print-cv')?.addEventListener('click', () => {
  try { window.print(); } catch { showToast('Use your browser menu: Print → Save as PDF'); }
});
