// DOM fixtures test state transitions without requiring a browser or map network.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

class Element {
  constructor() {
    this.value = ''; this.hidden = false; this.disabled = false; this.textContent = '';
    this.innerHTML = ''; this.listeners = {}; this.attributes = {}; this.dataset = {};
    this.children = []; this.style = {};
    this.classes = new Set();
    this.classList = {toggle:(key, on) => {if (on) this.classes.add(key); else this.classes.delete(key);}, contains:key => this.classes.has(key)};
  }
  addEventListener(type, fn) {this.listeners[type] = fn;}
  emit(type, extras = {}) {return this.listeners[type]?.({preventDefault(){}, ...extras});}
  setAttribute(key, value) {this.attributes[key] = value;}
  removeAttribute(key) {delete this.attributes[key];}
  replaceChildren() {this.innerHTML = ''; this.children = [];}
  appendChild(child) {this.children.push(child);}
  focus() {this.focused = true;}
  getClientRects() {return [1];}
  querySelector() {return null;}
  reset() {}
}

function workspace(fetch, withMap = false, realGIS = false, timers = {setTimeout, clearTimeout}) {
  const nodes = new Map();
  const get = id => {if (!nodes.has(id)) nodes.set(id, new Element()); return nodes.get(id);};
  get('scenario').value = 'multiple';
  get('assessment-provider').value = 'draft'; get('layer-opacity').value = '.65';
  get('boundary-visible').checked = true; get('marker-visible').checked = true;
  for (const id of ['data-panel','layers-panel','selection-tools','search-results','location-card']) get(id).hidden = true;
  const stages = ['location','profile','results'].map(stage => Object.assign(new Element(), {dataset:{stage}}));
  const goButtons = ['location','profile'].map(go => Object.assign(new Element(), {dataset:{go}}));
  const contexts = [new Element(),new Element()];
  const storage = new Map();
  const document = {
    body:Object.assign(new Element(), {dataset:{gis:String(realGIS)}}),
    getElementById:get,
    querySelectorAll:query => query === '[data-stage]' ? stages : query === '[data-go]' ? goButtons : contexts,
    querySelector:query => query.startsWith('[data-stage') ? stages.find(stage => query.includes(`"${stage.dataset.stage}"`)) : get(query),
    createElement:() => new Element(), createTextNode:text => ({textContent:text}), addEventListener:() => {},
  };
  let geoSuccess, geoError;
  const sandbox = {document, fetch, AbortController, navigator:{geolocation:{getCurrentPosition:(success,error) => {geoSuccess=success;geoError=error;}}}, window:{addEventListener:() => {}}, sessionStorage:{getItem:key => storage.get(key),setItem:(key,value) => storage.set(key,value),removeItem:key => storage.delete(key)}};
  const panes = {};
  const mapStub = {active:new Set(),setView(){return this;},panTo(){},invalidateSize(){},on(){return this;},removeLayer(layer){this.active.delete(layer);},createPane(name){return panes[name]={style:{}};},getPane(name){return panes[name];},fitBounds(bounds){this.fitted=bounds;}};
  const layerStub = (url,options,bounds,kind) => ({url,options,bounds,kind,listeners:{},on(event,handler){this.listeners[event]=handler;return this;},addTo(target){target.active.add(this);return this;},setOpacity(value){this.options.opacity=value;},getBounds(){return 'actual-boundary-bounds';}});
  if (withMap) sandbox.L = {
    map:() => mapStub,
    tileLayer:(url,options) => layerStub(url,options,null,'tiles'),
    imageOverlay:(url,bounds,options) => layerStub(url,options,bounds,'image'),
    geoJSON:(data,options) => layerStub(null,options,null,'boundary'),
    marker:() => ({kind:'marker',addTo(target){if (realGIS) target.active.add(this);return this;},bindPopup(){return this;},setLatLng(){}}),
  };
  Object.assign(sandbox, timers);
  vm.runInNewContext(fs.readFileSync('static/js/assessment.js','utf8'), sandbox);
  const select = (latitude = '6.955', longitude = '126.216') => {
    get('latitude').value = latitude; get('longitude').value = longitude; get('coordinate-form').emit('submit');
  };
  return {get, select, stages, storage, map:mapStub, panes, geoSuccess:position => geoSuccess(position), geoError:error => geoError(error)};
}

