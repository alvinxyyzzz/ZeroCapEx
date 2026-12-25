'use strict';
(() => {
  const panel = document.getElementById('figurePanel');
  const button = document.getElementById('motionControl');
  const entry = document.getElementById('entry');
  if (!panel || !button || !entry) return;
  const media = window.matchMedia('(prefers-reduced-motion: reduce)');
  let timer = null, playing = false;
  const key = 'zerocapex-opening-3.1';
  function markSeen() { try { sessionStorage.setItem(key, '1'); } catch (_) {} }
  function hasSeen() { try { return sessionStorage.getItem(key) === '1'; } catch (_) { return false; } }
  function finish() {
    clearTimeout(timer); timer = null; playing = false;
    panel.classList.remove('intro-playing'); button.textContent = 'Replay animation';
    button.hidden = media.matches;
    button.setAttribute('aria-label', 'Replay the illustrative opportunity flow');
  }
  function play() {
    if (media.matches) { finish(); return; }
    markSeen();
    clearTimeout(timer);
    panel.classList.remove('intro-playing');
    // Read dimensions once to restart CSS animation; no frame-by-frame layout.
    void panel.offsetWidth;
    panel.classList.add('intro-playing'); playing = true;
    button.hidden = false;
    button.textContent = 'Skip animation';
    button.setAttribute('aria-label', 'Skip the illustrative opportunity flow');
    timer = setTimeout(finish, 1840);
  }
  button.addEventListener('click', () => playing ? finish() : play());
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && playing) finish(); });
  media.addEventListener?.('change', finish);
  // Deep links and refresh stay useful without forcing an entry sequence.
  const filtered=[...new URLSearchParams(location.search).keys()].some(k=>['q','library','practice','country','sector','system','cap','energy','pay','status','scope','amount','carbon','benefit','stage','sort','page'].includes(k));
  if (!media.matches && !filtered && !location.hash && !hasSeen()) play();
  else finish();
})();
