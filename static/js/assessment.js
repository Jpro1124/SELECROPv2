(() => {
  const $ = id => document.getElementById(id);
  const STORAGE_KEY = 'selecrop.prototype.selection.v1';
  const statuses = {meets_all: 'Meets All Adopted Criteria', fails_one_or_more: 'Fails One or More Adopted Criteria', insufficient_data: 'Insufficient Data'};
  const realGIS = document.body?.dataset.gis === 'true';
  const prototypeDemo = document.body?.dataset.mode === 'prototype';
  const recommendationsPending = 'Land conditions are available. Crop recommendations aren’t ready yet.';
  const missingReasons = {source_nodata:'No data in this map cell.', unmapped_category:'The soil category could not be identified.',
    outside_raster_coverage:'The dataset does not cover this point.', asset_unavailable:'The dataset is currently unavailable.'};
  let mapRelease = null, cityState = 'unverified', locationEpoch = 0, locationController = null;
  let outline = null, barangays = null, layerInputs = new Map();
  let selected = null, profile = null, results = null, marker = null, map = null;
  let epoch = 0, controller = null, busy = false, activeModal = null;
  let searchEpoch = 0, searchController = null, selectionIntent = 0;
  let layerDefinitions = [], layersLoaded = false, legendEnabled = false;
  let filterEpoch = 0, filterController = null, filterBusy = false, filterOverlay = null, filterResult = null, filterAnnouncement = null;
  const filterInputs = new Map();
  const overlays = new Map();
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function comparisonReady(data) {
    if (!data) return false;
    if (data.results_simulated) return prototypeDemo || $('assessment-provider').value === 'mock';
    if ($('assessment-provider').value !== 'draft' || data.recommendation?.available !== true) return false;
    return data.provisional ? data.recommendation.status === 'provisional' : data.recommendation.status === 'validated';
  }
  function fitMati() {
    if (outline && map) map.fitBounds(outline.getBounds(), {paddingTopLeft:[20, 135], paddingBottomRight:[20, 85], animate:false});
  }
  function message(text = '', error = false) {
    for (const id of ['assessment-message', 'profile-message', 'recommendations-message']) {
      $(id).hidden = !text;
      $(id).textContent = text;
      $(id).classList.toggle('error', error);
    }
  }
  function persist() {
    try {
      if (selected) sessionStorage.setItem(STORAGE_KEY, JSON.stringify({selected, scenario: $('scenario').value}));
      else sessionStorage.removeItem(STORAGE_KEY);
    } catch (_) { /* The workflow still works if browser storage is unavailable. */ }
  }
  function updateButtons() {
    document.querySelector('.map-workspace').classList.toggle('has-selection', Boolean(selected));
    const canView = Boolean(selected) && (!realGIS || cityState === 'inside');
    $('location-card-open').hidden = cityState === 'outside';
    $('location-card-open').disabled = !canView || busy;
    $('back-to-mati').hidden = cityState !== 'outside';
    $('back-to-mati').disabled = !outline;
    $('load-profile').disabled = !canView || busy;
    $('clear-selection').disabled = !selected;
    $('load-results').hidden = !comparisonReady(profile);
    $('load-results').disabled = !comparisonReady(profile) || busy;
    $('load-results').textContent = profile?.results_simulated ? 'Compare demo crops'
      : profile?.provisional ? 'Compare Provisional Crops' : 'Recommend Crops';
    $('load-profile').hidden = Boolean(profile) || busy || activeModal !== 'profile';
    $('recommendations-retry').hidden = Boolean(results);
    $('recommendations-retry').disabled = !selected || busy || (realGIS && cityState !== 'inside');
    $('view-profile').disabled = busy;
  }
  function invalidate() {
    epoch++;
    controller?.abort();
    controller = null;
    busy = false;
    profile = results = null;
    $('provider-note').hidden = true;
    $('profile-content').replaceChildren();
    $('results-content').replaceChildren();
    message();
    updateButtons();
    closeModal(false);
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
    const fromGPS = place.source === 'geolocation';
    selected = {latitude, longitude, name: String(place.name || 'Selected point'), postcode: place.postcode ? String(place.postcode) : null,
      source: fromGPS ? 'geolocation' : 'selection', accuracy: fromGPS && Number.isFinite(place.accuracy) && place.accuracy >= 0 ? place.accuracy : null};
    $('location-details').open = false;
    $('selection-postcode').hidden = !selected.postcode;
    $('selection-postcode').textContent = selected.postcode ? `ZIP / Postal code ${selected.postcode}` : '';
    $('selection-hint').textContent = `${latitude.toFixed(5)}°, ${longitude.toFixed(5)}°`;
    $('selection-hint').setAttribute('aria-label', `Latitude ${latitude.toFixed(5)} degrees, longitude ${longitude.toFixed(5)} degrees`);
    $('selection-accuracy').hidden = selected.accuracy === null;
    $('selection-accuracy').textContent = selected.accuracy === null ? '' : `GPS accuracy: ±${Math.round(selected.accuracy)} m`;
    if (map) {
      if (marker) marker.setLatLng([latitude, longitude]);
      else marker = L.marker([latitude, longitude], {pane:'markerPane'});
      if (!$('marker-visible') || $('marker-visible').checked) marker.addTo(map);
      marker.bindPopup(`${esc(selected.name)} · City membership unverified`);
    }
    $('location-card').hidden = false;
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
      if (selected.source === 'geolocation' || selected.name === 'Selected point') selected.name = data.location.label || 'Mati City';
      persist();
      message();
    } catch (error) {
      if (token !== locationEpoch || error.name === 'AbortError') return;
      if (cityState === 'checking') cityState = 'unavailable';
      if (cityState === 'outside') message();
      else message(error.message || 'Unable to verify city membership.', true);
    } finally {
      if (token === locationEpoch) {
        const moveFocus = ($('location-card') === document.activeElement || $('location-card-open') === document.activeElement) && cityState === 'outside';
        contexts(); updateButtons();
        if (moveFocus) $('back-to-mati').focus();
      }
    }
  }
  function contexts() {
    if (!selected) return;
    const state = {inside:'Inside Mati City', outside:'Outside Mati City', checking:'Checking city membership', unavailable:'City check unavailable', unverified:'City membership unverified'}[cityState];
    const name = cityState === 'inside' ? selected.barangay || selected.name : selected.name;
    $('selection-label').textContent = cityState === 'outside' ? 'Choose a point inside Mati City' : name;
    $('selection-coverage').textContent = state;
    $('selection-coverage').classList.toggle('is-inside', cityState === 'inside');
    $('selection-coverage').classList.toggle('is-outside', cityState === 'outside');
    $('selection-place').hidden = name === selected.name;
    $('selection-place').textContent = name === selected.name ? '' : selected.name;
    document.querySelectorAll('.selected-context').forEach(node => node.textContent = name + ' · ' + state);
    marker?.bindPopup(esc(name) + ' · ' + state);
  }
  function displayValue(factor) {
    if (typeof factor.value !== 'number') return String(factor.value ?? 'Unavailable');
    const digits = {rainfall:0, temperature:1, elevation:0, slope:1, ph:2}[factor.key] ?? 2;
    const value = factor.value.toLocaleString('en-PH', {minimumFractionDigits:digits === 1 ? 1 : 0, maximumFractionDigits:digits});
    const unit = {'degrees Celsius':'°C', 'metres above sea level':'m above sea level', percent:'%'}[factor.unit] || factor.unit;
    return unit ? `${value} ${unit}` : value;
  }
  function provenance(factor) {
    const period = factor.period ? factor.period.start_year + '–' + factor.period.end_year : '';
    const grid = formatResolution(factor.resolution);
    return '<dl class="factor-source"><dt>' + esc(factor.label) + '</dt><dd>' + esc(factor.source || 'Source unavailable') + '</dd>' +
      (period ? '<dd>Data period: ' + esc(period) + '</dd>' : '') +
      (grid ? '<dd>Resolution: ' + esc(grid) + '</dd>' : '') +
      (factor.depth ? '<dd>Soil depth: ' + esc(factor.depth) + '</dd>' : '') + '</dl>';
  }
  function formatResolution(resolution) {
    const {x, y, unit, units} = resolution || {};
    if (!Number.isFinite(x) || !Number.isFinite(y)) return '';
    const label = unit || units;
    const suffix = {degrees:'°', metres:' m', meters:' m'}[label] || (label ? ' ' + label : '');
    return `${x}${suffix} × ${y}${suffix}`;
  }
  async function copyCoordinates(text) {
    if (navigator.clipboard?.writeText) {
      try { await navigator.clipboard.writeText(text); return true; }
      catch (_) { /* Try the browser's local selection-copy fallback. */ }
    }
    const previousFocus = document.activeElement;
    const field = document.createElement('textarea');
    field.value = text;
    field.setAttribute('readonly', '');
    field.className = 'coordinate-copy-fallback';
    document.body.appendChild(field);
    try {
      field.focus({preventScroll:true}); field.select();
      return document.execCommand?.('copy') === true;
    } catch (_) { return false; }
    finally { field.remove(); previousFocus?.focus({preventScroll:true}); }
  }
  function coordinatePopup(event) {
    const latitude = event.latlng?.lat;
    let longitude = event.latlng?.lng;
    if (!Number.isFinite(latitude) || !Number.isFinite(longitude) || Math.abs(latitude) > 90) return;
    if (longitude < -180 || longitude > 180) longitude = ((longitude + 180) % 360 + 360) % 360 - 180;
    const lat = latitude.toFixed(6), lng = longitude.toFixed(6);
    const text = `${lat}, ${lng}`;
    const content = document.createElement('div');
    content.className = 'coordinate-popup-content';
    content.addEventListener('click', click => click.stopPropagation());
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'coordinate-copy';
    button.setAttribute('aria-label', `Copy latitude ${lat}, longitude ${lng}`);
    for (const label of ['Copy coordinates', `Latitude: ${lat}`, `Longitude: ${lng}`]) {
      const line = document.createElement('span'); line.textContent = label; button.appendChild(line);
    }
    const status = document.createElement('p');
    status.className = 'coordinate-copy-status';
    status.setAttribute('role', 'status'); status.setAttribute('aria-live', 'polite');
    status.textContent = 'Click to copy latitude, longitude.';
    button.addEventListener('click', async click => {
      click.stopPropagation();
      status.textContent = await copyCoordinates(text) ? `Copied: ${text}` : `Copy unavailable. Select and copy: ${text}`;
    });
    content.appendChild(button); content.appendChild(status);
    L.popup({className:'coordinate-popup', maxWidth:260}).setLatLng(event.latlng).setContent(content).openOn(map);
  }
  function renderProfile() {
    contexts();
    const note = $('provider-note');
    note.hidden = false;
    if (profile.values_simulated) note.textContent = 'Demo only. These land conditions and crop results are simulated.';
    else if (!comparisonReady(profile)) note.textContent = profile.factors.some(factor => factor.available)
      ? recommendationsPending : 'Crop recommendations aren’t ready yet.';
    else if (profile.provisional) note.textContent = 'Crop comparisons use provisional requirements awaiting agricultural review.';
    else note.hidden = true;
    const incomplete = profile.factors.some(factor => !factor.available)
      ? '<p class="profile-completeness"><strong>Insufficient data.</strong> One or more required environmental values are missing.</p>' : '';
    $('profile-content').innerHTML = incomplete + ['Climate','Terrain','Soil'].map(group => {
      const factors = profile.factors.filter(factor => factor.group === group);
      const values = factors.map(factor => '<div data-factor="' + esc(factor.key) + '"><div class="factor-label">' + esc(factor.label) + '</div>' +
        '<div class="factor-value' + (factor.available ? '' : ' factor-missing') + '">' + (factor.available ? esc(displayValue(factor)) : 'Unavailable') + '</div>' +
        (factor.available ? '' : '<small class="factor-unit">' + esc(missingReasons[factor.missing_reason] || 'No value is available at this point.') + '</small>') + '</div>').join('');
      return '<section class="factor-group factor-group-' + group.toLowerCase() + '"><h3>' + group + '</h3><div class="factor-grid">' + values +
        '</div><details><summary>Data source</summary>' + factors.map(provenance).join('') + '</details></section>';
    }).join('');
  }
  function modelDetails(model) {
    if (!model?.available) return '<p>Recommendations unavailable for this crop.</p>';
    if (!model.prediction) return '<p>Model prediction unavailable for this location.</p>';
    const algorithm = {random_forest:'Random Forest', gradient_boosting:'Gradient Boosting', svm:'SVM'}[model.algorithm] || 'Selected model';
    const prediction = '<p>' + esc(algorithm) + ' prediction: ' + esc(statuses[model.prediction]) + '</p>';
    if (!Number.isFinite(model.predicted_class_probability) || !Number.isFinite(model.probabilities?.meets_all)) return prediction;
    const confidence = (model.predicted_class_probability * 100).toFixed(2);
    const pass = (model.probabilities.meets_all * 100).toFixed(2);
    return prediction + `<p>Model confidence in predicted rule label: ${confidence}%. Probability of Meets All: ${pass}%.</p>` +
      '<details><summary>How this percentage is calculated</summary><p>' + esc(model.probability_method || 'Estimated class probability from the fitted classifier.') +
      '</p><p>Uncalibrated estimate for the rule label. Growing outcomes require separate evidence.</p></details>';
  }
  function renderRealCrops() {
    const provisional = results.provisional === true;
    const matches = results.crops.filter(crop => provisional ? results.recommended_crop_ids.includes(crop.id) : crop.criteria_status === 'meets_all');
    let title = provisional ? 'No provisional recommendations for this location' : 'No crop meets all criteria at this location';
    if (matches.length) title = (provisional ? 'Provisional recommendations: ' : 'Crops that meet the criteria: ') + matches.map(crop => crop.name).join(', ');
    else if (results.crops.every(crop => crop.criteria_status === 'insufficient_data')) title = 'Insufficient data for crop comparison';
    else if (results.crops.some(crop => crop.criteria_status === 'insufficient_data')) title = 'Some crops could not be assessed at this location';
    const factorStatuses = {match:'Meets requirement', fail:'Does not meet requirement', unavailable:'Value missing'};
    const cropStatuses = {meets_all:'Meets all requirements', fails_one_or_more:'Does not meet all requirements', insufficient_data:'Insufficient data'};
    const warning = document.querySelector('.results-warning');
    if (warning) {
      warning.hidden = false;
      warning.textContent = (provisional ? 'Provisional comparison using crop requirements awaiting agricultural review. ' : '') +
        'These results are preliminary. Before planting, confirm them through field inspection, soil testing, or consultation with agricultural personnel.';
    }
    const requirementLabel = provisional ? 'Provisional requirement: ' : 'Adopted requirement: ';
    $('results-content').innerHTML = '<div class="result-summary"><h3>' + esc(title) + '</h3></div><div class="crop-grid">' + results.crops.map(crop => {
      const factors = crop.comparisons.map(factor => '<div class="factor-details"><strong>' + esc(factor.label) + '</strong>' +
        '<span>Location value: ' + esc(displayValue(factor)) + '</span><span>' + requirementLabel + esc(factor.requirement) + '</span>' +
        '<span class="comparison-state">' + esc(factorStatuses[factor.state] || 'Check unavailable') + '</span></div>').join('');
      return '<article class="result-card"><h3>' + esc(crop.name) + '</h3><span class="status-badge ' + esc(crop.criteria_status) + '">' +
        esc(cropStatuses[crop.criteria_status] || 'Assessment unavailable') + '</span>' +
        (crop.model?.available === false || (provisional && crop.criteria_status !== 'insufficient_data') ? modelDetails(crop.model) : '') +
        '<details><summary>See why</summary>' + factors + '</details></article>';
    }).join('') + '</div>' + (provisional && results.versions.model_bundle ?
      '<p><a class="btn btn-outline" href="/model-evaluation?bundle=' + esc(encodeURIComponent(results.versions.model_bundle)) + '">View evaluation charts &amp; downloads</a></p>' : '');
  }
  function renderResults() {
    contexts();
    if (!comparisonReady(results)) {
      $('results-content').textContent = 'Recommendations unavailable. You can still view land conditions for this location.';
      return;
    }
    if (!results.results_simulated) { renderRealCrops(); return; }
    const recommended = results.crops.filter(crop => results.recommended_crop_ids.includes(crop.id));
    const summary = !results.complete ? 'Insufficient Data for all three crops' : recommended.length ? 'Demonstration matches: ' + recommended.map(c => c.name).join(' and ') : 'No crops meet all fictional fixture checks';
    const qualifier = results.crops.some(crop => crop.model?.trained === true)
      ? 'Temporary mock model — predictions and environmental values are simulated. Demo classifiers were trained only on synthetic data and are not agriculturally validated.'
      : 'Temporary mock model — predictions and environmental values are simulated. This placeholder is not trained or agriculturally validated.';
    const mockVersions = Object.values(results.versions.models || {}).filter(Boolean).join(', ') || 'Unavailable';
    const warning = document.querySelector('.results-warning');
    if (warning) { warning.hidden = false; warning.textContent = qualifier; }
    $('results-content').innerHTML = '<div class="result-summary"><h3>' + esc(summary) + '</h3><p>Temporary mock model · Simulated predictions</p></div><div class="crop-grid">' + results.crops.map(crop => '<article class="result-card"><h3>' + esc(crop.name) + '</h3><div class="scientific">' + esc(crop.scientific_name) + '</div><span class="status-badge ' + esc(crop.criteria_status || 'pending') + '">' + esc(statuses[crop.criteria_status] || 'Criteria configuration pending') + '</span><p>' + esc(crop.explanation) + '</p><details><summary>View Factor Details</summary>' + crop.comparisons.map(c => '<div class="factor-details"><strong>' + esc(c.label) + '</strong><span>Value: ' + (c.value === null ? 'Unavailable' : esc(c.value) + ' ' + esc(c.unit)) + '</span><span>' + esc(c.requirement) + '</span><span class="comparison-state">' + ({match:'✓ Match', fail:'× Fail', unavailable:'— Unavailable', configuration_pending:'Pending rule'}[c.state] || 'Pending rule') + '</span><span>Source: ' + esc(c.source) + '</span>' + (c.citation ? '<span>Citation: ' + esc(c.citation) + '</span>' : '') + '</div>').join('') + '</details></article>').join('') + '</div><details class="version-info"><summary>Assessment versions & limitations</summary><p>Release: ' + esc(results.versions.release) + ' · Criteria: ' + esc(results.versions.criteria || 'Not supplied') + '</p><p>Temporary mock models: ' + esc(mockVersions) + '</p><p>' + esc(qualifier) + ' Selected-point screening cannot guarantee survival, yield, or profitability.</p></details>';
  }
  async function load(kind) {
    if (!selected || busy || (realGIS && cityState !== 'inside') || (kind === 'assess' && !profile)) return;
    const requestEpoch = epoch;
    controller = new AbortController();
    busy = true; updateButtons();
    message(kind === 'environment' ? 'Loading land conditions…' : 'Comparing crops…');
    const payload = {latitude:selected.latitude, longitude:selected.longitude, scenario: $('scenario').value};
    if (kind === 'assess' && profile?.versions.mock_model) payload.mock_model_version = profile.versions.mock_model;
    if (kind === 'assess' && profile?.versions.model_bundle) payload.model_bundle_version = profile.versions.model_bundle;
    if (realGIS) { payload.provider = $('assessment-provider').value; payload.release_id = mapRelease; }
    if (profile) { payload.release_id = profile.versions.release; payload.criteria_version = profile.versions.criteria; }
    try {
      const response = await fetch(`/api/${kind}`, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload),signal:controller.signal});
      const data = await response.json();
      if (requestEpoch !== epoch) return;
      if (!response.ok) throw new Error(data.message || 'The service is unavailable. Please retry.');
      if (kind === 'environment') { profile = data; renderProfile(); }
      else {
        results = data; renderResults();
      }
      message();
      return true;
    } catch (error) {
      if (error.name !== 'AbortError' && requestEpoch === epoch)
        message('Service error. ' + (error.message || 'Unable to reach the assessment service. Please retry.'), true);
    } finally {
      if (requestEpoch === epoch) { busy = false; controller = null; updateButtons(); }
    }
  }
  async function compareCrops() {
    if (!selected || busy || (realGIS && cityState !== 'inside') || !comparisonReady(profile)) return;
    if (!results) {
      const warning = document.querySelector('.results-warning');
      if (warning) warning.hidden = true;
    }
    setModal('recommendations');
    if (!results) await load('assess');
  }
  async function openProfile() {
    if ($('location-card-open').disabled) return;
    setModal('profile');
    if (!profile) return load('environment');
  }
  function closeModal(focus = true) {
    if (!activeModal) return;
    const previous = activeModal;
    activeModal = null;
    $(previous + '-modal').close();
    if (busy) {
      epoch++; controller?.abort(); controller = null; busy = false; message();
    }
    $('location-card-open').setAttribute('aria-expanded', 'false');
    $('load-results').setAttribute('aria-expanded', 'false');
    updateButtons();
    if (focus && selected) $('location-card-open').focus();
  }
  function setModal(name) {
    if (activeModal === name) return;
    closeModal(false);
    activeModal = name;
    setPopover('layers-panel', false); setPopover('selection-tools', false); cancelSearch();
    $(name + '-modal').showModal();
    $('location-card-open').setAttribute('aria-expanded', String(name === 'profile'));
    $('load-results').setAttribute('aria-expanded', String(name === 'recommendations'));
    $(name + '-close').focus();
    updateButtons();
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
  function coordinateQuery(query) {
    // Decimal coordinates stay local; place names continue through place search.
    const number = '[+-]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)';
    const pair = new RegExp(`^(?:\\(\\s*(${number})\\s*,\\s*(${number})\\s*\\)|(${number})\\s*,\\s*(${number}))$`).exec(query);
    if (pair) {
      const latitude = Number(pair[1] ?? pair[3]), longitude = Number(pair[2] ?? pair[4]);
      return {attempt:true, valid:Number.isFinite(latitude) && Number.isFinite(longitude) && Math.abs(latitude) <= 90 && Math.abs(longitude) <= 180, latitude, longitude};
    }
    const attempt = new RegExp(`^${number}\\s*,`).test(query) || /^\(\s*[+\-\d.]/.test(query) || /^\(?\s*,/.test(query) ||
      /^\(?\s*(?:NaN|[+-]?Infinity)\s*,/i.test(query) || (query.startsWith('(') && query.includes(',')) ||
      new RegExp(`^${number}\\s+${number}$`).test(query);
    return {attempt, valid:false};
  }
  async function searchPlaces(event) {
    event.preventDefault();
    const query = $('place-query').value.trim();
    cancelSearch();
    if (query.length < 2 || query.length > 120) return;
    const coordinates = coordinateQuery(query);
    if (coordinates.attempt) {
      if (!coordinates.valid) { message('Use (latitude, longitude), for example (6.955, 126.216). Latitude must be -90 to 90 and longitude -180 to 180.', true); return; }
      selectPoint(coordinates.latitude, coordinates.longitude);
      map?.setView([coordinates.latitude, coordinates.longitude], 15);
      $('location-card').focus();
      return;
    }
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
          $('location-card').focus();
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
      source.textContent = [layer.source, formatResolution(layer.resolution), layer.resampling, 'Environmental display ranges'].filter(Boolean).join(' · ');
      section.appendChild(source); $('map-legend').appendChild(section);
    }
    if (filterResult) {
      const section = document.createElement('section');
      section.innerHTML = '<strong>Environmental matches</strong><span><i class="filter-match-key"></i>All selected filters</span><small>' + esc(filterResult.matched_pixels.toLocaleString()) + ' matching map pixels. Missing selected values excluded. Map samples, not crop recommendations.</small>';
      $('map-legend').appendChild(section);
    }
    $('map-legend').hidden = !legendEnabled || (!overlays.size && !filterResult);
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
  function filterMessage(text, error = false) {
    $('filter-message').textContent = text;
    $('filter-message').classList.toggle('error', error);
  }
  function updateFilterButtons() {
    const ready = realGIS && Boolean(map) && layersLoaded && Boolean(mapRelease) && $('assessment-provider').value === 'draft' && filterInputs.size > 0;
    $('filter-controls').disabled = !ready;
    $('filter-apply').disabled = !ready || filterBusy;
    $('filter-apply').setAttribute('aria-busy', String(filterBusy));
  }
  function invalidateFilters(note = 'Filters changed. Highlight matches to apply them.') {
    filterEpoch++; filterController?.abort(); filterController = null; filterBusy = false;
    if (filterOverlay) map?.removeLayer(filterOverlay);
    filterOverlay = filterResult = null;
    if (filterAnnouncement && $('assessment-message').textContent === filterAnnouncement) message();
    filterAnnouncement = null;
    filterMessage(note); showLegends(); updateFilterButtons();
  }
  function updateFilterSummary(controls) {
    const choices = controls.choices.filter(choice => choice.input.checked);
    const custom = controls.rows.filter(row => row.min.value.trim() || row.max.value.trim()).length;
    const parts = [];
    if (choices.length) parts.push(choices.length === 1 ? choices[0].label : `${choices.length} ${controls.categorical ? 'categories' : 'legend ranges'}`);
    if (custom) parts.push(`${custom} custom ${custom === 1 ? 'range' : 'ranges'}`);
    controls.summary.textContent = parts.join(' + ') || (controls.categorical ? 'Any category' : 'Any value · Choose ranges');
    if (controls.add) controls.add.disabled = controls.rows.length >= 32;
    for (const row of controls.rows) row.remove.disabled = controls.rows.length <= 1;
  }
  function clearFilterControls(controls) {
    for (const choice of controls.choices) choice.input.checked = false;
    for (const row of controls.rows) { row.min.value = ''; row.max.value = ''; }
    for (const row of controls.rows.slice(1)) row.element.remove();
    controls.rows = controls.rows.slice(0, 1);
    if (controls.advanced) controls.advanced.open = false;
    controls.menu.open = false; updateFilterSummary(controls);
  }
  function addCustomFilterRange(controls) {
    if (controls.rows.length >= 32) return;
    const index = controls.nextRow++;
    const row = {element:document.createElement('div')}; row.element.className = 'filter-custom-range';
    for (const bound of ['min', 'max']) {
      const label = document.createElement('label'); label.textContent = bound === 'min' ? 'Minimum' : 'Maximum';
      const input = document.createElement('input'); input.type = 'text'; input.inputMode = 'decimal'; input.className = 'form-control';
      input.id = `filter-${controls.key}-${bound}` + (index ? '-' + index : ''); input.placeholder = 'Any';
      input.setAttribute('aria-label', `${controls.key} custom range ${index + 1} ${bound === 'min' ? 'minimum' : 'maximum'}`);
      label.appendChild(input); row.element.appendChild(label); row[bound] = input;
    }
    const remove = document.createElement('button'); remove.type = 'button'; remove.className = 'filter-remove-range';
    remove.id = `filter-${controls.key}-remove-range-${index}`; remove.textContent = '×';
    remove.setAttribute('aria-label', `Remove ${controls.key} custom range ${index + 1}`); row.remove = remove;
    remove.addEventListener('click', () => {
      if (controls.rows.length <= 1) return;
      controls.rows = controls.rows.filter(item => item !== row); row.element.remove();
      updateFilterSummary(controls); invalidateFilters(); controls.add.focus();
    });
    row.element.appendChild(remove); controls.rows.push(row); controls.container.appendChild(row.element); updateFilterSummary(controls);
    return row;
  }
  function renderFilterFields() {
    $('filter-fields').replaceChildren(); filterInputs.clear();
    for (const layer of layerDefinitions) {
      const field = document.createElement('fieldset'); field.className = 'filter-factor'; field.disabled = !layer.available;
      const legend = document.createElement('legend'); legend.textContent = layer.label; field.appendChild(legend);
      const hint = document.createElement('small');
      hint.textContent = [layer.unit, layer.period ? `${layer.period.start_year}–${layer.period.end_year}` : '', layer.available ? '' : 'Dataset unavailable'].filter(Boolean).join(' · ');
      field.appendChild(hint);
      const controls = {choices:[], rows:[], key:layer.key, nextRow:0};
      const menu = document.createElement('details'); menu.className = 'filter-choice-menu';
      const summary = document.createElement('summary'); summary.id = 'filter-' + layer.key + '-summary';
      summary.setAttribute('aria-label', layer.label + ' options'); menu.appendChild(summary);
      const options = document.createElement('div'); options.className = 'filter-choice-options';
      const any = document.createElement('button'); any.type = 'button'; any.className = 'filter-any';
      any.id = 'filter-' + layer.key + '-any';
      any.textContent = 'Any value / clear this factor'; any.addEventListener('click', () => { clearFilterControls(controls); invalidateFilters(); });
      options.appendChild(any);
      const categorical = layer.type === 'categorical'; controls.categorical = categorical;
      const choices = categorical ? (layer.legend || []).filter(item => Number.isInteger(item.code) && Object.hasOwn(layer.categories || {}, String(item.code))).map(item => ({...item,value:item.code}))
        : (layer.display_breaks || []).slice(0, -1).map((_, index) => ({...layer.legend?.[index],value:index}));
      for (const choice of choices) {
        if (!choice.label) continue;
        const label = document.createElement('label'); label.className = 'filter-choice';
        const input = document.createElement('input'); input.type = 'checkbox'; input.checked = false;
        input.id = `filter-${layer.key}-${categorical ? 'code' : 'bin'}-${choice.value}`;
        input.setAttribute('aria-label', layer.label + ': ' + choice.label);
        const swatch = document.createElement('i'); swatch.style.backgroundColor = choice.color;
        const text = document.createElement('span'); text.textContent = choice.label;
        label.appendChild(input); label.appendChild(swatch); label.appendChild(text); options.appendChild(label);
        controls.choices.push({input, value:choice.value, label:choice.label});
      }
      if (!choices.length) {
        const note = document.createElement('small'); note.textContent = categorical ? 'No registered legend categories available.' : 'No registered legend ranges. Use Advanced filters.'; options.appendChild(note);
      }
      menu.appendChild(options); controls.menu = menu; controls.summary = summary; field.appendChild(menu);
      if (!categorical) {
        const advanced = document.createElement('details'); advanced.className = 'filter-advanced'; controls.advanced = advanced;
        const advancedSummary = document.createElement('summary'); advancedSummary.textContent = 'Advanced filters'; advanced.appendChild(advancedSummary);
        const rows = document.createElement('div'); rows.className = 'filter-custom-ranges'; controls.container = rows;
        const note = document.createElement('small'); note.textContent = 'Enter minimum and maximum values. Equal limits select one value.';
        advanced.appendChild(note); advanced.appendChild(rows);
        const add = document.createElement('button'); add.type = 'button'; add.id = 'filter-' + layer.key + '-add-range';
        add.className = 'filter-add-range'; add.textContent = '+ Add custom range'; controls.add = add;
        add.addEventListener('click', () => { const row = addCustomFilterRange(controls); invalidateFilters(); row?.min.focus(); });
        advanced.appendChild(add); field.appendChild(advanced); addCustomFilterRange(controls);
      }
      updateFilterSummary(controls);
      if (layer.available) filterInputs.set(layer.key, controls);
      $('filter-fields').appendChild(field);
    }
    filterMessage(realGIS ? 'Set ranges or categories, then highlight matches. Filters use real rasters; missing selected values are excluded.' : 'Filters require real registered rasters and an available map.');
    updateFilterButtons();
  }
  async function applyFilters(event) {
    event.preventDefault();
    if (filterBusy || !realGIS || !map || !layersLoaded || !mapRelease || $('assessment-provider').value !== 'draft') return;
    invalidateFilters('Checking environmental matches…');
    const filters = {};
    for (const [key, controls] of filterInputs) {
      const selected = controls.choices.filter(choice => choice.input.checked).map(choice => choice.value);
      if (controls.categorical) {
        if (selected.length) filters[key] = {codes:selected};
      } else {
        const ranges = [];
        for (const row of controls.rows) {
          const low = row.min.value.trim(), high = row.max.value.trim();
          if (!low && !high) continue;
          const minimum = low ? Number(low) : null, maximum = high ? Number(high) : null;
          if ((minimum !== null && !Number.isFinite(minimum)) || (maximum !== null && !Number.isFinite(maximum)) || (minimum !== null && maximum !== null && minimum > maximum)) {
            filterMessage('Enter valid ranges with minimum no greater than maximum.', true); return;
          }
          ranges.push({min:minimum, max:maximum});
        }
        if (selected.length || ranges.length) filters[key] = {bins:selected, ranges};
      }
    }
    if (!Object.keys(filters).length) { filterMessage('Set at least one range or category.', true); return; }
    const token = filterEpoch;
    filterController = new AbortController(); const requestController = filterController;
    filterBusy = true; updateFilterButtons();
    const timeout = setTimeout(() => requestController.abort(), 30000);
    try {
      const response = await fetch('/api/filter-search', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({release_id:mapRelease, filters}), signal:requestController.signal});
      const data = await response.json();
      if (token !== filterEpoch) return;
      if (!response.ok) throw new Error(data.message || 'Environmental filter search is unavailable. Retry.');
      if (data.release_id !== mapRelease) throw new Error('Environmental release mismatch. Reload the map.');
      const validBounds = Array.isArray(data.bounds) && data.bounds.length === 2 && data.bounds.every(pair => Array.isArray(pair) && pair.length === 2 && pair.every(Number.isFinite));
      if (!validBounds || !Number.isInteger(data.matched_pixels) || data.matched_pixels < 0 || !data.image_data_url?.startsWith('data:image/png;base64,')) throw new Error('Invalid filter response. Retry.');
      filterResult = data;
      const summary = data.matched_pixels ? data.matched_pixels.toLocaleString() + ' matching map pixels. All selected filters matched; missing selected values excluded.' : 'No map pixels match these filters. Missing selected values are excluded. Adjust the filters and retry.';
      if (data.matched_pixels) {
        const overlay = L.imageOverlay(data.image_data_url, data.bounds, {pane:'filterMatches', opacity:.85, interactive:false, alt:'Environmental filter matches; not crop recommendations'});
        filterOverlay = overlay;
        overlay.on('load', () => {
          if (token !== filterEpoch || filterOverlay !== overlay) return;
          filterMessage(summary); filterAnnouncement = summary; message(summary);
          setPopover('selection-tools', false); map.fitBounds(data.bounds, {padding:[36,36]});
        });
        overlay.on('error', () => {
          if (token !== filterEpoch || filterOverlay !== overlay) return;
          invalidateFilters('The matching-area highlight could not load. Retry.');
          filterMessage('The matching-area highlight could not load. Retry.', true);
          message('The matching-area highlight could not load. Retry.', true);
        });
        overlay.addTo(map); filterMessage('Matches found. Loading the map highlight…');
      } else { filterMessage(summary); filterAnnouncement = summary; message(summary); }
      showLegends();
    } catch (error) {
      if (token === filterEpoch) filterMessage(error.name === 'AbortError' ? 'Filter search timed out. Retry or narrow the filters.' : error.message || 'Filter search unavailable. Retry.', true);
    } finally {
      clearTimeout(timeout);
      if (token === filterEpoch) { filterBusy = false; filterController = null; updateFilterButtons(); }
    }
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
          outline = L.geoJSON(boundary.city_boundary, {pane:'outlines', interactive:false, style:{className:'mati-city-outline', color:'#17452d', weight:4, opacity:1, fill:false}});
          if ($('boundary-visible').checked) { barangays.addTo(map); outline.addTo(map); }
          fitMati();
          updateButtons();
          const initial = layerDefinitions.find(layer => layer.available);
          if (initial) { const input = layerInputs.get(initial.key); input.checked = true; toggleLayer(initial, input); }
        }
        layersLoaded = true;
        renderFilterFields();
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
        filterMessage('Environmental filters are unavailable. Retry Environmental layers to reload the collection.', true); updateFilterButtons();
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
      selectPoint(position.coords.latitude, position.coords.longitude, {source:'geolocation', accuracy:position.coords.accuracy});
      map?.setView([position.coords.latitude, position.coords.longitude],15);
      if (!realGIS) message('Your point is selected. City membership is unverified in legacy prototype mode.');
    }, error => {
      $('my-location').disabled = false;
      if (intent !== selectionIntent) return;
      message(error.code === 1 ? 'Location permission was denied. Select a point or enter coordinates instead.' : 'Unable to determine your location. Select a point or enter coordinates instead.', true);
    }, {enableHighAccuracy:true,timeout:15000,maximumAge:0});
  }
  if (typeof L !== 'undefined') {
    map = L.map('map').setView([6.955,126.216],11);
    const zoomControls = map.zoomControl?.getContainer();
    if (zoomControls) $('map-zoom-controls').appendChild(zoomControls);
    if (realGIS) { map.createPane('environmental').style.zIndex = 300; map.createPane('filterMatches').style.zIndex = 410; map.createPane('outlines').style.zIndex = 450; for (const pane of ['outlines','environmental','filterMatches']) map.getPane(pane).style.pointerEvents = 'none'; }
    $('map').querySelector('.map-loading')?.remove();
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom:19, attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(map).on('tileerror', () => message('Some map tiles could not load. Your selection remains available; you can enter coordinates.'));
    map.on('click', event => selectPoint(event.latlng.lat,event.latlng.lng));
    map.on('contextmenu', coordinatePopup);
  } else $('map').innerHTML = '<p class="map-loading">Map library unavailable. Enter (latitude, longitude) in the search bar to continue.</p>';
  $('scenario').addEventListener('change', () => { invalidate(); persist(); });
  function clearSelection() {
    selectionIntent++; locationEpoch++; locationController?.abort(); cityState = 'unverified'; cancelSearch();
    selected = null; invalidate(); persist();
    if (marker) { map.removeLayer(marker); marker = null; }
    $('location-card').hidden = true;
    $('place-query').focus();
    updateButtons();
  }
  $('clear-selection').addEventListener('click', clearSelection);
  $('back-to-mati').addEventListener('click', () => {
    if (cityState !== 'outside' || !outline) return;
    clearSelection();
    $('boundary-visible').checked = true;
    barangays?.addTo(map);
    outline.addTo(map);
    fitMati();
  });
  $('load-profile').addEventListener('click', openProfile);
  $('load-results').addEventListener('click', compareCrops);
  $('recommendations-retry').addEventListener('click', compareCrops);
  $('view-profile').addEventListener('click', openProfile);
  $('legend-toggle').addEventListener('click', () => { legendEnabled = !legendEnabled; showLegends(); });
  $('location-card-open').addEventListener('click', openProfile);
  for (const name of ['profile', 'recommendations']) {
    $(name + '-close').addEventListener('click', () => closeModal());
    $(name + '-modal').addEventListener('cancel', event => { event.preventDefault(); closeModal(); });
    $(name + '-modal').addEventListener('click', event => { if (event.target === $(name + '-modal')) closeModal(); });
  }
  $('place-search-form').addEventListener('submit', searchPlaces);
  $('place-query').addEventListener('input', cancelSearch);
  $('my-location').addEventListener('click', locateUser);
  $('layers-toggle').addEventListener('click', () => { const open = $('layers-panel').hidden; setPopover('selection-tools',false); setPopover('layers-panel',open); if (open) return loadLayers().then(() => { if (realGIS && selected && cityState === 'unavailable') return validateLocation(); }); });
  $('layers-close').addEventListener('click', () => { setPopover('layers-panel',false); $('layers-toggle').focus(); });
  $('selection-tools-toggle').addEventListener('click', () => { const open = $('selection-tools').hidden; setPopover('layers-panel',false); setPopover('selection-tools',open); if (open) return loadLayers(); });
  $('tools-close').addEventListener('click', () => { setPopover('selection-tools',false); $('selection-tools-toggle').focus(); });
  $('filter-form').addEventListener('submit', applyFilters);
  $('filter-form').addEventListener('input', () => { for (const controls of filterInputs.values()) updateFilterSummary(controls); invalidateFilters(); });
  $('filter-clear').addEventListener('click', () => {
    for (const controls of filterInputs.values()) clearFilterControls(controls);
    invalidateFilters('Filters cleared. Set ranges or categories to search again.');
  });
  document.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.key !== 'Escape') return;
    if (!$('selection-tools').hidden) {
      const open = [...filterInputs.values()].find(controls => controls.menu.open);
      if (open) { open.menu.open = false; open.summary.focus(); event.preventDefault(); return; }
    }
    if (!$('layers-panel').hidden) { setPopover('layers-panel',false); $('layers-toggle').focus(); }
    else if (!$('selection-tools').hidden) { setPopover('selection-tools',false); $('selection-tools-toggle').focus(); }
    else if (!$('search-results').hidden) { cancelSearch(); $('place-query').focus(); }
  });
  window.addEventListener('selecrop:layout', () => map?.invalidateSize());
  document.querySelector('.sidebar').addEventListener('transitionend', () => map?.invalidateSize());
  try {
    const saved = JSON.parse(sessionStorage.getItem(STORAGE_KEY) || 'null');
    if (saved?.selected) {
      if ([...$('scenario').options].some(option => option.value === saved.scenario)) $('scenario').value = saved.scenario;
      selectPoint(saved.selected.latitude,saved.selected.longitude,saved.selected);
    }
  } catch (_) { /* Ignore unavailable or corrupted local state. */ }
  function providerChanged() {
    invalidate(); persist();
    invalidateFilters('Filters cleared after changing data mode. Filter search is available in real-data mode only.');
    const mock = $('assessment-provider').value === 'mock';
    $('mock-tools').hidden = !mock;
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
  updateFilterButtons();
  updateButtons();
})();