function response() {
  const factors = ['rainfall','temperature','elevation','slope','ph','texture','drainage'].map((key,index) => ({key,label:key,group:index < 2 ? 'Climate' : index < 4 ? 'Terrain' : 'Soil',value:0,available:true,unit:'demo'}));
  return {factors, versions:{release:'prototype-001'}, crops:[], recommended_crop_ids:[], complete:true};
}
function deferred() {let resolve;const promise = new Promise(done => resolve = done);return {promise,resolve};}
const ok = data => ({ok:true,json:async () => data});

test('earlier responses cannot replace a newer selected point or clear its busy state', async () => {
  const first = deferred(), second = deferred(); let calls = 0;
  const ui = workspace(() => (++calls === 1 ? first : second).promise);
  ui.select();
  const oldRequest = ui.get('load-profile').emit('click');
  ui.select('7','126.3');
  const newRequest = ui.get('load-profile').emit('click');
  first.resolve(ok(response())); await oldRequest;
  assert.equal(ui.get('profile-content').innerHTML, '');
  assert.equal(ui.stages[1].disabled, true);
  assert.equal(ui.get('load-profile').disabled, true);
  second.resolve(ok(response())); await newRequest;
  assert.equal(ui.stages[1].disabled, false);
  assert.equal(ui.get('profile-stage').hidden, false);
  assert.match(ui.get('selection-hint').textContent, /7\.00000/);
});

test('scenario changes invalidate both profile and results immediately', async () => {
  const ui = workspace(async () => ok(response()));
  ui.select(); await ui.get('load-profile').emit('click'); await ui.get('load-results').emit('click');
  assert.equal(ui.stages[2].disabled, false);
  ui.get('scenario').value = 'missing'; ui.get('scenario').emit('change');
  assert.equal(ui.stages[1].disabled, true); assert.equal(ui.stages[2].disabled, true);
  assert.equal(ui.get('profile-content').innerHTML, ''); assert.equal(ui.get('results-content').innerHTML, '');
  assert.equal(ui.get('location-stage').hidden, false);
});

test('seven factors render, zero is retained, and source text is escaped', async () => {
  const data = response(); data.factors[0].value = '<img onerror="bad()">';
  const ui = workspace(async () => ok(data)); ui.select(); await ui.get('load-profile').emit('click');
  for (const factor of data.factors) assert.match(ui.get('profile-content').innerHTML, new RegExp(factor.label));
  assert.ok(ui.get('profile-content').innerHTML.includes('&lt;img'));
  assert.ok(!ui.get('profile-content').innerHTML.includes('<img'));
  assert.match(ui.get('profile-content').innerHTML, />0</);
});

test('service errors do not unlock profile and clearing removes browser selection', async () => {
  const ui = workspace(async () => ({ok:false,json:async () => ({message:'Service unavailable'})}));
  ui.select(); assert.equal(ui.storage.size,1); await ui.get('load-profile').emit('click');
  assert.equal(ui.get('assessment-message').textContent,'Service unavailable');
  assert.equal(ui.stages[1].disabled,true);
  ui.get('clear-selection').emit('click');
  assert.equal(ui.storage.size,0); assert.equal(ui.get('load-profile').disabled,true);
});

