/* The page works like Frida: a claim is a link to its source. #film-2-171 opens film 2 at second 171,
   from a click here or from a link somebody was sent. Without script the players keep their own controls. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); }, all = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var hero = $('.hero'), sky = $('.sky video'), still = $('.still'), top = $('header.over');
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches || (navigator.connection || {}).saveData;
  var stopped = false, players = all('.player');

  function skyPlay() { var p = sky.play(); if (p) p.catch(function () {}); }
  if (!calm) {
    sky.src = matchMedia('(max-width:700px)').matches ? sky.dataset.phone : sky.dataset.wide;
    skyPlay(); still.hidden = false;
    still.addEventListener('click', function () { stopped = !stopped; stopped ? sky.pause() : skyPlay(); still.textContent = stopped ? still.dataset.play : still.dataset.pause; });
    new IntersectionObserver(function (e) { if (stopped || hero.classList.contains('on')) return; e[0].isIntersecting ? skyPlay() : sky.pause(); }).observe(hero);
  }
  function bar() { top.classList.toggle('solid', scrollY > 60 || hero.classList.contains('on')); }
  addEventListener('scroll', bar, { passive: true }); bar();

  function shut() { $('video', $('.screen')).pause(); hero.classList.remove('on'); bar(); if (!calm && !stopped) skyPlay(); }
  $('.shut').addEventListener('click', function () { shut(); $('.act a').focus({ preventScroll: true }); });
  addEventListener('keydown', function (e) { if (e.key === 'Escape' && hero.classList.contains('on') && !document.fullscreenElement) shut(); });

  function play(n, t) {
    var box = $('.player[data-film="' + n + '"]'); if (!box) return;
    var v = $('video', box);
    if (n === 1) { hero.classList.add('on'); sky.pause(); } else if (hero.classList.contains('on')) shut();
    bar();
    var seek = function () { v.currentTime = t; };
    if (v.readyState) seek(); else v.addEventListener('loadedmetadata', seek, { once: true });
    box.classList.remove('done'); box.classList.add('run'); $('.end', box).hidden = true;
    var r = box.getBoundingClientRect();
    if (n === 1) scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' });
    else if (r.top < 70 || r.bottom > innerHeight) box.scrollIntoView({ block: r.height > innerHeight - 90 ? 'start' : 'center', behavior: calm ? 'auto' : 'smooth' });
    if (!v.readyState) v.load();   // Safari: play() straight after opening a shared link never starts without this; it also makes a phone choose the small file
    var p = v.play(); if (p) p.catch(function () { box.classList.remove('run'); v.controls = false; });   // a shared link may not start with sound: the button waits, already at the right second
    v.focus({ preventScroll: true });
  }
  function read(hash) { var m = /^#film-([1-4])-(\d+)$/.exec(hash || ''); return m && [+m[1], +m[2]]; }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href*="#film-"]'); if (!a || e.metaKey || e.ctrlKey) return;
    var f = read(a.hash); if (!f) return;
    e.preventDefault();
    var start = a.classList.contains('start') && $('video', a.parentNode).currentTime;
    history.replaceState(null, '', a.hash); play(f[0], start || f[1]);
  });
  addEventListener('hashchange', function () { var f = read(location.hash); if (f) play(f[0], f[1]); });

  players.forEach(function (box) {
    var v = $('video', box); v.controls = false; var marks = all('.claims a', box.closest('section'));
    v.addEventListener('play', function () { v.controls = true; box.classList.add('run'); box.classList.remove('done'); all('video', document).forEach(function (o) { if (o !== v && o !== sky) o.pause(); }); });
    v.addEventListener('ended', function () { if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen(); v.controls = false; box.classList.remove('run'); box.classList.add('done'); $('.end', box).hidden = false; });
    v.addEventListener('timeupdate', function () { var now = null; marks.forEach(function (m) { if (+m.dataset.t <= v.currentTime + .3) now = m; });
      marks.forEach(function (m) { m.classList.toggle('now', m === now); }); });
  });

  if (read(location.hash)) { var f0 = read(location.hash); play(f0[0], f0[1]); }

  var desk = $('.desk');
  if (!calm && 'IntersectionObserver' in window && desk.getBoundingClientRect().top > innerHeight) {
    desk.classList.add('wait');
    new IntersectionObserver(function (e, o) { if (e[0].isIntersecting) { desk.classList.remove('wait'); o.disconnect(); } }, { threshold: .35 }).observe(desk);
  }
  all('.menu a').forEach(function (a) { a.addEventListener('click', function () { $('.menu').open = false; }); });
})();
