(function () {
  var spacer = document.getElementById('scroll-spacer');
  var rail = document.querySelector('.chapter-rail');
  var scenes = [
    document.getElementById('scene-1'),
    document.getElementById('scene-2'),
    document.getElementById('scene-3'),
    document.getElementById('scene-4'),
    document.getElementById('scene-5')
  ];
  var dots = Array.prototype.slice.call(document.querySelectorAll('.chapter-dot'));

  var els = {
    s1Bg: scenes[0].querySelector('.layer-bg'),
    s1Title: document.getElementById('s1-title'),
    s1Mid: document.getElementById('s1-mid'),
    s1Near: document.getElementById('s1-near'),
    s1Sub: document.getElementById('s1-sub'),
    s2Bg: scenes[1].querySelector('.layer-bg'),
    s2Mid: document.getElementById('s2-mid'),
    s2Near: document.getElementById('s2-near'),
    s2Copy: document.getElementById('s2-copy'),
    s3Bg: scenes[2].querySelector('.layer-bg'),
    s3Mid: document.getElementById('s3-mid'),
    s3Near: document.getElementById('s3-near'),
    s3Copy: document.getElementById('s3-copy'),
    s4Bg: scenes[3].querySelector('.layer-bg'),
    s4Mid: document.getElementById('s4-mid'),
    s4Near: document.getElementById('s4-near'),
    s4Copy: document.getElementById('s4-copy'),
    s5Bg: scenes[4].querySelector('.layer-bg'),
    s5Near: document.getElementById('s5-near')
  };

  function clamp01(v) { return Math.max(0, Math.min(1, v)); }
  function invLerp(a, b, v) { return clamp01((v - a) / (b - a)); }
  function easeOut(t) { return 1 - Math.pow(1 - t, 3); }

  var desktopQuery = window.matchMedia('(min-width: 821px) and (prefers-reduced-motion: no-preference)');
  var rafId = null;
  var NAV_H = 80;

  function setSceneState(idx, visible, zIndex, clipInset) {
    var s = scenes[idx];
    if (!visible) {
      s.classList.remove('is-active');
      s.style.zIndex = 1;
      s.style.clipPath = 'inset(0 0 0 100%)';
      return;
    }
    s.classList.add('is-active');
    s.style.zIndex = zIndex;
    s.style.clipPath = clipInset || 'inset(0 0 0 0)';
  }

  function getSpacerScrollRange() {
    var stageH = Math.max(320, window.innerHeight - NAV_H);
    return Math.max(1, spacer.offsetHeight - stageH);
  }

  function render() {
    rafId = null;
    if (!desktopQuery.matches) return;

    var rect = spacer.getBoundingClientRect();
    var maxScroll = getSpacerScrollRange();
    var rawScrolled = NAV_H - rect.top;
    var p = clamp01(rawScrolled / maxScroll);

    // Hide right-edge chapter rail smoothly once user scrolls past sticky stage into VI V3.0 global footer
    if (rail) {
      rail.classList.toggle('is-hidden', rawScrolled > maxScroll + 80);
    }

    var activeIdx = 0;
    if (p >= 0.86) activeIdx = 4;
    else if (p >= 0.64) activeIdx = 3;
    else if (p >= 0.42) activeIdx = 2;
    else if (p >= 0.19) activeIdx = 1;
    dots.forEach(function (d, i) { d.classList.toggle('is-active', i === activeIdx); });

    if (p <= 0.26) {
      var t1 = invLerp(0, 0.24, p);
      setSceneState(0, true, 10, 'inset(0 0 0 0)');
      els.s1Bg.style.transform = 'scale(' + (1 + t1 * 0.08).toFixed(4) + ') translate3d(0,' + (-t1 * 18).toFixed(1) + 'px,0)';
      els.s1Title.style.transform = 'translate3d(0,' + (-t1 * 64).toFixed(1) + 'px,0) scale(' + (1 - t1 * 0.04).toFixed(4) + ')';
      els.s1Title.style.opacity = (1 - invLerp(0.14, 0.24, p)).toFixed(3);
      els.s1Mid.style.transform = 'translate3d(0,' + (-t1 * 120).toFixed(1) + 'px,0) scale(' + (1 + t1 * 0.09).toFixed(4) + ')';
      els.s1Near.style.transform = 'translate3d(0,' + (-t1 * 240).toFixed(1) + 'px,0) scale(' + (1 + t1 * 0.16).toFixed(4) + ')';
      els.s1Sub.style.opacity = (1 - invLerp(0.02, 0.12, p)).toFixed(3);
    } else {
      setSceneState(0, false);
    }

    if (p >= 0.18 && p <= 0.50) {
      var wIn2 = easeOut(invLerp(0.18, 0.25, p));
      var t2 = invLerp(0.22, 0.47, p);
      setSceneState(1, true, 20, 'inset(0 0 0 ' + ((1 - wIn2) * 100).toFixed(2) + '%)');
      els.s2Bg.style.transform = 'scale(' + (1.06 - t2 * 0.05).toFixed(4) + ') translate3d(' + (-t2 * 22).toFixed(1) + 'px,0,0)';
      els.s2Mid.style.transform = 'translate3d(' + ((1 - wIn2) * 70 - t2 * 38).toFixed(1) + 'px,' + (24 - t2 * 48).toFixed(1) + 'px,0) scale(' + (0.96 + t2 * 0.08).toFixed(4) + ')';
      els.s2Near.style.transform = 'translate3d(' + (-t2 * 140).toFixed(1) + 'px,' + (40 - t2 * 90).toFixed(1) + 'px,0)';
      var c2 = easeOut(invLerp(0.21, 0.28, p)) * (1 - invLerp(0.43, 0.49, p));
      els.s2Copy.style.opacity = c2.toFixed(3);
      els.s2Copy.style.transform = 'translate3d(0,' + ((1 - easeOut(invLerp(0.21, 0.28, p))) * 26).toFixed(1) + 'px,0)';
    } else {
      setSceneState(1, false);
    }

    if (p >= 0.42 && p <= 0.73) {
      var wIn3 = easeOut(invLerp(0.42, 0.49, p));
      var t3 = invLerp(0.46, 0.70, p);
      setSceneState(2, true, 30, 'inset(0 ' + ((1 - wIn3) * 100).toFixed(2) + '% 0 0)');
      els.s3Bg.style.transform = 'scale(' + (1 + t3 * 0.06).toFixed(4) + ') translate3d(' + (t3 * 22).toFixed(1) + 'px,0,0)';
      els.s3Mid.style.transform = 'translate3d(' + (-(1 - wIn3) * 65 + t3 * 36).toFixed(1) + 'px,' + (28 - t3 * 52).toFixed(1) + 'px,0) scale(' + (0.97 + t3 * 0.07).toFixed(4) + ')';
      els.s3Near.style.transform = 'translate3d(' + (t3 * 130).toFixed(1) + 'px,' + (36 - t3 * 88).toFixed(1) + 'px,0)';
      var c3 = easeOut(invLerp(0.45, 0.52, p)) * (1 - invLerp(0.66, 0.72, p));
      els.s3Copy.style.opacity = c3.toFixed(3);
      els.s3Copy.style.transform = 'translate3d(0,' + ((1 - easeOut(invLerp(0.45, 0.52, p))) * 26).toFixed(1) + 'px,0)';
    } else {
      setSceneState(2, false);
    }

    if (p >= 0.65 && p <= 0.92) {
      var wIn4 = easeOut(invLerp(0.65, 0.72, p));
      var t4 = invLerp(0.69, 0.90, p);
      setSceneState(3, true, 40, 'inset(' + ((1 - wIn4) * 100).toFixed(2) + '% 0 0 0)');
      els.s4Bg.style.transform = 'scale(' + (1.05 - t4 * 0.04).toFixed(4) + ') translate3d(0,' + (-t4 * 18).toFixed(1) + 'px,0)';
      els.s4Mid.style.transform = 'translate3d(' + (-t4 * 24).toFixed(1) + 'px,' + ((1 - wIn4) * 80 - t4 * 40).toFixed(1) + 'px,0) scale(' + (0.96 + t4 * 0.07).toFixed(4) + ')';
      els.s4Near.style.transform = 'translate3d(' + (-t4 * 110).toFixed(1) + 'px,' + (40 - t4 * 95).toFixed(1) + 'px,0)';
      var c4 = easeOut(invLerp(0.68, 0.75, p)) * (1 - invLerp(0.85, 0.91, p));
      els.s4Copy.style.opacity = c4.toFixed(3);
      els.s4Copy.style.transform = 'translate3d(0,' + ((1 - easeOut(invLerp(0.68, 0.75, p))) * 26).toFixed(1) + 'px,0)';
    } else {
      setSceneState(3, false);
    }

    if (p >= 0.85) {
      var wIn5 = easeOut(invLerp(0.85, 0.92, p));
      var t5 = invLerp(0.88, 1.0, p);
      setSceneState(4, true, 50, 'inset(' + ((1 - wIn5) * 100).toFixed(2) + '% 0 0 0)');
      els.s5Bg.style.transform = 'scale(' + (1.04 - t5 * 0.04).toFixed(4) + ')';
      els.s5Near.style.transform = 'translate3d(0,' + ((1 - wIn5) * 60 - t5 * 24).toFixed(1) + 'px,0)';
    } else {
      setSceneState(4, false);
    }
  }

  function scheduleRender() {
    if (!rafId) rafId = window.requestAnimationFrame(render);
  }

  window.addEventListener('scroll', scheduleRender, { passive: true });
  window.addEventListener('resize', scheduleRender, { passive: true });
  desktopQuery.addEventListener('change', scheduleRender);
  render();

  dots.forEach(function (dot) {
    dot.addEventListener('click', function () {
      var target = parseFloat(dot.getAttribute('data-target') || '0');
      var maxScroll = getSpacerScrollRange();
      window.scrollTo({ top: target * maxScroll, behavior: 'smooth' });
    });
  });

  var tabBtns = document.querySelectorAll('.tab-btn');
  var panels = {
    hyg: document.getElementById('panel-hyg'),
    hvtg: document.getElementById('panel-hvtg'),
    cores: document.getElementById('panel-cores')
  };

  tabBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var key = btn.getAttribute('data-tab');
      tabBtns.forEach(function (b) {
        var on = b === btn;
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      Object.keys(panels).forEach(function (k) {
        panels[k].classList.toggle('is-active', k === key);
      });
    });
  });

  var dialog = document.getElementById('dossier-dialog');
  var openBottom = document.getElementById('open-dossier-bottom');
  var closeBtn = document.getElementById('close-dossier');
  var closeBtn2 = document.getElementById('close-dossier-secondary');

  if (openBottom && dialog) {
    openBottom.addEventListener('click', function () {
      if (typeof dialog.showModal === 'function') dialog.showModal();
    });
  }

  [closeBtn, closeBtn2].forEach(function (btn) {
    if (btn && dialog) btn.addEventListener('click', function () { dialog.close(); });
  });

  if (dialog) {
    dialog.addEventListener('click', function (e) {
      if (e.target === dialog) dialog.close();
    });
  }
})();