test('mobile drawer hides closed links, manages focus, and restores desktop navigation', () => {
  const nodes = new Map(['menu-toggle','sidebar-toggle','sidebar','menu-backdrop'].map(id => [id,new Element()]));
  const links = [new Element(),new Element()]; const events = {};
  const document = {body:new Element(),getElementById:id => nodes.get(id),addEventListener:(type,fn) => events[type] = fn,activeElement:null};
  links.forEach(link => link.focus = () => document.activeElement = link);
  nodes.get('menu-toggle').focus = () => document.activeElement = nodes.get('menu-toggle');
  nodes.get('sidebar').querySelector = () => links[0]; nodes.get('sidebar').querySelectorAll = () => links;
  const media = {matches:true,addEventListener:(_,fn) => media.change = fn};
  const preferences = new Map();
  vm.runInNewContext(fs.readFileSync('static/js/navigation.js','utf8'), {document,Event,localStorage:{getItem:key => preferences.get(key),setItem:(key,value) => preferences.set(key,value)},window:{matchMedia:() => media,dispatchEvent:() => {}}});
  assert.equal(nodes.get('sidebar').inert,true);
  nodes.get('menu-toggle').emit('click');
  assert.equal(nodes.get('sidebar').inert,false);
  assert.equal(nodes.get('menu-toggle').attributes['aria-expanded'],'true');
  assert.equal(document.activeElement,links[0]);
  events.keydown({key:'Escape'});
  assert.equal(nodes.get('sidebar').inert,true); assert.equal(document.activeElement,nodes.get('menu-toggle'));
  media.matches = false; media.change(); assert.equal(nodes.get('sidebar').inert,false);
  nodes.get('sidebar-toggle').emit('click');
  assert.equal(document.body.classList.contains('sidebar-collapsed'),true);
  assert.equal(nodes.get('sidebar-toggle').attributes['aria-expanded'],'false');
  assert.equal(preferences.get('selecrop.sidebar.collapsed'),'true');
  media.matches=true;media.change();
  assert.equal(document.body.classList.contains('sidebar-collapsed'),false);
  media.matches=false;media.change();
  assert.equal(document.body.classList.contains('sidebar-collapsed'),true);
});

test('search selects a named place and ZIP; its card opens the environmental panel', async () => {
  const place={name:'Dahican',postcode:'8200',address:'Mati, Davao Oriental',latitude:6.95,longitude:126.27};
  const ui=workspace(async url => ok(url.startsWith('/api/places') ? {places:[place]} : response()));
  ui.get('place-query').value='Dahican';await ui.get('place-search-form').emit('submit');
  assert.equal(ui.get('search-results-list').children.length,1);
  ui.get('search-results-list').children[0].emit('click');
  assert.equal(ui.get('selection-label').textContent,'Dahican');
  assert.equal(ui.get('selection-postcode').textContent,'ZIP / Postal code 8200');
  assert.equal(ui.get('data-panel').hidden,true);assert.equal(ui.get('location-card').hidden,false);
  await ui.get('location-card-open').emit('click');
  assert.equal(ui.get('data-panel').hidden,false);assert.equal(ui.get('profile-stage').hidden,false);
  ui.get('data-panel-close').emit('click');assert.equal(ui.get('data-panel').hidden,true);
  ui.get('clear-selection').emit('click');assert.equal(ui.get('location-card').hidden,true);
});

test('an edited query rejects late search responses without changing the selected point', async () => {
  const pending=deferred();const ui=workspace(() => pending.promise);
  ui.select();ui.get('place-query').value='Dahican';const searching=ui.get('place-search-form').emit('submit');
  ui.get('place-query').value='Other';ui.get('place-query').emit('input');
  pending.resolve(ok({places:[{name:'stale',latitude:0,longitude:0}]}));await searching;
  assert.equal(ui.get('search-results-list').children.length,0);assert.equal(ui.get('search-results').hidden,true);
  assert.equal(ui.get('selection-label').textContent,'Selected point');
});

