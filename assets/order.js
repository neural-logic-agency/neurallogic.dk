/* One film. #film-85 opens it at second 85, from a click here or from a link somebody was sent.
   Without script the player keeps its own controls and the questions still open. */
(function () {
  var box = document.querySelector('.player'), v = box.querySelector('video'), end = box.querySelector('.end');
  var marks = [].slice.call(document.querySelectorAll('.claims a')), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  v.controls = false;
  function read(hash) { var m = /^#film-(\d+)$/.exec(hash || ''); return m ? +m[1] : null; }
  function play(t) {
    var seek = function () { v.currentTime = t; };
    if (v.readyState) seek(); else v.addEventListener('loadedmetadata', seek, { once: true });
    box.classList.remove('done'); box.classList.add('run'); end.hidden = true;
    var r = box.getBoundingClientRect();
    if (r.top < 70 || r.bottom > innerHeight) box.scrollIntoView({ block: r.height > innerHeight - 90 ? 'start' : 'center', behavior: calm ? 'auto' : 'smooth' });
    if (!v.readyState) v.load();   // Safari needs this after a shared link; it also makes a phone choose the small file
    var p = v.play(); if (p) p.catch(function () { box.classList.remove('run'); v.controls = false; });   // no sound allowed yet: the button waits at the right second
    v.focus({ preventScroll: true });
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#film-"]'); if (!a || e.metaKey || e.ctrlKey) return;
    var t = read(a.hash); if (t === null) return;
    e.preventDefault(); history.replaceState(null, '', a.hash);
    play(a.classList.contains('start') && v.currentTime || t);
  });
  addEventListener('hashchange', function () { var t = read(location.hash); if (t !== null) play(t); });
  v.addEventListener('play', function () { v.controls = true; box.classList.add('run'); box.classList.remove('done'); });
  v.addEventListener('ended', function () { if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen(); v.controls = false; box.classList.remove('run'); box.classList.add('done'); end.hidden = false; });
  v.addEventListener('timeupdate', function () { var now = null; marks.forEach(function (m) { if (+m.dataset.t <= v.currentTime + .3) now = m; }); marks.forEach(function (m) { m.classList.toggle('now', m === now); }); });
  if (read(location.hash) !== null) play(read(location.hash));
  [].forEach.call(document.querySelectorAll('.menu a'), function (a) { a.addEventListener('click', function () { document.querySelector('.menu').open = false; }); });
})();
