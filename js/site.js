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

// ---- Gallery lightbox ----
const lb = document.getElementById('lightbox');
const shots = [...document.querySelectorAll('.album a')];
let cur = -1;
function showShot(i) {
  if (!lb || !shots.length) return;
  cur = (i + shots.length) % shots.length;
  const a = shots[cur];
  document.getElementById('lb-img').src = a.href;
  document.getElementById('lb-cap').textContent = root.dataset.lang === 'ko' ? a.dataset.ko : a.dataset.en;
  lb.hidden = false; document.body.style.overflow = 'hidden';
}
function hideShot() { if (lb) { lb.hidden = true; document.body.style.overflow = ''; } }
shots.forEach((a, i) => a.addEventListener('click', e => { e.preventDefault(); showShot(i); }));
document.getElementById('lb-close')?.addEventListener('click', hideShot);
document.getElementById('lb-prev')?.addEventListener('click', e => { e.stopPropagation(); showShot(cur - 1); });
document.getElementById('lb-next')?.addEventListener('click', e => { e.stopPropagation(); showShot(cur + 1); });
lb?.addEventListener('click', e => { if (e.target === lb || e.target.tagName === 'FIGURE' || e.target.tagName === 'IMG') hideShot(); });
addEventListener('keydown', e => {
  if (!lb || lb.hidden) return;
  if (e.key === 'Escape') hideShot();
  else if (e.key === 'ArrowLeft') showShot(cur - 1);
  else if (e.key === 'ArrowRight') showShot(cur + 1);
});

// ---- CV page: print / save as PDF ----
document.getElementById('print-cv')?.addEventListener('click', () => {
  try { window.print(); } catch { showToast('Use your browser menu: Print → Save as PDF'); }
});