test('location permission denial retains selection; late location cannot replace a chosen point', () => {
  const ui=workspace(async () => ok(response()));ui.select();
  ui.get('my-location').emit('click');ui.geoError({code:1});
  assert.match(ui.get('assessment-message').textContent,/denied/);assert.equal(ui.get('selection-label').textContent,'Selected point');
  ui.get('my-location').emit('click');ui.select('7','126.3');
  ui.geoSuccess({coords:{latitude:1,longitude:2}});
  assert.match(ui.get('selection-hint').textContent,/7\.00000/);
  ui.get('my-location').emit('click');ui.geoSuccess({coords:{latitude:6.95,longitude:126.2}});
  assert.equal(ui.get('selection-label').textContent,'My Location');assert.equal(ui.get('selection-postcode').textContent,'Postal code unavailable');
});

test('unavailable environmental datasets expose disabled controls without adding fabricated overlays', async () => {
  const layers=['rainfall','temperature','elevation','slope','ph','texture','drainage'].map(key => ({key,label:key,available:false}));
  const ui=workspace(async () => ok({layers}));await ui.get('layers-toggle').emit('click');
  assert.equal(ui.get('layers-panel').hidden,false);assert.equal(ui.get('layers-list').children.length,7);
  assert.ok(ui.get('layers-list').children.every(label => label.children[0].disabled));
  assert.match(ui.get('layers-message').textContent,/No environmental coverage is simulated/);
});

test('configured factor toggles add and remove overlays with legends; failed tiles preserve selection', async () => {
  const layer={key:'rainfall',label:'Annual rainfall',available:true,version:'test',tile_url:'https://example.org/{z}/{x}/{y}.png',attribution:'Test source',legend:[{color:'#24583c',label:'Test class'}]};
  const ui=workspace(async () => ok({layers:[layer]}),true);ui.select();await ui.get('layers-toggle').emit('click');
  const checkbox=ui.get('layers-list').children[0].children[0];assert.equal(checkbox.disabled,false);
  checkbox.checked=true;checkbox.emit('change');assert.equal(ui.map.active.size,2);assert.equal(ui.get('map-legend').hidden,false);
  const firstOverlay=[...ui.map.active].find(item => item.url===layer.tile_url);
  checkbox.checked=false;checkbox.emit('change');assert.equal(ui.map.active.size,1);assert.equal(ui.get('map-legend').hidden,true);
  checkbox.checked=true;checkbox.emit('change');
  firstOverlay.listeners.tileerror();assert.equal(checkbox.checked,true);assert.equal(ui.map.active.size,2);
  [...ui.map.active].find(item => item.url===layer.tile_url).listeners.tileerror();
  assert.equal(checkbox.checked,false);assert.equal(ui.map.active.size,1);
  assert.match(ui.get('layers-message').textContent,/selection and assessment are unchanged/);
  assert.equal(ui.get('selection-label').textContent,'Selected point');
});

const settled = () => new Promise(resolve => setImmediate(resolve));
const realLayers = {release_id:'registered-test-release', layers:[
  {key:'rainfall',label:'Annual rainfall',available:true,unit:'mm/year',period:{start_year:2001,end_year:2020},source:'Test source',resolution:{x:.01,y:.01,units:'degrees'},resampling:'bilinear',image_url:'/api/overlays/rainfall.png?release_id=registered-test-release',bounds:[[6.5,126],[7.2,126.5]],legend:[{label:'1771.18 – 2230.67',color:'#24583c'},{label:'No Data',color:'#a0a0a0'}]},
  {key:'texture',label:'Soil texture',available:true,unit:'category',source:'HWSD',resampling:'nearest',image_url:'/api/overlays/texture.png?release_id=registered-test-release',bounds:[[6.5,126],[7.2,126.5]],legend:[{label:'Sandy clay loam',color:'#24583c'},{label:'No Data',color:'#a0a0a0'}]}
]};
const boundaryResponse = {release_id:realLayers.release_id,city_boundary:{type:'FeatureCollection',features:[]},barangays:{type:'FeatureCollection',features:[]}};
const validLocation = {release_id:realLayers.release_id,location:{city_validity:'inside',label:'Test barangay',barangay:'Test barangay'}};

