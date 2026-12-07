// Small enhancements for the static site: mobile menu, registration carousel,
// masonry galleries, and placeholder handlers for donation / newsletter forms.
(function () {
  var CONTACT = 'usashjaorg@gmail.com';

  // ---- mobile menu
  var header = document.querySelector('.site-header');
  var burger = document.querySelector('.burger');
  var menu = document.querySelector('.mobile-menu');
  if (burger && menu) {
    burger.addEventListener('click', function () {
      var open = menu.hasAttribute('hidden');
      document.documentElement.style.setProperty('--header-h', header.getBoundingClientRect().height + 'px');
      if (open) { menu.removeAttribute('hidden'); } else { menu.setAttribute('hidden', ''); menu.classList.remove('folder-open'); }
      header.classList.toggle('menu-open', open);
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      document.body.style.overflow = open ? 'hidden' : '';
    });
    menu.querySelector('.mobile-folder-open').addEventListener('click', function () { menu.classList.add('folder-open'); });
    menu.querySelector('.mobile-folder-back').addEventListener('click', function () { menu.classList.remove('folder-open'); });
  }

  // ---- video thumbnails -> YouTube player on click
  document.querySelectorAll('.video-thumb').forEach(function (v) {
    v.addEventListener('click', function () {
      if (v.querySelector('iframe')) return;
      var f = document.createElement('iframe');
      f.src = v.getAttribute('data-embed'); f.title = v.getAttribute('data-title') || 'Video';
      f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      f.allowFullscreen = true;
      v.appendChild(f);
    });
  });

  // ---- desktop folder: toggle on click for touch devices
  document.querySelectorAll('.nav-folder-toggle').forEach(function (b) {
    b.addEventListener('click', function () { b.parentNode.classList.toggle('open'); });
  });

  // ---- registration cards: one-at-a-time carousel on phones
  document.querySelectorAll('.ul-carousel').forEach(function (c) {
    var items = c.querySelectorAll('.ul-item'), i = 0;
    function show() { items.forEach(function (el, k) { el.classList.toggle('current', k === i); }); }
    show();
    c.querySelector('.ul-prev').addEventListener('click', function () { i = (i - 1 + items.length) % items.length; show(); });
    c.querySelector('.ul-next').addEventListener('click', function () { i = (i + 1) % items.length; show(); });
  });

  // ---- masonry galleries: keep left-to-right order like the original
  function masonry(g) {
    var figs = g._figs || (g._figs = Array.prototype.slice.call(g.querySelectorAll('figure')));
    var cols = parseInt(getComputedStyle(g).getPropertyValue('--cols'), 10) || 1;
    if (g._cols === cols) return;
    g._cols = cols;
    g.innerHTML = '';
    var colEls = [], heights = [];
    for (var k = 0; k < cols; k++) { var d = document.createElement('div'); d.className = 'm-col'; g.appendChild(d); colEls.push(d); heights.push(0); }
    g.classList.add('js-masonry');
    figs.forEach(function (f) {
      var img = f.querySelector('img');
      var ratio = img && img.naturalWidth ? img.naturalHeight / img.naturalWidth : (parseFloat(img.getAttribute('data-ratio')) || 0.75);
      var min = heights.indexOf(Math.min.apply(null, heights));
      colEls[min].appendChild(f); heights[min] += ratio;
    });
  }
  var masonries = document.querySelectorAll('.gallery-masonry');
  if (masonries.length) {
    var run = function () { masonries.forEach(function (g) { g._cols = null; masonry(g); }); };
    // wait for image sizes so columns balance like the original
    var imgs = document.querySelectorAll('.gallery-masonry img');
    imgs.forEach(function (im) { im.loading = 'eager'; });
    Promise.all(Array.prototype.map.call(imgs, function (im) {
      return im.complete ? Promise.resolve() : new Promise(function (r) { im.onload = im.onerror = r; });
    })).then(run);
    var t; window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(function () { masonries.forEach(masonry); }, 150); });
  }

  // ---- donation form (placeholder until an online donation service is connected)
  document.querySelectorAll('form.donation-form').forEach(function (f) {
    var total = f.querySelector('.don-total-val'), custom = f.querySelector('.don-custom');
    function amount() {
      var v = f.querySelector('input[name=amount]:checked').value;
      if (v === 'custom') { var c = parseFloat(f.custom.value); return isNaN(c) ? 0 : c; }
      return parseFloat(v);
    }
    function update() {
      var isCustom = f.querySelector('input[name=amount]:checked').value === 'custom';
      custom.hidden = !isCustom;
      total.textContent = '$' + amount().toFixed(2);
    }
    f.addEventListener('change', update); f.addEventListener('input', update);
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var body = 'I would like to donate $' + amount().toFixed(2) + ' (' + f.frequency.value + ') to: ' + f.fund.value + '.';
      window.location.href = 'mailto:' + CONTACT + '?subject=' + encodeURIComponent('Donation') + '&body=' + encodeURIComponent(body);
    });
  });

  // ---- newsletter (placeholder: opens an email to the organization)
  document.querySelectorAll('form.newsletter-form').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      window.location.href = 'mailto:' + CONTACT + '?subject=' + encodeURIComponent('Newsletter signup') +
        '&body=' + encodeURIComponent('Please add me to the newsletter: ' + f.email.value);
    });
  });
})();
