(() => {
  const $ = id => document.getElementById(id);
  const STORAGE_KEY = 'selecrop.prototype.selection.v1';
  const statuses = {meets_all: 'Meets All Adopted Criteria', fails_one_or_more: 'Fails One or More Adopted Criteria', insufficient_data: 'Insufficient Data'};
  const realGIS = document.body?.dataset.gis === 'true';
  let mapRelease = null, cityState = 'unverified', locationEpoch = 0, locationController = null;
  let outline = null, barangays = null, layerInputs = new Map();
  let selected = null, profile = null, results = null, marker = null, map = null;
  let epoch = 0, controller = null, busy = false;
  let searchEpoch = 0, searchController = null, selectionIntent = 0;
  let layerDefinitions = [], layersLoaded = false, legendEnabled = true;
  const overlays = new Map();
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function message(text = '', error = false) {
    $('assessment-message').hidden = !text;
    $('assessment-message').textContent = text;
    $('assessment-message').classList.toggle('error', error);
  }
  function persist() {
    try {
      if (selected) sessionStorage.setItem(STORAGE_KEY, JSON.stringify({selected, scenario: $('scenario').value}));
      else sessionStorage.removeItem(STORAGE_KEY);
    } catch (_) { /* The workflow still works if browser storage is unavailable. */ }
  }
  function updateButtons() {
    $('load-profile').disabled = !selected || busy || (realGIS && cityState !== 'inside');
    $('clear-selection').disabled = !selected;
    $('load-results').disabled = !profile || busy;
    $('location-card-recommend').disabled = !selected || busy || (realGIS && cityState !== 'inside');
    $('location-card-recommend').setAttribute('aria-busy', String(busy));
    document.querySelector('[data-stage="profile"]').disabled = !profile;
    document.querySelector('[data-stage="results"]').disabled = !results;
  }
  function showStage(stage) {
    if ((stage === 'profile' && !profile) || (stage === 'results' && !results)) return;
    for (const name of ['location','profile','results']) $(name + '-stage').hidden = name !== stage;
    document.querySelectorAll('[data-stage]').forEach(button => {
      const active = button.dataset.stage === stage;
      button.classList.toggle('active', active);
      if (active) button.setAttribute('aria-current','step'); else button.removeAttribute('aria-current');
    });
    if (stage === 'location') map?.invalidateSize();
  }
  function invalidate() {
    epoch++;
    controller?.abort();
    controller = null;
    busy = false;
    profile = results = null;
    $('profile-content').replaceChildren();
    $('results-content').replaceChildren();
    message();
    updateButtons();
    showStage('location');
  }
  function selectPoint(latitude, longitude, place = {}) {
    if (!Number.isFinite(latitude) || !Number.isFinite(longitude) || Math.abs(latitude) > 90 || Math.abs(longitude) > 180) {
      message('Enter valid latitude (−90 to 90) and longitude (−180 to 180).', true); return;
    }
    invalidate();
    locationEpoch++; locationController?.abort();
    cityState = realGIS ? 'checking' : 'unverified';
    selectionIntent++;
    cancelSearch();
    selected = {latitude, longitude, name: String(place.name || 'Selected point'), postcode: place.postcode ? String(place.postcode) : null};
    $('latitude').value = latitude.toFixed(6);
    $('longitude').value = longitude.toFixed(6);
    $('selection-label').textContent = selected.name;
    $('selection-postcode').textContent = selected.postcode ? `ZIP / Postal code ${selected.postcode}` : 'Postal code unavailable';
    $('selection-hint').textContent = `${latitude.toFixed(5)}° latitude, ${longitude.toFixed(5)}° longitude`;
    if (map) {
      if (marker) marker.setLatLng([latitude, longitude]);
      else marker = L.marker([latitude, longitude], {pane:'markerPane'});
      if (!$('marker-visible') || $('marker-visible').checked) marker.addTo(map);
      marker.bindPopup(`${esc(selected.name)} · City membership unverified`);
    }
    $('location-card').hidden = false;
    setPanel(false);
    setPopover('selection-tools', false);
    persist(); updateButtons();
    contexts();
    if (realGIS) validateLocation();
  }
  async function validateLocation() {
    const token = ++locationEpoch;
    locationController?.abort(); locationController = new AbortController();
    cityState = 'checking'; updateButtons(); contexts();
    try {
      if (!mapRelease) { await loadLayers(); if (token !== locationEpoch) return; }
      if (!mapRelease) throw new Error('Environmental release unavailable. Reload after the collection is registered.');
      const response = await fetch('/api/location', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({latitude:selected.latitude, longitude:selected.longitude, release_id:mapRelease}), signal:locationController.signal});
      const data = await response.json();
      if (token !== locationEpoch) return;
      if (!response.ok) { cityState = data.error === 'outside_city' ? 'outside' : 'unavailable'; throw new Error(data.message); }
      cityState = 'inside'; selected.barangay = data.location.barangay;
      if (selected.name === 'Selected point') { selected.name = data.location.label; $('selection-label').textContent = selected.name; }
      message();
    } catch (error) {
      if (token !== locationEpoch || error.name === 'AbortError') return;
      if (cityState === 'checking') cityState = 'unavailable';
      message(error.message || 'Unable to verify city membership.', true);
    } finally { if (token === locationEpoch) { contexts(); updateButtons(); } }
  }
  function contexts() {
    if (!selected) return;
    const state = {inside:'Inside Mati City', outside:'Outside Mati City', checking:'Checking city membership', unavailable:'City check unavailable', unverified:'City membership unverified'}[cityState];
    document.querySelectorAll('.selected-context').forEach(node => node.textContent = selected.name + ' · ' + selected.latitude.toFixed(5) + '°, ' + selected.longitude.toFixed(5) + '° · ' + state);
    if ($('city-status')) $('city-status').textContent = state;
    marker?.bindPopup(esc(selected.name) + ' · ' + state);
  }
  function provenance(factor) {
    const period = factor.period ? factor.period.start_year + '–' + factor.period.end_year : '';
    const grid = factor.resolution ? JSON.stringify(factor.resolution) : '';
    return '<p><strong>' + esc(factor.label) + '</strong><br>' + esc(factor.source) + '<br>' + esc([period, factor.depth, grid, factor.crs].filter(Boolean).join(' · ')) + '<br>Version: <code class="checksum">' + esc(factor.version) + '</code><br>' + esc(factor.extraction_method || 'Simulated fixture; no raster extraction') + '</p>';
  }
  function renderProfile() {
    contexts();
    if ($('profile-kind')) $('profile-kind').textContent = profile.values_simulated ? 'Simulated values' : 'Real raster values';
    const missing = profile.factors.filter(factor => !factor.available).map(factor => factor.label);
    const warning = '<p class="profile-completeness">' + profile.factors.filter(f => f.available).length + '/7 factors available</p>' + (missing.length ? '<p class="message">Unavailable factors: ' + esc(missing.join(', ')) + '. All three crop outcomes will be Insufficient Data.</p>' : '');
    $('profile-content').innerHTML = warning + ['Climate','Terrain','Soil'].map(group => '<section class="factor-group"><h3>' + group + '</h3><div class="factor-grid">' + profile.factors.filter(factor => factor.group === group).map(factor => '<div><div class="factor-label">' + esc(factor.label) + '</div><div class="factor-value ' + (factor.available ? '' : 'factor-missing') + '">' + (factor.available ? esc(typeof factor.value === 'number' ? Number(factor.value.toFixed(4)) : factor.value) : 'Unavailable') + '<span class="factor-unit">' + esc(factor.available ? factor.unit : factor.missing_reason) + (factor.code !== null && factor.code !== undefined ? ' · Code ' + esc(factor.code) : '') + '</span></div></div>').join('') + '</div><details><summary>Source & version details</summary>' + profile.factors.filter(f => f.group === group).map(provenance).join('') + '</details></section>').join('');
  }
  function renderResults() {
    contexts();
    if (!results.results_simulated && realGIS) {
      const qualifier = 'Recommendations require a validated trained model. Draft crop criteria are being prepared as references for generating a training dataset.';
      const warning = document.querySelector('.results-warning');
      if (warning) warning.textContent = qualifier;
      $('results-content').innerHTML = '<div class="result-summary"><h3>' + (results.complete ? 'Trained model unavailable' : 'Insufficient Data for all three crops') + '</h3><p>' + esc(qualifier) + '</p><p>Your environmental profile is available. No crop recommendation or model prediction has been generated.</p></div><div class="crop-grid">' + results.crops.map(crop => '<article class="result-card"><h3>' + esc(crop.name) + '</h3><div class="scientific">' + esc(crop.scientific_name) + '</div><span class="status-badge ' + (results.complete ? 'pending' : 'insufficient_data') + '">' + (results.complete ? 'Trained model unavailable' : 'Insufficient Data') + '</span><p>' + esc(crop.explanation) + '</p></article>').join('') + '</div><details class="version-info"><summary>Data and model status</summary><p>Environmental release: ' + esc(results.versions.release) + '</p><p>Draft dataset-reference criteria: ' + esc(results.versions.criteria || 'In preparation') + '. Trained model: unavailable.</p></details>';
      return;
    }
    const recommended = results.crops.filter(crop => results.recommended_crop_ids.includes(crop.id));
    const summary = !results.complete ? 'Insufficient Data for all three crops' : recommended.length ? 'Demonstration matches: ' + recommended.map(c => c.name).join(' and ') : 'No crops meet all fictional fixture checks';
    const qualifier = 'Prototype — crop results are simulated. Environmental values are also simulated. These fixtures are not training data or model predictions.';
    const warning = document.querySelector('.results-warning');
    if (warning) warning.textContent = qualifier;
    $('results-content').innerHTML = '<div class="result-summary"><h3>' + esc(summary) + '</h3><p>' + esc(qualifier) + '</p></div><div class="crop-grid">' + results.crops.map(crop => '<article class="result-card"><h3>' + esc(crop.name) + '</h3><div class="scientific">' + esc(crop.scientific_name) + '</div><span class="status-badge ' + esc(crop.criteria_status || 'pending') + '">' + esc(statuses[crop.criteria_status] || 'Criteria configuration pending') + '</span><p>' + esc(crop.explanation) + '</p><details><summary>View Factor Details</summary>' + crop.comparisons.map(c => '<div class="factor-details"><strong>' + esc(c.label) + '</strong><span>Value: ' + (c.value === null ? 'Unavailable' : esc(c.value) + ' ' + esc(c.unit)) + '</span><span>' + esc(c.requirement) + '</span><span class="comparison-state">' + ({match:'✓ Match', fail:'× Fail', unavailable:'— Unavailable', configuration_pending:'Pending rule'}[c.state] || 'Pending rule') + '</span><span>Source: ' + esc(c.source) + '</span>' + (c.citation ? '<span>Citation: ' + esc(c.citation) + '</span>' : '') + '</div>').join('') + '</details></article>').join('') + '</div><details class="version-info"><summary>Assessment versions & limitations</summary><p>Release: ' + esc(results.versions.release) + ' · Criteria: ' + esc(results.versions.criteria || 'Not supplied') + ' · Models: unavailable.</p><p>' + esc(qualifier) + ' Selected-point screening cannot guarantee survival, yield, or profitability.</p></details>';
  }
  async function load(kind) {
    if (!selected || busy || (realGIS && cityState !== 'inside') || (kind === 'assess' && !profile)) return;
    const requestEpoch = epoch;
    controller = new AbortController();
    busy = true; updateButtons();
    message(kind === 'environment' ? 'Loading environmental profile…' : 'Checking crop recommendation availability…');
    const payload = {latitude:selected.latitude, longitude:selected.longitude, scenario: $('scenario').value};
    if (realGIS) { payload.provider = $('assessment-provider').value; payload.release_id = mapRelease; }
    if (profile) { payload.release_id = profile.versions.release; payload.criteria_version = profile.versions.criteria; }
    try {
      const response = await fetch(`/api/${kind}`, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload),signal:controller.signal});
      const data = await response.json();
      if (requestEpoch !== epoch) return;
      if (!response.ok) throw new Error(data.message || 'The service is unavailable. Please retry.');
      if (kind === 'environment') { profile = data; renderProfile(); showStage('profile'); }
      else { results = data; renderResults(); showStage('results'); }
      message();
      return true;
    } catch (error) {
      if (error.name !== 'AbortError' && requestEpoch === epoch) message(error.message || 'Unable to reach the assessment service. Please retry.', true);
    } finally {
      if (requestEpoch === epoch) { busy = false; controller = null; updateButtons(); }
    }
  }
  async function recommendFromCard() {
    if (!selected || busy || (realGIS && cityState !== 'inside')) return;
    const intent = epoch;
    setPanel(true, true);
    if (results) { showStage('results'); return; }
    if (!profile && !await load('environment')) return;
    if (intent !== epoch || !profile) return;
    await load('assess');
  }
  function setPanel(open, focus = false) {
    $('data-panel').hidden = !open;
    document.querySelector('.map-workspace').classList.toggle('panel-open', open);
    $('location-card-open').setAttribute('aria-expanded', String(open));
    $('location-card-recommend').setAttribute('aria-expanded', String(open));
    if (open) { setPopover('layers-panel', false); setPopover('selection-tools', false); }
    if (focus) (open ? $('data-panel-close') : $('location-card-open')).focus();
  }
  function setPopover(id, open) {
    $(id).hidden = !open;
    $(id === 'layers-panel' ? 'layers-toggle' : 'selection-tools-toggle').setAttribute('aria-expanded', String(open));
  }
  function cancelSearch() {
    searchEpoch++;
    searchController?.abort();
    searchController = null;
    $('search-submit').disabled = false;
    $('search-results').hidden = true;
  }
  async function searchPlaces(event) {
    event.preventDefault();
    const query = $('place-query').value.trim();
    if (query.length < 2 || query.length > 120) return;
    cancelSearch();
    const token = searchEpoch;
    searchController = new AbortController();
    $('search-results').hidden = false;
    $('search-results-list').replaceChildren();
    $('search-message').textContent = 'Searching places in Mati City…';
    $('search-submit').disabled = true;
    try {
      const response = await fetch(`/api/places?q=${encodeURIComponent(query)}`, {signal:searchController.signal});
      const data = await response.json();
      if (token !== searchEpoch) return;
      if (!response.ok) throw new Error(data.message || 'Place search is unavailable.');
      $('search-message').textContent = data.places.length ? 'Choose a place to explore its point.' : 'No Mati City places found. Try another name or select a point on the map.';
      data.places.forEach(place => {
        const button = document.createElement('button');
        button.type = 'button'; button.className = 'search-result';
        button.innerHTML = `<svg class="icon" aria-hidden="true"><use href="/static/icons.svg#pin"></use></svg><span><strong>${esc(place.name)}</strong><small>${esc(place.address)}${place.postcode ? ` · ${esc(place.postcode)}` : ''}</small></span>`;
        button.addEventListener('click', () => {
          selectPoint(place.latitude, place.longitude, place);
          map?.setView([place.latitude, place.longitude], 15);
          $('location-card-open').focus();
        });
        $('search-results-list').appendChild(button);
      });
    } catch (error) {
      if (error.name !== 'AbortError' && token === searchEpoch) $('search-message').textContent = error.message || 'Place search is unavailable. Select a point on the map.';
    } finally {
      if (token === searchEpoch) { $('search-submit').disabled = false; searchController = null; }
    }
  }
  function showLegends() {
    $('map-legend').replaceChildren();
    for (const layer of layerDefinitions.filter(layer => overlays.has(layer.key))) {
      const section = document.createElement('section');
      section.innerHTML = '<strong>' + esc(layer.label) + '</strong><small>' + esc(layer.unit || '') + (layer.period ? ' · ' + layer.period.start_year + '–' + layer.period.end_year : '') + '</small>';
      for (const item of layer.legend) {
        const row = document.createElement('span'), swatch = document.createElement('i');
        swatch.style.backgroundColor = item.color;
        row.appendChild(swatch); row.appendChild(document.createTextNode(item.label)); section.appendChild(row);
      }
      const source = document.createElement('small');
      source.textContent = [layer.source, layer.resolution ? JSON.stringify(layer.resolution) : '', layer.resampling, 'Display ranges, not crop criteria'].filter(Boolean).join(' · ');
      section.appendChild(source); $('map-legend').appendChild(section);
    }
    $('map-legend').hidden = !legendEnabled || !overlays.size;
    $('legend-toggle').setAttribute('aria-pressed', String(legendEnabled));
    $('legend-toggle').setAttribute('aria-expanded', String(!$('map-legend').hidden));
    $('legend-toggle').title = legendEnabled ? 'Hide legend' : 'Show legend';
  }
  function toggleLayer(layer, input) {
    if (!map || !layer.available) return;
    for (const [key, overlay] of overlays) { map.removeLayer(overlay); overlays.delete(key); if (layerInputs.get(key) !== input) layerInputs.get(key).checked = false; }
    if (input.checked) {
      const opacity = Number($('layer-opacity')?.value || .65);
      const overlay = layer.image_url ? L.imageOverlay(layer.image_url, layer.bounds, {opacity, pane:'environmental'}) : L.tileLayer(layer.tile_url, {opacity, attribution:esc(layer.attribution), maxZoom:19});
      overlays.set(layer.key, overlay);
      const fail = () => {
        if (overlays.get(layer.key) !== overlay) return;
        input.checked = false; map.removeLayer(overlay); overlays.delete(layer.key); showLegends();
        $('layers-message').textContent = layer.label + ' could not load. Your selection and assessment are unchanged.';
      };
      overlay.on(layer.image_url ? 'error' : 'tileerror', fail); overlay.addTo(map);
    }
    showLegends();
  }
  let layerPromise = null;
  async function layerJSON(url) {
    const requestController = new AbortController();
    const timeout = setTimeout(() => requestController.abort(), 15000);
    try {
      const response = await fetch(url, {signal:requestController.signal});
      const data = await response.json();
      if (!response.ok) throw new Error(data.message || 'Unable to load environmental layers.');
      return data;
    } catch (error) {
      if (error.name === 'AbortError') throw new Error('Environmental layer request timed out. Please retry.');
      throw error;
    } finally { clearTimeout(timeout); }
  }
  function loadLayers() {
    if (layersLoaded) return Promise.resolve();
    if (layerPromise) return layerPromise;
    $('layers-list').replaceChildren();
    const loading = document.createElement('p'); loading.className = 'muted';
    loading.textContent = 'Loading layer availability…'; $('layers-list').appendChild(loading);
    $('layers-list').setAttribute('aria-busy', 'true');
    $('layers-message').textContent = 'Loading registered environmental collection.';
    layerPromise = (async () => {
      try {
        const data = await layerJSON('/api/layers' + (mapRelease ? '?release_id=' + encodeURIComponent(mapRelease) : ''));
        if (mapRelease && data.release_id !== mapRelease) throw new Error('Environmental release mismatch. Reload the page.');
        if (!Array.isArray(data.layers)) throw new Error('Invalid environmental layer response. Please retry.');
        mapRelease = data.release_id;
        layerDefinitions = data.layers;
        $('layers-list').replaceChildren();
        layerInputs.clear();
        if (!layerDefinitions.length) {
          const empty = document.createElement('p'); empty.className = 'muted';
          empty.textContent = 'No registered environmental layers are available.';
          $('layers-list').appendChild(empty);
        }
        layerDefinitions.forEach(layer => {
          const label = document.createElement('label'); label.className = 'layer-row';
          label.innerHTML = '<span>' + esc(layer.label) + '<small>' + (layer.available ? esc(layer.unit || '') : 'Dataset not available') + '</small></span>';
          const input = document.createElement('input'); input.type = 'checkbox';
          input.setAttribute('aria-label', 'Show ' + layer.label); input.disabled = !layer.available || !map;
          layerInputs.set(layer.key, input);
          input.addEventListener('change', () => toggleLayer(layer, input));
          label.appendChild(input); $('layers-list').appendChild(label);
        });
        if (realGIS && map && mapRelease) {
          const boundary = await layerJSON('/api/boundary?release_id=' + encodeURIComponent(mapRelease));
          if (boundary.release_id !== mapRelease) throw new Error('Boundary release mismatch.');
          if (outline) map.removeLayer(outline); if (barangays) map.removeLayer(barangays);
          barangays = L.geoJSON(boundary.barangays, {pane:'outlines', interactive:false, style:{color:'#365c46', weight:.8, fill:false, opacity:.45}});
          outline = L.geoJSON(boundary.city_boundary, {pane:'outlines', interactive:false, style:{color:'#153d29', weight:2.5, fill:false}});
          if ($('boundary-visible').checked) { barangays.addTo(map); outline.addTo(map); }
          if (!selected) map.fitBounds(outline.getBounds(), {padding:[36,36]});
          const initial = layerDefinitions.find(layer => layer.available);
          if (initial) { const input = layerInputs.get(initial.key); input.checked = true; toggleLayer(initial, input); }
        }
        layersLoaded = true;
        $('layers-message').textContent = data.note || (layerDefinitions.some(layer => layer.available) ? 'One factor overlay at a time. Missing areas remain unavailable.' : 'All overlays are unavailable. No environmental coverage is simulated.');
      } catch (error) {
        $('layers-list').replaceChildren();
        const unavailable = document.createElement('p'); unavailable.className = 'muted';
        unavailable.textContent = 'Environmental layers unavailable.';
        const retry = document.createElement('button'); retry.type = 'button'; retry.className = 'btn btn-outline';
        retry.textContent = 'Retry'; retry.addEventListener('click', loadLayers);
        $('layers-list').appendChild(unavailable); $('layers-list').appendChild(retry);
        $('layers-message').textContent = error.message || 'Layer service unavailable. Please retry.';
        if (realGIS) message(error.message || 'Environmental collection unavailable.', true);
      } finally { $('layers-list').setAttribute('aria-busy', 'false'); layerPromise = null; }
    })();
    return layerPromise;
  }
  function locateUser() {
    if (!navigator.geolocation) { message('Location access is unavailable in this browser. Enter coordinates instead.', true); return; }
    const intent = selectionIntent;
    $('my-location').disabled = true;
    message('Waiting for location permission…');
    navigator.geolocation.getCurrentPosition(position => {
      $('my-location').disabled = false;
      if (intent !== selectionIntent) return;
      selectPoint(position.coords.latitude, position.coords.longitude, {name:'My Location'});
      map?.setView([position.coords.latitude, position.coords.longitude],15);
      if (!realGIS) message('Your point is selected. City membership is unverified in legacy prototype mode.');
    }, error => {
      $('my-location').disabled = false;
      if (intent !== selectionIntent) return;
      message(error.code === 1 ? 'Location permission was denied. Select a point or enter coordinates instead.' : 'Unable to determine your location. Select a point or enter coordinates instead.', true);
    }, {enableHighAccuracy:false,timeout:10000,maximumAge:60000});
  }
  if (typeof L !== 'undefined') {
    map = L.map('map').setView([6.955,126.216],11);
    const zoomControls = map.zoomControl?.getContainer();
    if (zoomControls) $('map-zoom-controls').appendChild(zoomControls);
    if (realGIS) { map.createPane('environmental').style.zIndex = 300; map.createPane('outlines').style.zIndex = 450; map.getPane('outlines').style.pointerEvents = 'none'; map.getPane('environmental').style.pointerEvents = 'none'; }
    $('map').querySelector('.map-loading')?.remove();
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom:19, attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(map).on('tileerror', () => message('Some map tiles could not load. Your selection remains available; you can enter coordinates.'));
    map.on('click', event => selectPoint(event.latlng.lat,event.latlng.lng));
  } else $('map').innerHTML = '<p class="map-loading">Map library unavailable. Enter coordinates to continue.</p>';
  $('coordinate-form').addEventListener('submit', event => { event.preventDefault(); selectPoint(Number($('latitude').value),Number($('longitude').value)); if (map && selected) map.panTo([selected.latitude,selected.longitude]); });
  $('scenario').addEventListener('change', () => { invalidate(); persist(); });
  $('clear-selection').addEventListener('click', () => {
    selectionIntent++; locationEpoch++; locationController?.abort(); cityState = 'unverified'; cancelSearch();
    selected = null; invalidate(); persist();
    if (marker) { map.removeLayer(marker); marker = null; }
    $('coordinate-form').reset();
    $('selection-label').textContent = 'Choose a location';
    $('selection-hint').textContent = 'Click the map or enter coordinates below.';
    $('location-card').hidden = true;
    setPanel(false);
    $('place-query').focus();
    updateButtons();
  });
  $('load-profile').addEventListener('click', () => load('environment'));
  $('load-results').addEventListener('click', () => load('assess'));
  $('location-card-recommend').addEventListener('click', recommendFromCard);
  $('legend-toggle').addEventListener('click', () => { legendEnabled = !legendEnabled; showLegends(); });
  $('location-card-open').addEventListener('click', () => { if (!selected) return; setPanel(true, true); if (profile) showStage('profile'); else return load('environment'); });
  $('data-panel-close').addEventListener('click', () => setPanel(false, true));
  $('place-search-form').addEventListener('submit', searchPlaces);
  $('place-query').addEventListener('input', cancelSearch);
  $('my-location').addEventListener('click', locateUser);
  $('layers-toggle').addEventListener('click', () => { const open = $('layers-panel').hidden; setPopover('selection-tools',false); setPopover('layers-panel',open); if (open) return loadLayers().then(() => { if (realGIS && selected && cityState === 'unavailable') return validateLocation(); }); });
  $('layers-close').addEventListener('click', () => { setPopover('layers-panel',false); $('layers-toggle').focus(); });
  $('selection-tools-toggle').addEventListener('click', () => { setPopover('layers-panel',false); setPopover('selection-tools',$('selection-tools').hidden); });
  $('tools-close').addEventListener('click', () => { setPopover('selection-tools',false); $('selection-tools-toggle').focus(); });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    if (!$('layers-panel').hidden) { setPopover('layers-panel',false); $('layers-toggle').focus(); }
    else if (!$('selection-tools').hidden) { setPopover('selection-tools',false); $('selection-tools-toggle').focus(); }
    else if (!$('search-results').hidden) { cancelSearch(); $('place-query').focus(); }
    else if (!$('data-panel').hidden) setPanel(false,true);
  });
  window.addEventListener('selecrop:layout', () => map?.invalidateSize());
  document.querySelector('.sidebar').addEventListener('transitionend', () => map?.invalidateSize());
  document.querySelectorAll('[data-stage]').forEach(button => button.addEventListener('click', () => showStage(button.dataset.stage)));
  document.querySelectorAll('[data-go]').forEach(button => button.addEventListener('click', () => showStage(button.dataset.go)));
  try {
    const saved = JSON.parse(sessionStorage.getItem(STORAGE_KEY) || 'null');
    if (saved?.selected) {
      if ([...$('scenario').options].some(option => option.value === saved.scenario)) $('scenario').value = saved.scenario;
      selectPoint(saved.selected.latitude,saved.selected.longitude,saved.selected);
      if (map && selected) map.panTo([selected.latitude,selected.longitude]);
    }
  } catch (_) { /* Ignore unavailable or corrupted local state. */ }
  function providerChanged() {
    invalidate(); persist();
    const mock = $('assessment-provider').value === 'mock';
    $('mock-tools').hidden = !mock;
    $('provider-note').textContent = mock ? 'Mock fixtures: both values and crop results are simulated. Map overlays remain real.' : 'Real raster values. Recommendations require a trained model. Draft criteria are dataset references only.';
    $('map-mode-note').textContent = mock ? 'Real map overlays · Profile and crop fixtures simulated' : 'Real environmental overlays · Trained model pending';
  }
  $('assessment-provider')?.addEventListener('change', providerChanged);
  $('layer-opacity')?.addEventListener('input', () => {
    const opacity = Number($('layer-opacity').value);
    $('opacity-value').textContent = Math.round(opacity * 100) + '%';
    for (const overlay of overlays.values()) overlay.setOpacity(opacity);
  });
  $('boundary-visible')?.addEventListener('change', () => {
    if (!map) return;
    for (const layer of [outline, barangays]) if (layer) { if ($('boundary-visible').checked) layer.addTo(map); else map.removeLayer(layer); }
  });
  $('marker-visible')?.addEventListener('change', () => {
    if (!map || !marker) return;
    if ($('marker-visible').checked) marker.addTo(map); else map.removeLayer(marker);
  });
  if (realGIS) loadLayers();
  updateButtons();
})();