test('layer service failures replace loading with an error and a working retry', async () => {
  let calls = 0;
  const ui = workspace(async () => ++calls === 1
    ? {ok:false,json:async () => ({message:'Registered boundary failed integrity verification.'})}
    : ok(realLayers));
  await ui.get('layers-toggle').emit('click');
  assert.equal(ui.get('layers-list').children[0].textContent,'Environmental layers unavailable.');
  assert.equal(ui.get('layers-list').attributes['aria-busy'],'false');
  assert.match(ui.get('layers-message').textContent,/integrity verification/);
  assert.equal(ui.get('layers-list').children[1].textContent,'Retry');
  await ui.get('layers-list').children[1].emit('click');
  assert.equal(calls,2);
  assert.equal(ui.get('layers-list').children.length,2);
  assert.equal(ui.get('layers-list').children[0].children[0].type,'checkbox');
});

test('non-JSON failures and an empty registry leave an explicit layer state', async () => {
  const ui = workspace(async () => ({ok:false,json:async () => {throw new SyntaxError('Invalid JSON');}}));
  await ui.get('layers-toggle').emit('click');
  assert.equal(ui.get('layers-list').children[0].textContent,'Environmental layers unavailable.');
  const empty = workspace(async () => ok({release_id:null,layers:[],note:'Environmental collection unavailable.'}));
  await empty.get('layers-toggle').emit('click');
  assert.equal(empty.get('layers-list').children[0].textContent,'No registered environmental layers are available.');
});

test('a stalled layer request times out and allows another attempt', async () => {
  let expire, cleared = false;
  const ui = workspace((url,{signal}) => new Promise((resolve,reject) => {
    signal.addEventListener('abort', () => reject(Object.assign(new Error('Aborted'), {name:'AbortError'})));
  }),false,false,{setTimeout:(callback,delay) => {assert.equal(delay,15000);expire=callback;return 1;},clearTimeout:() => {cleared=true;}});
  const pending = ui.get('layers-toggle').emit('click');
  assert.equal(ui.get('layers-list').attributes['aria-busy'],'true');
  expire(); await pending;
  assert.match(ui.get('layers-message').textContent,/timed out/);
  assert.equal(ui.get('layers-list').children[1].textContent,'Retry');
  assert.equal(cleared,true);
});

test('boundary retries keep the release pinned and reject a different collection', async () => {
  const urls = [];
  const ui = workspace(async url => {
    urls.push(url);
    if (url.startsWith('/api/boundary')) return {ok:false,json:async () => ({message:'Boundary unavailable'})};
    return ok(url.includes('?') ? {...realLayers,release_id:'different-release'} : realLayers);
  },true,true);
  await settled();
  assert.match(ui.get('layers-message').textContent,/Boundary unavailable/);
  await ui.get('layers-list').children[1].emit('click');
  assert.equal(urls[2],'/api/layers?release_id=' + realLayers.release_id);
  assert.match(ui.get('layers-message').textContent,/release mismatch/);
  assert.equal([...ui.map.active].filter(layer => layer.kind === 'image').length,0);
});

test('real map pins one initial factor, keeps outlines above it, switches legend, opacity and independent visibility', async () => {
  const ui=workspace(async url => ok(url.startsWith('/api/boundary') ? boundaryResponse : url==='/api/location' ? validLocation : realLayers),true,true);
  await settled();
  assert.equal(ui.map.fitted,'actual-boundary-bounds');
  assert.equal(ui.panes.environmental.style.zIndex,300);assert.equal(ui.panes.outlines.style.zIndex,450);
  assert.equal([...ui.map.active].filter(layer=>layer.kind==='image').length,1);
  assert.equal([...ui.map.active].filter(layer=>layer.kind==='boundary').length,2);
  assert.match(ui.get('map-legend').children[0].innerHTML,/2001–2020/);
  const texture=ui.get('layers-list').children[1].children[0];texture.checked=true;texture.emit('change');
  assert.equal(ui.get('layers-list').children[0].children[0].checked,false);
  assert.equal([...ui.map.active].filter(layer=>layer.kind==='image').length,1);
  assert.match(ui.get('map-legend').children[0].innerHTML,/Soil texture/);
  assert.ok(ui.get('map-legend').children[0].children.some(row=>row.children?.some(node=>node.textContent==='Sandy clay loam')));
  ui.get('layer-opacity').value='.3';ui.get('layer-opacity').emit('input');
  assert.equal([...ui.map.active].find(layer=>layer.kind==='image').options.opacity,.3);
  ui.get('boundary-visible').checked=false;ui.get('boundary-visible').emit('change');
  assert.equal([...ui.map.active].filter(layer=>layer.kind==='boundary').length,0);
  ui.select();await settled();assert.equal(ui.get('city-status').textContent,'Inside Mati City');
  ui.get('marker-visible').checked=false;ui.get('marker-visible').emit('change');
  assert.equal([...ui.map.active].filter(layer=>layer.kind==='marker').length,0);
  texture.checked=false;texture.emit('change');assert.equal(ui.get('map-legend').hidden,true);
});

