// A selection resolves through the published V1 inventory, never a guessed filename.
// The map renderer remains independent: a missing index must not hide the map.
let index;
const directory = '<a class="source-link" href="data.html#archive-directory">Browse the Harvard ZIP directory ↗</a>';
const fileBase = 'https://dataverse.harvard.edu/file.xhtml?fileId=';
const basename = path => path.split('/').pop();
const placeName = g => g === 'NATIONAL' ? 'National composite' : atlas.geographies[g];

export async function load() {
  try {
    const response = await fetch('assets/data/archive-index.json');
    if (!response.ok) return;
    const data = await response.json();
    if (data.version !== 1) return;
    for (const [id, file] of Object.entries(data.archives)) {
      if (!/^\d+$/.test(id) || file.url !== fileBase + id) return;
    }
    index = data;
  } catch {
    // Offline or interrupted fetch: retain the static directory and the dataset links.
  }
}

function archive(id, g, edition) {
  const file = index?.archives[id];
  if (!file || file.geography !== g || file.edition !== edition) return null;
  return file;
}

function chip(file, context, label = 'Get ' + file.edition + ' ZIP') {
  const size = readableBytes(file.bytes);
  const part = file.part ? `Part ${file.part} · ` : '';
  const name = `${label} · ${part}${size} · ${context} · Harvard file page`;
  return `<a class="zip-link" href="${file.url}" aria-label="${escape(name)}"
      title="${escape(file.filename)} · ${num(file.bytes)} bytes · Harvard Dataverse">
    <span>${escape(label)} <span aria-hidden="true">↗</span></span>
    <span class="zip-size">${part}${size}</span></a>`;
}

function details(files) {
  return `<details class="zip-details"><summary>ZIP details</summary>
    ${files.map(file=>`<div><code>${escape(file.filename)}</code> · ${num(file.bytes)} bytes</div>`).join('')}
    </details>`;
}

const help = '<button class="zip-help" type="button" aria-haspopup="dialog" aria-controls="zip-instructions">Harvard &amp; Globus help</button>';

export function controls(g, v, mode = 'map') {
  const place = index?.places[g];
  const raster = place?.rasters?.[v];
  const tif = archive(raster?.id, g, 'GeoTIFF');
  const nc = archive(place?.netcdf?.id, g, 'NetCDF');
  if (!tif || !nc) return directory;
  const label = `${placeName(g)} · ${v}`;
  const view = mode === 'dictionary'
    ? `<a class="zip-view" href="explore.html?g=${g}&amp;v=${v}&amp;c=${atlas.variables[v].area?'local':'fixed'}" aria-label="View map: ${escape(label)}">View map ↗</a>`
    : '';
  const subtitle = mode === 'example' ? '' : `<div class="zip-meta">
    <span>Raster: <code>${escape(basename(raster.member))}</code></span>
    <span>NetCDF: all 31 variables</span>
  </div>`;
  return `<div class="zip-options zip-${mode}" role="group" aria-label="Published data for ${escape(label)}"
      data-geography="${g}" data-variable="${v}">
    <div class="zip-heading"><strong><span class="zip-prefix">${mode==='map'?'Map data':'Data'} · </span>${escape(label)}</strong>${help}</div>
    <div class="zip-actions">${view}${chip(tif,label)}${chip(nc,label)}</div>
    ${subtitle}${details([tif,nc])}
  </div>`;
}

// Catalog members are components, not downloads. The same five block files are
// deliberately present in *both* editions; the national composite has none.
export function product(p) {
  const g = p.geography;
  const place = index?.places[g];
  if (!place) return directory;
  const files = [];
  if (p.format !== 'netcdf') {
    const id = p.format === 'geotiff' ? place.rasters[p.variables[0]].id : place.blockArchives.GeoTIFF;
    files.push(archive(id, g, 'GeoTIFF'));
  }
  if (p.format !== 'geotiff') files.push(archive(place.netcdf.id, g, 'NetCDF'));
  if (files.some(file=>!file)) return directory;
  return `<div class="zip-options zip-catalog">
    <div class="zip-heading"><strong>${p.format==='shapefile'?'Blocks in either ZIP':'Containing archive'}</strong>${help}</div>
    <div class="zip-actions">${files.map(f=>chip(f,placeName(g)+' · '+p.name)).join('')}</div>
    ${details(files)}
  </div>`;
}

// Carry map state through the existing navigation, without local or session storage.
// In Compare, the shared navigation follows A; each panel has its own Explorer link.
export function navigation(g, v, c, d) {
  const params = new URLSearchParams({g});
  if (v) {
    params.set('v', v);
    params.set('c', c === 'shared' || c === 'local' ? c : atlas.variables[v].area ? 'local' : 'fixed');
    if (d) params.set('d', d);
  }
  for (const path of ['explore.html', 'data.html', 'methods.html']) {
    const link = document.querySelector(`.site-nav a[href^="${path}"]`);
    if (link && !link.hasAttribute('aria-current')) link.href = path + '?' + params;
  }
}

export function geographyOptionsForDownloads(g) {
  return geographyOptions(g).replace('United States &amp; Puerto Rico', 'National composite · US &amp; Puerto Rico');
}

export function reconstruction(g) {
  const place = index?.places[g];
  if (!place) return directory;
  if (g === 'NATIONAL') return '<p>The national composite has no geometry ZIP or block Shapefile. Choose a state, DC or Puerto Rico to get the matching inputs.</p>';
  const grid = archive(place.geometry, g, 'Geometry');
  const tif = archive(place.blockArchives.GeoTIFF, g, 'GeoTIFF');
  const nc = archive(place.netcdf.id, g, 'NetCDF');
  if (!grid || !tif || !nc) return directory;
  const label = placeName(g);
  return `<div class="zip-options zip-inputs" data-geography="${g}">
    <div class="zip-heading"><strong>Reference Grid Geometry · ${escape(label)}</strong>${help}</div>
    <div class="zip-actions">${chip(grid,label,'Get geometry ZIP')}</div>
    <p>Pair this grid with the <strong>Shapefile/</strong> folder in either scientific ZIP for ${escape(label)}. Keep all five block files together.</p>
    <div class="zip-actions">${chip(tif,label)}${chip(nc,label)}</div>
    ${details([grid,tif,nc])}
  </div>`;
}

// One keyboard-operable explanation for all links on a page, including re-rendered panels.
export function installHelp() {
  const dialog = document.createElement('dialog');
  dialog.id = 'zip-instructions';
  dialog.setAttribute('aria-labelledby','zip-title');
  dialog.innerHTML = `<h2 id="zip-title">Getting a ZIP from Harvard</h2>
    <p>Each ZIP link opens its Harvard Dataverse file page. Select <strong>Access File</strong> and follow the prompts to transfer the archive with Globus. You’ll need a Globus account and a writable destination.</p>
    <p>Sizes are for whole archives. To use an individual raster or Shapefile, extract it after the transfer.</p>
    <form method="dialog"><a href="${pageName==='access'?'':'data.html'}#globus-download">Step-by-step instructions ↗</a><button autofocus>Close</button></form>`;
  document.body.append(dialog);
  document.addEventListener('click', event=>{
    const button = event.target.closest('.zip-help');
    if (button) {
      const panel = button.closest('.zip-options');
      const {geography:g,variable:v} = panel.dataset;
      const page = pageName==='access' ? '' : 'data.html?' + new URLSearchParams({g,v});
      dialog.querySelector('a').href = page + '#globus-download';
      dialog.showModal();
    }
    if (event.target.closest('#zip-instructions a')) dialog.close();
  });
}
