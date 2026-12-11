// Project-scoped Cloudflare Web Analytics; this site tag is public.
(() => {
  'use strict';
  const host = 'kyttmacmanus.github.io';
  const prefix = '/usgrids-2020-atlas/';
  const pages = ['index.html','explore.html','compare.html','data.html','methods.html','documentation.html','feedback.html','review.html'];
  const relative = location.pathname.startsWith(prefix) ? location.pathname.slice(prefix.length) : null;
  if (location.protocol !== 'https:' || location.hostname !== host || relative === null) return;
  if (!pages.includes(relative || 'index.html')) return;
  if (navigator.webdriver || navigator.doNotTrack === '1' || window.doNotTrack === '1' || navigator.globalPrivacyControl === true || new URLSearchParams(location.search).get('analytics') === 'off') return;
  if (document.getElementById('usgrids-cloudflare-beacon')) return;
  const beacon = document.createElement('script');
  beacon.id = 'usgrids-cloudflare-beacon';
  beacon.type = 'module';
  beacon.src = 'https://static.cloudflareinsights.com/beacon.min.js';
  beacon.referrerPolicy = 'origin';
  beacon.setAttribute('data-cf-beacon', JSON.stringify({token:'007b6c670f084ff98899a883aaeab84b',spa:false}));
  document.head.append(beacon);
})();