test('real city validation rejects stale locations and outside points cannot request a profile', async () => {
  const first=deferred(), second=deferred();let calls=0,profiles=0;
  const ui=workspace(async url => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);
    if(url==='/api/location')return (++calls===1 ? first : second).promise;
    profiles++;return ok(response());
  },true,true);
  await settled();ui.select();ui.select('7','126.3');
  first.resolve(ok(validLocation));await settled();assert.equal(ui.get('load-profile').disabled,true);
  second.resolve({ok:false,json:async()=>({error:'outside_city',message:'Outside verified city'})});await settled();
  assert.equal(ui.get('city-status').textContent,'Outside Mati City');
  await ui.get('location-card-open').emit('click');assert.equal(profiles,0);assert.equal(ui.stages[1].disabled,true);
});

test('real profile and recommendation status pin environmental release and absence of criteria; provider changes invalidate pending results', async () => {
  const old=deferred();const requests=[];
  const data={...response(),values_simulated:false,results_simulated:false,configuration_state:'model_configuration_pending',versions:{release:realLayers.release_id,criteria:null},crops:[{id:'cacao',name:'Cacao',scientific_name:'Theobroma cacao',criteria_status:null,explanation:'Trained model unavailable',comparisons:[]}]};
  const ui=workspace(async (url,options) => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);if(url==='/api/location')return ok(validLocation);
    requests.push(JSON.parse(options.body));return url==='/api/environment' ? ok(data) : old.promise;
  },true,true);
  await settled();ui.select();await settled();await ui.get('load-profile').emit('click');
  assert.equal(ui.get('profile-kind').textContent,'Real raster values');
  const pending=ui.get('load-results').emit('click');
  assert.equal(requests[1].release_id,realLayers.release_id);assert.equal(requests[1].criteria_version,null);assert.equal(requests[1].provider,'draft');
  ui.get('assessment-provider').value='mock';ui.get('assessment-provider').emit('change');
  old.resolve(ok(data));await pending;
  assert.equal(ui.get('profile-content').innerHTML,'');assert.equal(ui.get('results-content').innerHTML,'');
  assert.match(ui.get('provider-note').textContent,/both values and crop results are simulated/);
  assert.equal(ui.get('mock-tools').hidden,false);
});

test('legend starts enabled, can be hidden independently, and stays hidden across overlay changes', async () => {
  const ui=workspace(async url => ok(url.startsWith('/api/boundary') ? boundaryResponse : realLayers),true,true);
  await settled();
  assert.equal(ui.get('map-legend').hidden,false);
  assert.equal(ui.get('legend-toggle').attributes['aria-pressed'],'true');
  assert.equal(ui.get('legend-toggle').attributes['aria-expanded'],'true');
  const originalLayers=ui.map.active.size;
  ui.get('legend-toggle').emit('click');
  assert.equal(ui.get('map-legend').hidden,true);
  assert.equal(ui.get('legend-toggle').attributes['aria-pressed'],'false');
  assert.equal(ui.map.active.size,originalLayers);
  const texture=ui.get('layers-list').children[1].children[0]; texture.checked=true; texture.emit('change');
  assert.equal(ui.get('map-legend').hidden,true);
  ui.get('legend-toggle').emit('click');
  assert.equal(ui.get('map-legend').hidden,false);
  assert.match(ui.get('map-legend').children[0].innerHTML,/Soil texture/);
  texture.checked=false; texture.emit('change');
  assert.equal(ui.get('map-legend').hidden,true);
  assert.equal(ui.get('legend-toggle').attributes['aria-expanded'],'false');
  texture.checked=true; texture.emit('change');
  assert.equal(ui.get('map-legend').hidden,false);
});

function modelPendingResponse() {
  return {...response(),values_simulated:false,results_simulated:false,configuration_state:'model_configuration_pending',versions:{release:realLayers.release_id,criteria:null},crops:[{id:'cacao',name:'Cacao',scientific_name:'Theobroma cacao',criteria_status:null,explanation:'A validated trained model is required.',comparisons:[]}]};
}

test('card Recommend Crops loads profile then pinned model status directly and reuses existing results', async () => {
  const requests=[];
  const ui=workspace(async (url,options) => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);if(url==='/api/location')return ok(validLocation);
    requests.push({url,payload:JSON.parse(options.body)});return ok(modelPendingResponse());
  },true,true);
  await settled();assert.equal(ui.get('location-card-recommend').disabled,true);
  ui.select();await settled();assert.equal(ui.get('location-card-recommend').disabled,false);
  await ui.get('location-card-recommend').emit('click');
  assert.deepEqual(requests.map(r=>r.url),['/api/environment','/api/assess']);
  assert.equal(requests[1].payload.release_id,realLayers.release_id);
  assert.equal(requests[1].payload.criteria_version,null);
  assert.equal(ui.get('data-panel').hidden,false);
  assert.equal(ui.get('results-stage').hidden,false);
  assert.match(ui.get('results-content').innerHTML,/Trained model unavailable/);
  assert.doesNotMatch(ui.get('results-content').innerHTML,/Passing draft checks|Meets All Adopted Criteria/);
  await ui.get('location-card-recommend').emit('click');assert.equal(requests.length,2);
});

test('card recommendation rejects duplicate clicks and does not continue a stale profile into assessment', async () => {
  const old=deferred();let profiles=0,assessments=0;
  const ui=workspace(async url => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);if(url==='/api/location')return ok(validLocation);
    if(url==='/api/environment'){profiles++;return old.promise;}assessments++;return ok(modelPendingResponse());
  },true,true);
  await settled();ui.select();await settled();
  const pending=ui.get('location-card-recommend').emit('click');
  assert.equal(ui.get('location-card-recommend').disabled,true);
  await ui.get('location-card-recommend').emit('click');assert.equal(profiles,1);
  ui.select('7','126.3');await settled();old.resolve(ok(modelPendingResponse()));await pending;
  assert.equal(assessments,0);assert.equal(ui.get('results-content').innerHTML,'');
});

test('card recommendation stops after profile failure and remains disabled for outside points', async () => {
  let outside=false,assessments=0;
  const ui=workspace(async url => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);
    if(url==='/api/location')return outside ? {ok:false,json:async()=>({error:'outside_city',message:'Outside Mati'})} : ok(validLocation);
    if(url==='/api/environment')return {ok:false,json:async()=>({message:'Profile unavailable'})};
    assessments++;return ok(modelPendingResponse());
  },true,true);
  await settled();ui.select();await settled();await ui.get('location-card-recommend').emit('click');
  assert.equal(assessments,0);assert.equal(ui.get('assessment-message').textContent,'Profile unavailable');
  outside=true;ui.select('7','126.3');await settled();
  assert.equal(ui.get('location-card-recommend').disabled,true);
  await ui.get('location-card-recommend').emit('click');assert.equal(assessments,0);
});
