// DOM fixtures test state transitions without requiring a browser or map network.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

class Element {
  constructor() {
    this.value = ''; this.hidden = false; this.disabled = false; this.textContent = '';
    this.innerHTML = ''; this.listeners = {}; this.attributes = {}; this.dataset = {};
    this.children = []; this.style = {}; this.open = false;
    this.classes = new Set();
    this.classList = {toggle:(key, on) => {if (on) this.classes.add(key); else this.classes.delete(key);}, contains:key => this.classes.has(key)};
  }
  addEventListener(type, fn) {this.listeners[type] = fn;}
  emit(type, extras = {}) {return this.listeners[type]?.({preventDefault(){}, stopPropagation(){}, ...extras});}
  setAttribute(key, value) {this.attributes[key] = value;}
  removeAttribute(key) {delete this.attributes[key];}
  replaceChildren() {this.innerHTML = ''; this.children = [];}
  appendChild(child) {this.children.push(child);child.parentElement=this;}
  remove() {if(this.parentElement)this.parentElement.children=this.parentElement.children.filter(child=>child!==this);}
  focus() {this.focused = true;}
  select() {this.selected = true;}
  showModal() {this.open = true;}
  close() {this.open = false;}
  getClientRects() {return [1];}
  querySelector() {return null;}
  reset() {}
}

function workspace(fetch, withMap = false, realGIS = false, timers = {setTimeout, clearTimeout}, browser = {}) {
  const nodes = new Map();
  const get = id => {if (!nodes.has(id)) nodes.set(id, new Element()); return nodes.get(id);};
  get('scenario').value = 'multiple';
  get('assessment-provider').value = 'draft'; get('layer-opacity').value = '.65';
  get('boundary-visible').checked = true; get('marker-visible').checked = true;
  for (const id of ['layers-panel','selection-tools','search-results','location-card']) get(id).hidden = true;
  const contexts = [new Element(),new Element()];
  const storage = new Map();
  const document = {
    body:Object.assign(new Element(), {dataset:{gis:String(realGIS),mode:realGIS ? 'draft' : 'prototype'}}),
    getElementById:id => ['coordinate-form','latitude','longitude'].includes(id) ? null : get(id),
    querySelectorAll:query => query === '.selected-context' ? contexts : [],
    querySelector:get,
    createElement:() => new Element(), createTextNode:text => ({textContent:text}), addEventListener:() => {},
    execCommand:browser.execCommand,
    activeElement:browser.activeElement,
  };
  let geoSuccess, geoError;
  const sandbox = {document, fetch, AbortController, navigator:{clipboard:browser.clipboard,geolocation:{getCurrentPosition:(success,error) => {geoSuccess=success;geoError=error;}}}, window:{addEventListener:() => {}}, sessionStorage:{getItem:key => storage.get(key),setItem:(key,value) => storage.set(key,value),removeItem:key => storage.delete(key)}};
  const panes = {};
  const mapStub = {active:new Set(),listeners:{},setView(center,zoom){this.center=center;this.zoom=zoom;return this;},panTo(){},invalidateSize(){},on(event,handler){this.listeners[event]=handler;return this;},removeLayer(layer){this.active.delete(layer);},createPane(name){return panes[name]={style:{}};},getPane(name){return panes[name];},fitBounds(bounds){this.fitted=bounds;}};
  const layerStub = (url,options,bounds,kind) => ({url,options,bounds,kind,listeners:{},on(event,handler){this.listeners[event]=handler;return this;},addTo(target){target.active.add(this);return this;},setOpacity(value){this.options.opacity=value;},getBounds(){return 'actual-boundary-bounds';}});
  if (withMap) sandbox.L = {
    map:() => mapStub,
    tileLayer:(url,options) => layerStub(url,options,null,'tiles'),
    imageOverlay:(url,bounds,options) => layerStub(url,options,bounds,'image'),
    geoJSON:(data,options) => layerStub(null,options,null,'boundary'),
    marker:() => ({kind:'marker',addTo(target){if (realGIS) target.active.add(this);return this;},bindPopup(){return this;},setLatLng(){}}),
    popup:options => ({options,setLatLng(value){this.latlng=value;return this;},setContent(value){this.content=value;return this;},openOn(target){target.popup=this;return this;}}),
  };
  Object.assign(sandbox, timers);
  vm.runInNewContext(fs.readFileSync('static/js/assessment.js','utf8'), sandbox);
  const select = (latitude = '6.955', longitude = '126.216') => {
    get('place-query').value = `(${latitude}, ${longitude})`; return get('place-search-form').emit('submit');
  };
  return {get, select, storage, map:mapStub, panes, document, geoSuccess:position => geoSuccess(position), geoError:error => geoError(error)};
}

function response() {
  const factors = ['rainfall','temperature','elevation','slope','ph','texture'].map((key,index) => ({key,label:key,group:index < 2 ? 'Climate' : index < 4 ? 'Terrain' : 'Soil',value:0,available:true,unit:'demo'}));
  return {factors, versions:{release:'prototype-002'}, crops:[], recommended_crop_ids:[], complete:true, values_simulated:true, results_simulated:true};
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
  assert.equal(ui.get('load-results').disabled, true);
  assert.equal(ui.get('load-profile').disabled, true);
  second.resolve(ok(response())); await newRequest;
  assert.equal(ui.get('load-results').disabled, false);
  assert.equal(ui.get('profile-modal').open, true);
  assert.match(ui.get('selection-hint').textContent, /7\.00000/);
});

test('scenario changes invalidate both profile and results immediately', async () => {
  const ui = workspace(async () => ok(response()));
  ui.select(); await ui.get('load-profile').emit('click'); await ui.get('load-results').emit('click');
  assert.equal(ui.get('recommendations-modal').open, true);
  ui.get('scenario').value = 'missing'; ui.get('scenario').emit('change');
  assert.equal(ui.get('load-results').disabled, true); assert.equal(ui.get('recommendations-modal').open, false);
  assert.equal(ui.get('profile-content').innerHTML, ''); assert.equal(ui.get('results-content').innerHTML, '');
  assert.equal(ui.get('profile-modal').open, false);
});

test('six factors render, zero is retained, and source text is escaped', async () => {
  const data = response(); data.factors[0].value = '<img onerror="bad()">';
  const ui = workspace(async () => ok(data)); ui.select(); await ui.get('load-profile').emit('click');
  for (const factor of data.factors) assert.match(ui.get('profile-content').innerHTML, new RegExp(factor.label));
  assert.ok(ui.get('profile-content').innerHTML.includes('&lt;img'));
  assert.ok(!ui.get('profile-content').innerHTML.includes('<img'));
  assert.match(ui.get('profile-content').innerHTML, />0(?:\.0)? demo</);
  assert.match(ui.get('profile-content').innerHTML, /Data source/);
  assert.doesNotMatch(ui.get('profile-content').innerHTML, /drainage/i);
});

test('service errors do not unlock profile and clearing removes browser selection', async () => {
  const ui = workspace(async () => ({ok:false,json:async () => ({message:'Service unavailable'})}));
  ui.select(); assert.equal(ui.storage.size,1); await ui.get('load-profile').emit('click');
  assert.equal(ui.get('assessment-message').textContent,'Service error. Service unavailable');
  assert.equal(ui.get('load-results').disabled,true);
  ui.get('clear-selection').emit('click');
  assert.equal(ui.storage.size,0); assert.equal(ui.get('load-profile').disabled,true);
});

for (const page of ['home', 'assess']) test(`${page} drawer manages focus and respects the desktop navigation layout`, () => {
  const nodes = new Map(['menu-toggle','menu-icon','sidebar-toggle','sidebar','menu-backdrop','.app-shell'].map(id => [id,new Element()]));
  if (page === 'home') nodes.set('.mobile-brand', new Element());
  const links = [new Element(),new Element()]; const events = {};
  const document = {body:new Element(),getElementById:id => nodes.get(id),querySelector:selector => nodes.get(selector),addEventListener:(type,fn) => events[type] = fn,activeElement:null};
  document.body.dataset.page = page;
  links.forEach(link => link.focus = () => document.activeElement = link);
  nodes.get('menu-toggle').focus = () => document.activeElement = nodes.get('menu-toggle');
  nodes.get('sidebar').querySelector = () => links[0]; nodes.get('sidebar').querySelectorAll = () => links;
  const media = {matches:true,addEventListener:(_,fn) => media.change = fn};
  const preferences = new Map();
  vm.runInNewContext(fs.readFileSync('static/js/navigation.js','utf8'), {document,Event,localStorage:{getItem:key => preferences.get(key),setItem:(key,value) => preferences.set(key,value)},window:{matchMedia:() => media,dispatchEvent:() => {}}});
  assert.equal(nodes.get('sidebar').inert,true);
  nodes.get('menu-toggle').emit('click');
  assert.equal(nodes.get('sidebar').inert,false);
  assert.equal(nodes.get('.app-shell').inert,true);
  if (page === 'home') assert.equal(nodes.get('.mobile-brand').inert,true);
  assert.equal(nodes.get('menu-toggle').attributes['aria-expanded'],'true');
  assert.equal(document.activeElement,links[0]);
  document.activeElement=links.at(-1);
  events.keydown({key:'Tab',preventDefault() {}});
  assert.equal(document.activeElement,nodes.get('menu-toggle'));
  events.keydown({key:'Escape',preventDefault() {}});
  assert.equal(nodes.get('sidebar').inert,true); assert.equal(document.activeElement,nodes.get('menu-toggle'));
  assert.equal(nodes.get('.app-shell').inert,false);
  if (page === 'home') assert.equal(nodes.get('.mobile-brand').inert,false);
  media.matches = false; media.change();
  assert.equal(nodes.get('sidebar').inert,page === 'assess');
  if (page === 'assess') {
    nodes.get('menu-toggle').emit('click');
    assert.equal(nodes.get('menu-toggle').attributes['aria-expanded'],'true');
    events.keydown({key:'Escape',preventDefault() {}});
    assert.equal(nodes.get('menu-toggle').attributes['aria-expanded'],'false');
    assert.equal(document.activeElement,nodes.get('menu-toggle'));
    nodes.get('menu-toggle').emit('click');
    nodes.get('menu-backdrop').emit('click');
    assert.equal(nodes.get('sidebar').inert,true);
    return;
  }
  nodes.get('sidebar-toggle').emit('click');
  assert.equal(document.body.classList.contains('sidebar-collapsed'),true);
  assert.equal(nodes.get('sidebar-toggle').attributes['aria-expanded'],'false');
  assert.equal(preferences.get('selecrop.sidebar.collapsed'),'true');
  media.matches=true;media.change();
  assert.equal(document.body.classList.contains('sidebar-collapsed'),false);
  media.matches=false;media.change();
  assert.equal(document.body.classList.contains('sidebar-collapsed'),true);
});

test('search selects a named place and ZIP; its card opens only the environmental profile modal', async () => {
  const place={name:'Dahican',postcode:'8200',address:'Mati, Davao Oriental',latitude:6.95,longitude:126.27};
  const ui=workspace(async url => ok(url.startsWith('/api/places') ? {places:[place]} : response()));
  ui.get('place-query').value='Dahican';await ui.get('place-search-form').emit('submit');
  assert.equal(ui.get('search-results-list').children.length,1);
  ui.get('search-results-list').children[0].emit('click');
  assert.equal(ui.get('selection-label').textContent,'Dahican');
  assert.equal(ui.get('selection-postcode').textContent,'ZIP / Postal code 8200');
  assert.equal(ui.get('profile-modal').open,false);assert.equal(ui.get('location-card').hidden,false);
  await ui.get('location-card-open').emit('click');
  assert.equal(ui.get('profile-modal').open,true);assert.equal(ui.get('profile-modal').open,true);
  ui.get('profile-close').emit('click');assert.equal(ui.get('profile-modal').open,false);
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
  assert.equal(ui.get('selection-label').textContent,'Selected point');assert.equal(ui.get('selection-postcode').hidden,true);
});

test('unavailable environmental datasets expose disabled controls without adding fabricated overlays', async () => {
  const layers=['rainfall','temperature','elevation','slope','ph','texture'].map(key => ({key,label:key,available:false}));
  const ui=workspace(async () => ok({layers}));await ui.get('layers-toggle').emit('click');
  assert.equal(ui.get('layers-panel').hidden,false);assert.equal(ui.get('layers-list').children.length,6);
  assert.ok(ui.get('layers-list').children.every(label => label.children[0].disabled));
  assert.match(ui.get('layers-message').textContent,/No environmental coverage is simulated/);
});

test('configured factor toggles add and remove overlays with legends; failed tiles preserve selection', async () => {
  const layer={key:'rainfall',label:'Annual rainfall',available:true,version:'test',tile_url:'https://example.org/{z}/{x}/{y}.png',attribution:'Test source',legend:[{color:'#24583c',label:'Test class'}]};
  const ui=workspace(async () => ok({layers:[layer]}),true);ui.select();await ui.get('layers-toggle').emit('click');
  const checkbox=ui.get('layers-list').children[0].children[0];assert.equal(checkbox.disabled,false);
  checkbox.checked=true;checkbox.emit('change');assert.equal(ui.map.active.size,2);assert.equal(ui.get('map-legend').hidden,true);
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
  {key:'rainfall',label:'Annual rainfall',available:true,type:'numeric',minimum:0,maximum:2230.67,display_breaks:[0,1000.123456,2230.67],unit:'mm/year',period:{start_year:2001,end_year:2020},source:'Test source',resolution:{x:.01,y:.01,units:'degrees'},resampling:'bilinear',image_url:'/api/overlays/rainfall.png?release_id=registered-test-release',bounds:[[6.5,126],[7.2,126.5]],legend:[{label:'0.00 – 1000.12',color:'#b2e2e2'},{label:'1000.12 – 2230.67',color:'#24583c'},{label:'No Data',color:'#a0a0a0'}]},
  {key:'texture',label:'Soil texture',available:true,type:'categorical',categories:{10:'Sandy clay loam',7:'Loam'},unit:'category',source:'HWSD',resampling:'nearest',image_url:'/api/overlays/texture.png?release_id=registered-test-release',bounds:[[6.5,126],[7.2,126.5]],legend:[{code:10,label:'Sandy clay loam',color:'#24583c'},{code:7,label:'Loam',color:'#b2e2e2'},{label:'No Data',color:'#a0a0a0'}]},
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
  assert.equal(ui.get('layers-list').children.length,realLayers.layers.length);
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
  ui.select();await settled();assert.equal(ui.get('selection-coverage').textContent,'Inside Mati City');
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
  assert.equal(ui.get('selection-coverage').textContent,'Outside Mati City');
  assert.equal(ui.get('selection-label').textContent,'Choose a point inside Mati City');
  assert.equal(ui.get('back-to-mati').hidden,false);
  await ui.get('location-card-open').emit('click');assert.equal(profiles,0);assert.equal(ui.get('load-results').disabled,true);
  ui.get('boundary-visible').checked=false;ui.get('boundary-visible').emit('change');ui.map.fitted=null;
  ui.get('back-to-mati').emit('click');
  assert.equal(ui.get('location-card').hidden,true);
  assert.equal(ui.map.fitted,'actual-boundary-bounds');
  assert.equal(ui.get('boundary-visible').checked,true);
  assert.equal(ui.storage.size,0);
});

test('changing providers aborts a pending real land conditions request', async () => {
  const old=deferred();const requests=[];
  const data={...response(),values_simulated:false,results_simulated:false,configuration_state:'model_configuration_pending',versions:{release:realLayers.release_id,criteria:null},crops:[{id:'cacao',name:'Cacao',scientific_name:'Theobroma cacao',criteria_status:null,explanation:'Trained model unavailable',comparisons:[]}]};
  const ui=workspace(async (url,options) => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);if(url==='/api/location')return ok(validLocation);
    requests.push({payload:JSON.parse(options.body),signal:options.signal});return old.promise;
  },true,true);
  await settled();ui.select();await settled();const pending=ui.get('location-card-open').emit('click');
  assert.equal(requests[0].payload.release_id,realLayers.release_id);assert.equal(requests[0].payload.provider,'draft');
  ui.get('assessment-provider').value='mock';ui.get('assessment-provider').emit('change');
  old.resolve(ok(data));await pending;
  assert.equal(ui.get('profile-content').innerHTML,'');assert.equal(ui.get('results-content').innerHTML,'');
  assert.equal(requests[0].signal.aborted,true);
  assert.equal(ui.get('provider-note').hidden,true);
  assert.equal(ui.get('mock-tools').hidden,false);
});

test('temporary mock model is visibly simulated, pins its version, and clears when returning to real mode', async () => {
  const requests=[];
  const data={...response(),values_simulated:true,results_simulated:true,
    versions:{release:realLayers.release_id,criteria:'fictional-only',mock_model:'mock-v1<test>',models:{cacao:'mock-v1<cacao>'}},
    crops:[{id:'cacao',name:'Cacao',scientific_name:'Theobroma cacao',criteria_status:'meets_all',explanation:'Simulated output',comparisons:[],model:{available:true,simulated:true,trained:false,prediction:'meets_all'}}],recommended_crop_ids:['cacao']};
  const ui=workspace(async (url,options) => {
    if(url==='/api/layers')return ok(realLayers);
    if(url.startsWith('/api/boundary'))return ok(boundaryResponse);
    if(url==='/api/location')return ok(validLocation);
    requests.push(JSON.parse(options.body));return ok(data);
  },true,true);
  await settled();ui.get('assessment-provider').value='mock';ui.get('assessment-provider').emit('change');
  ui.select();await settled();await ui.get('location-card-open').emit('click');
  assert.equal(ui.get('load-results').textContent,'Compare demo crops');
  await ui.get('load-results').emit('click');
  assert.equal(requests[1].provider,'mock');
  assert.equal(requests[1].mock_model_version,'mock-v1<test>');
  assert.equal(requests[1].criteria_version,'fictional-only');
  assert.equal(requests[1].release_id,realLayers.release_id);
  assert.match(ui.get('results-content').innerHTML,/Temporary mock model/);
  assert.match(ui.get('results-content').innerHTML,/Simulated predictions/);
  assert.match(ui.get('results-content').innerHTML,/mock-v1&lt;cacao&gt;/);
  assert.doesNotMatch(ui.get('results-content').innerHTML,/<cacao>|Models: unavailable/);
  assert.match(ui.get('.results-warning').textContent,/not trained or agriculturally validated/);
  ui.get('assessment-provider').value='draft';ui.get('assessment-provider').emit('change');
  assert.equal(ui.get('results-content').innerHTML,'');
  assert.equal(ui.get('profile-content').innerHTML,'');
  assert.equal(ui.get('mock-tools').hidden,true);
});

test('trained demo warning states synthetic-only training instead of claiming an untrained placeholder', async () => {
  const data={...response(),values_simulated:true,results_simulated:true,
    versions:{release:'mock-release',models:{cacao:'synthetic-model/cacao'}},
    crops:[{id:'cacao',name:'Cacao',scientific_name:'Theobroma cacao',criteria_status:'meets_all',
      explanation:'Synthetic demo only',comparisons:[],model:{trained:true,simulated:true}}],recommended_crop_ids:['cacao']};
  const ui=workspace(async () => ok(data));
  ui.select();await ui.get('load-profile').emit('click');await ui.get('load-results').emit('click');
  assert.match(ui.get('.results-warning').textContent,/trained only on synthetic data/);
  assert.match(ui.get('.results-warning').textContent,/not agriculturally validated/);
  assert.doesNotMatch(ui.get('.results-warning').textContent,/placeholder is not trained/);
});

test('real provisional profiles show readable land conditions and enable recommendations from the profile', async () => {
  const requests=[];
  const data={...response(),values_simulated:false,results_simulated:false,provisional:true,recommendation:{available:true,status:'provisional'},
    versions:{release:realLayers.release_id,criteria:'provisional-criteria',model_bundle:'provisional-bundle'}};
  Object.assign(data.factors[0], {value:1837.96,unit:'mm/year',source:'Climate source',period:{start_year:2001,end_year:2020},resolution:{x:.01,y:.01,units:'degrees'}});
  Object.assign(data.factors[1], {value:27,unit:'degrees Celsius'});
  Object.assign(data.factors[5], {value:'Clay loam',unit:'category'});
  const ui=workspace(async (url,options) => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);if(url==='/api/location')return ok(validLocation);
    requests.push({url,payload:JSON.parse(options.body)});
    if(url==='/api/environment')return ok(data);
    return ok({...data, warning:'Provisional crop results', recommended_crop_ids:['ube'], crops:[
      {id:'cacao',name:'Cacao',criteria_status:'meets_all',comparisons:[],model:{available:false}},
      {id:'robusta',name:'Robusta coffee',criteria_status:'fails_one_or_more',comparisons:[],model:{available:false}},
      {id:'ube',name:'Ube',criteria_status:'meets_all',comparisons:[{label:'Slope',key:'slope',value:0,unit:'percent',state:'match',requirement:'Up to 15%'}],
        model:{available:true,algorithm:'random_forest',prediction:'meets_all',predicted_class_probability:.83,probabilities:{meets_all:.83}}}
    ]});
  },true,true);
  await settled();ui.select();await settled();await ui.get('location-card-open').emit('click');
  assert.match(ui.get('provider-note').textContent,/provisional requirements/);
  assert.equal(ui.get('load-results').hidden,false);
  assert.equal(ui.get('load-results').textContent,'Compare Provisional Crops');
  assert.deepEqual(requests.map(request=>request.url),['/api/environment']);
  const html=ui.get('profile-content').innerHTML;
  for(const value of ['1,838 mm/year','27.0 °C','Clay loam','Data source','Climate source','2001–2020','0.01° × 0.01°'])assert.ok(html.includes(value),value);
  await ui.get('load-results').emit('click');
  assert.deepEqual(requests[1].payload,{latitude:6.955,longitude:126.216,scenario:'multiple',model_bundle_version:'provisional-bundle',provider:'draft',release_id:realLayers.release_id,criteria_version:'provisional-criteria'});
  assert.equal(ui.get('recommendations-modal').open,true);
  const results=ui.get('results-content').innerHTML;
  assert.match(results,/Provisional recommendations: Ube/);
  assert.match(results,/Cacao/);
  assert.match(results,/Robusta coffee/);
  assert.match(results,/Provisional requirement: Up to 15%/);
  assert.match(results,/Model confidence in predicted rule label: 83\.00%/);
  assert.match(results,/model-evaluation\?bundle=provisional-bundle/);
});

test('legend starts closed, opens on request, and stays closed across overlay changes', async () => {
  const ui=workspace(async url => ok(url.startsWith('/api/boundary') ? boundaryResponse : realLayers),true,true);
  await settled();
  assert.equal(ui.get('map-legend').hidden,true);
  assert.equal(ui.get('legend-toggle').attributes['aria-pressed'],'false');
  assert.equal(ui.get('legend-toggle').attributes['aria-expanded'],'false');
  const originalLayers=ui.map.active.size;
  ui.get('legend-toggle').emit('click');
  assert.equal(ui.get('map-legend').hidden,false);
  assert.equal(ui.get('legend-toggle').attributes['aria-expanded'],'true');
  ui.get('legend-toggle').emit('click');
  assert.equal(ui.get('map-legend').hidden,true);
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

test('profiles without a recommendation provider keep land conditions available and the pending message', async () => {
  const calls=[];
  const ui=workspace(async url => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);if(url==='/api/location')return ok(validLocation);
    calls.push(url);return ok(modelPendingResponse());
  },true,true);
  await settled();ui.select();await settled();await ui.get('location-card-open').emit('click');
  assert.equal(ui.get('provider-note').textContent,'Land conditions are available. Crop recommendations aren’t ready yet.');
  assert.equal(ui.get('load-results').hidden,true);
  await ui.get('load-results').emit('click');
  assert.deepEqual(calls,['/api/environment']);
});

test('a missing factor is distinct from an unavailable comparison and preserves the profile', async () => {
  const data = modelPendingResponse();
  Object.assign(data.factors[5], {available:false,value:null,missing_reason:'source_nodata'});
  const ui=workspace(async url => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);if(url==='/api/location')return ok(validLocation);
    if(url==='/api/environment')return ok({...data,recommendation:{available:true,status:'validated'}});
    return ok({...data,recommendation:{available:false,status:'not_available'}});
  },true,true);
  await settled();ui.select();await settled();await ui.get('location-card-open').emit('click');
  assert.match(ui.get('profile-content').innerHTML,/Insufficient data/);
  assert.match(ui.get('profile-content').innerHTML,/No data in this map cell/);
  await ui.get('load-results').emit('click');
  assert.match(ui.get('results-content').textContent,/^Recommendations unavailable/);
  assert.doesNotMatch(ui.get('results-content').innerHTML,/result-card/);
  await ui.get('view-profile').emit('click');
  assert.equal(ui.get('profile-modal').open,true);
  assert.match(ui.get('profile-content').innerHTML,/Insufficient data/);
});

test('validated comparison pins the profile and lists every matching crop alongside the other results', async () => {
  const requests=[];
  const data={...modelPendingResponse(),recommendation:{available:true,status:'validated'},versions:{release:realLayers.release_id,criteria:'test-approved',model_bundle:'test-bundle'},
    crops:[['Cacao','meets_all'],['Robusta coffee','fails_one_or_more'],['Ube','meets_all']].map(([name,criteria_status])=>({name,criteria_status,comparisons:[{label:'Slope',value:12,key:'slope',unit:'percent',requirement:'Up to 15%',state:'match'}]}))};
  const ui=workspace(async (url,options) => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);if(url==='/api/location')return ok(validLocation);
    requests.push({url,payload:JSON.parse(options.body)});return ok(data);
  },true,true);
  await settled();ui.select();await settled();await ui.get('location-card-open').emit('click');
  assert.equal(ui.get('load-results').hidden,false);
  assert.equal(ui.get('load-results').textContent,'Recommend Crops');
  await ui.get('load-results').emit('click');
  assert.deepEqual(requests.map(r=>r.url),['/api/environment','/api/assess']);
  assert.equal(requests[1].payload.release_id,realLayers.release_id);
  assert.equal(requests[1].payload.criteria_version,'test-approved');
  assert.equal(requests[1].payload.model_bundle_version,'test-bundle');
  assert.equal(ui.get('recommendations-modal').open,true);
  assert.equal(ui.get('profile-modal').open,false);
  assert.match(ui.get('results-content').innerHTML,/Crops that meet the criteria: Cacao, Ube/);
  assert.match(ui.get('results-content').innerHTML,/Robusta coffee/);
  assert.match(ui.get('results-content').innerHTML,/See why/);
  assert.match(ui.get('results-content').innerHTML,/Adopted requirement: Up to 15%/);
  assert.match(ui.get('.results-warning').textContent,/preliminary.*field inspection, soil testing/);
  await ui.get('load-results').emit('click');assert.equal(requests.length,2);
});

test('land conditions rejects duplicate clicks and discards a stale profile after moving the point', async () => {
  const old=deferred();let profiles=0,assessments=0;
  const ui=workspace(async url => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);if(url==='/api/location')return ok(validLocation);
    if(url==='/api/environment'){profiles++;return old.promise;}assessments++;return ok(modelPendingResponse());
  },true,true);
  await settled();ui.select();await settled();
  const pending=ui.get('location-card-open').emit('click');
  assert.equal(ui.get('location-card-open').disabled,true);
  await ui.get('location-card-open').emit('click');assert.equal(profiles,1);
  ui.select('7','126.3');await settled();old.resolve(ok(modelPendingResponse()));await pending;
  assert.equal(assessments,0);assert.equal(ui.get('results-content').innerHTML,'');
});

test('a failed profile can be retried and outside points cannot load land conditions', async () => {
  let outside=false,assessments=0;
  const ui=workspace(async url => {
    if(url==='/api/layers')return ok(realLayers);if(url.startsWith('/api/boundary'))return ok(boundaryResponse);
    if(url==='/api/location')return outside ? {ok:false,json:async()=>({error:'outside_city',message:'Outside Mati'})} : ok(validLocation);
    if(url==='/api/environment')return {ok:false,json:async()=>({message:'Profile unavailable'})};
    assessments++;return ok(modelPendingResponse());
  },true,true);
  await settled();ui.select();await settled();await ui.get('location-card-open').emit('click');
  assert.equal(assessments,0);assert.equal(ui.get('assessment-message').textContent,'Service error. Profile unavailable');
  assert.equal(ui.get('load-profile').hidden,false);
  outside=true;ui.select('7','126.3');await settled();
  assert.equal(ui.get('location-card-open').disabled,true);
  await ui.get('location-card-open').emit('click');assert.equal(assessments,0);
});

test('independent profile and recommendation dialogs preserve the pinned profile and restore card focus', async () => {
  const calls=[];
  const ui=workspace(async url => {calls.push(url);return ok(response());});
  ui.select();await ui.get('location-card-open').emit('click');
  assert.equal(ui.get('profile-modal').open,true);
  assert.equal(ui.get('recommendations-modal').open,false);
  assert.deepEqual(calls,['/api/environment']);
  await ui.get('load-results').emit('click');
  assert.equal(ui.get('profile-modal').open,false);
  assert.equal(ui.get('recommendations-modal').open,true);
  assert.deepEqual(calls,['/api/environment','/api/assess']);
  await ui.get('view-profile').emit('click');
  assert.equal(ui.get('profile-modal').open,true);
  assert.equal(ui.get('recommendations-modal').open,false);
  assert.equal(calls.length,2);
  ui.get('profile-modal').emit('cancel');
  assert.equal(ui.get('profile-modal').open,false);
  assert.equal(ui.get('location-card-open').focused,true);
  assert.equal(ui.get('location-card-open').attributes['aria-expanded'],'false');
});

test('closing a comparison aborts the request and prevents late results or reopening', async () => {
  const pending=deferred();let signal;
  const ui=workspace(async (url,options) => {
    if(url==='/api/environment')return ok(response());
    signal=options.signal;return pending.promise;
  });
  ui.select();await ui.get('location-card-open').emit('click');const loading=ui.get('load-results').emit('click');
  assert.equal(ui.get('recommendations-modal').open,true);
  assert.equal(ui.get('profile-modal').open,false);
  ui.get('recommendations-close').emit('click');
  assert.equal(signal.aborted,true);
  assert.equal(ui.get('location-card-open').disabled,false);
  pending.resolve(ok(response()));await loading;
  assert.equal(ui.get('results-content').innerHTML,'');
  assert.equal(ui.get('recommendations-modal').open,false);
  assert.equal(ui.get('location-card-open').focused,true);
});

test('GPS card uses the verified location label and actual coordinates, retaining reported accuracy', async () => {
  let payload;
  const ui=workspace(async (url,options) => {
    if(url==='/api/layers')return ok(realLayers);
    if(url.startsWith('/api/boundary'))return ok(boundaryResponse);
    payload=JSON.parse(options.body);return ok(validLocation);
  },true,true);
  await settled();ui.get('my-location').emit('click');
  ui.geoSuccess({coords:{latitude:6.95,longitude:126.2,accuracy:12}});
  await settled();
  assert.equal(ui.get('selection-label').textContent,validLocation.location.label);
  assert.deepEqual(payload,{latitude:6.95,longitude:126.2,release_id:realLayers.release_id});
  assert.match(ui.get('selection-hint').textContent,/6\.95000.*126\.20000/);
  assert.equal(ui.get('selection-accuracy').hidden,false);
  assert.match(ui.get('selection-accuracy').textContent,/12 m/);
  assert.equal(ui.get('selection-postcode').hidden,true);
  assert.equal(ui.get('location-details').open,false);
  assert.equal(JSON.parse([...ui.storage.values()][0]).selected.name,validLocation.location.label);
});

test('header shows Philippine date and time, ticks, catches up and rolls the date over at local midnight', () => {
  const clock=new Element(),day=new Element(),hour=new Element(),events={};let tick,interval,now=Date.parse('2026-11-04T00:00:00Z');
  class ClockDate extends Date {constructor(){super(now);}}
  vm.runInNewContext(fs.readFileSync('static/js/live-clock.js','utf8'),{
    Date:ClockDate,Intl,document:{getElementById:id=>({'live-clock':clock,'clock-date':day,'clock-time':hour})[id],addEventListener:(name,handler)=>events[name]=handler},
    setInterval:(handler,milliseconds)=>{tick=handler;interval=milliseconds;},
  });
  assert.equal(interval,1000);assert.match(hour.textContent,/08:00:00/);
  assert.match(day.textContent,/Nov/);assert.match(day.textContent,/04/);assert.match(day.textContent,/2026/);
  now+=1000;tick();assert.match(hour.textContent,/08:00:01/);
  now+=60000;events.visibilitychange();assert.match(hour.textContent,/08:01:01/);
  assert.equal(clock.dateTime,'2026-11-04T00:01:01.000Z');
  now=Date.parse('2026-11-04T15:59:59Z');tick();assert.match(day.textContent,/04/);
  now+=1000;tick();assert.match(day.textContent,/05/);assert.match(hour.textContent,/12:00:00 AM/);
});

function filterField(ui,id) {
  const find = node => node.id === id ? node : (node.children || []).map(find).find(Boolean);
  const result=find(ui.get('filter-fields'));assert.ok(result,'Missing field '+id);return result;
}
const filterResponse = (count=2) => ({release_id:realLayers.release_id,bounds:realLayers.layers[0].bounds,matched_pixels:count,image_data_url:'data:image/png;base64,isolated-dom-fixture'});
const filterWorkspace = (fetchFilter,timers) => workspace(async (url,options) => {
  if(url==='/api/layers')return ok(realLayers);
  if(url.startsWith('/api/boundary'))return ok(boundaryResponse);
  if(url==='/api/location')return ok(validLocation);
  return fetchFilter(url,options);
},true,true,timers);

test('environmental filters pin the release, retain zero, combine categories and draw a separate highlight', async () => {
  let payload;
  const ui=filterWorkspace(async (url,options)=>{assert.equal(url,'/api/filter-search');payload=JSON.parse(options.body);return ok(filterResponse());});
  await settled();ui.select();await settled();
  filterField(ui,'filter-rainfall-min').value='0';filterField(ui,'filter-rainfall-max').value='2000';
  filterField(ui,'filter-texture-code-10').checked=true;
  await ui.get('filter-form').emit('submit');
  assert.deepEqual(payload,{release_id:realLayers.release_id,filters:{rainfall:{bins:[],ranges:[{min:0,max:2000}]},texture:{codes:[10]}}});
  const highlight=[...ui.map.active].find(layer=>layer.options?.pane==='filterMatches');assert.ok(highlight);
  assert.ok(ui.panes.filterMatches.style.zIndex>ui.panes.environmental.style.zIndex);
  assert.ok(ui.panes.filterMatches.style.zIndex<ui.panes.outlines.style.zIndex);
  highlight.listeners.load();assert.match(ui.get('filter-message').textContent,/2 matching map pixels/);
  assert.equal(ui.get('selection-tools').hidden,true);
  assert.equal(ui.get('selection-label').textContent,validLocation.location.label);
  assert.ok(ui.get('map-legend').children.some(node=>node.innerHTML.includes('Environmental matches')));
  ui.get('filter-clear').emit('click');
  assert.equal(ui.map.active.has(highlight),false);
  assert.equal(filterField(ui,'filter-rainfall-min').value,'');
  assert.equal(filterField(ui,'filter-texture-code-10').checked,false);
  assert.ok([...ui.map.active].some(layer=>layer.options?.pane==='environmental'));
});

test('edits abort filter requests and old responses cannot replace a newer highlight or clear its busy state', async () => {
  const first=deferred(),second=deferred();let calls=0,oldSignal;
  const ui=filterWorkspace((url,options)=>{if(++calls===1)oldSignal=options.signal;return (calls===1?first:second).promise;});
  await settled();filterField(ui,'filter-rainfall-min').value='1';
  const old=ui.get('filter-form').emit('submit');
  ui.get('filter-form').emit('input');assert.equal(oldSignal.aborted,true);
  filterField(ui,'filter-rainfall-min').value='2';const current=ui.get('filter-form').emit('submit');
  first.resolve(ok(filterResponse(1)));await old;
  assert.equal(ui.get('filter-apply').disabled,true);
  assert.equal([...ui.map.active].filter(layer=>layer.options?.pane==='filterMatches').length,0);
  second.resolve(ok(filterResponse(7)));await current;
  const overlay=[...ui.map.active].find(layer=>layer.options?.pane==='filterMatches');overlay.listeners.load();
  assert.match(ui.get('filter-message').textContent,/7 matching/);
  assert.equal(ui.get('filter-apply').disabled,false);
});

test('filter validation, empty results, failed images and release mismatch never leave a stale highlight', async () => {
  let count=0,calls=0,mismatch=false;
  const ui=filterWorkspace(async()=>{calls++;return ok({...filterResponse(count),release_id:mismatch?'other':realLayers.release_id});});
  await settled();await ui.get('filter-form').emit('submit');assert.equal(calls,0);
  filterField(ui,'filter-rainfall-min').value='2';filterField(ui,'filter-rainfall-max').value='1';
  await ui.get('filter-form').emit('submit');assert.equal(calls,0);assert.match(ui.get('filter-message').textContent,/valid ranges/);
  filterField(ui,'filter-rainfall-max').value='3';await ui.get('filter-form').emit('submit');
  assert.match(ui.get('filter-message').textContent,/No map pixels match/);
  count=2;await ui.get('filter-form').emit('submit');
  const overlay=[...ui.map.active].find(layer=>layer.options?.pane==='filterMatches');overlay.listeners.error();
  assert.equal(ui.map.active.has(overlay),false);assert.match(ui.get('filter-message').textContent,/could not load/);
  mismatch=true;await ui.get('filter-form').emit('submit');assert.match(ui.get('filter-message').textContent,/release mismatch/);
  assert.equal([...ui.map.active].filter(layer=>layer.options?.pane==='filterMatches').length,0);
});

test('clear and mock-mode changes cancel filter work; a late image load cannot revive it', async () => {
  const pending=deferred();let calls=0;
  const ui=filterWorkspace(()=>++calls===1?pending.promise:ok(filterResponse()));
  await settled();filterField(ui,'filter-rainfall-min').value='0';const old=ui.get('filter-form').emit('submit');
  ui.get('filter-clear').emit('click');pending.resolve(ok(filterResponse()));await old;
  assert.equal([...ui.map.active].filter(layer=>layer.options?.pane==='filterMatches').length,0);
  filterField(ui,'filter-rainfall-min').value='0';await ui.get('filter-form').emit('submit');
  const overlay=[...ui.map.active].find(layer=>layer.options?.pane==='filterMatches');
  ui.get('assessment-provider').value='mock';ui.get('assessment-provider').emit('change');
  overlay.listeners.load();assert.equal(ui.map.active.has(overlay),false);
  assert.equal(ui.get('filter-controls').disabled,true);
  assert.doesNotMatch(ui.get('filter-message').textContent,/2 matching/);
  await ui.get('filter-form').emit('submit');assert.equal(calls,2);
});

test('filter timeout releases the button for a retry without changing base environmental layers', async () => {
  const timers=[],ui=filterWorkspace((url,options)=>new Promise((_,reject)=>options.signal.addEventListener('abort',()=>reject({name:'AbortError'}))),{
    setTimeout:(fn,ms)=>{timers.push({fn,ms});return timers.length;},clearTimeout:()=>{},
  });
  await settled();filterField(ui,'filter-rainfall-min').value='0';const pending=ui.get('filter-form').emit('submit');
  timers.find(timer=>timer.ms===30000).fn();await pending;
  assert.match(ui.get('filter-message').textContent,/timed out/);
  assert.equal(ui.get('filter-apply').disabled,false);
  assert.ok([...ui.map.active].some(layer=>layer.options?.pane==='environmental'));
});

test('dropdowns combine several legend ranges and texture categories without rounding range boundaries', async () => {
  let payload;
  const ui=filterWorkspace(async(url,options)=>{payload=JSON.parse(options.body);return ok(filterResponse());});
  await settled();
  filterField(ui,'filter-rainfall-bin-0').checked=true;
  filterField(ui,'filter-rainfall-bin-1').checked=true;
  filterField(ui,'filter-texture-code-10').checked=true;
  filterField(ui,'filter-texture-code-7').checked=true;
  ui.get('filter-form').emit('input');
  assert.match(filterField(ui,'filter-rainfall-summary').textContent,/2 legend ranges/);
  assert.match(filterField(ui,'filter-texture-summary').textContent,/2 categories/);
  await ui.get('filter-form').emit('submit');
  assert.deepEqual(payload.filters,{rainfall:{bins:[0,1],ranges:[]},texture:{codes:[10,7]}});
  // Bin IDs reference registered full precision; rounded legend labels are not parsed.
  assert.equal(realLayers.layers[0].display_breaks[1],1000.123456);
  assert.doesNotMatch(JSON.stringify(payload),/1000\.12/);
  filterField(ui,'filter-texture-any').emit('click');
  assert.equal(filterField(ui,'filter-texture-code-10').checked,false);
  assert.equal(filterField(ui,'filter-texture-code-7').checked,false);
  assert.equal(filterField(ui,'filter-texture-summary').textContent,'Any category');
});

test('custom values and extra ranges combine with legend choices, can be removed, and Clear resets all choices', async () => {
  let payload;
  const ui=filterWorkspace(async(url,options)=>{payload=JSON.parse(options.body);return ok(filterResponse());});
  await settled();
  filterField(ui,'filter-rainfall-bin-0').checked=true;
  const low=filterField(ui,'filter-rainfall-min'),high=filterField(ui,'filter-rainfall-max');
  assert.equal(low.type,'text');assert.equal(low.inputMode,'decimal');
  low.value='0';high.value='0';
  filterField(ui,'filter-rainfall-add-range').emit('click');
  filterField(ui,'filter-rainfall-min-1').value='1500';filterField(ui,'filter-rainfall-max-1').value='1600';
  ui.get('filter-form').emit('input');
  await ui.get('filter-form').emit('submit');
  assert.deepEqual(payload.filters.rainfall,{bins:[0],ranges:[{min:0,max:0},{min:1500,max:1600}]});
  filterField(ui,'filter-rainfall-remove-range-1').emit('click');
  assert.match(filterField(ui,'filter-rainfall-summary').textContent,/1 custom range/);
  assert.equal(filterField(ui,'filter-rainfall-remove-range-0').disabled,true);
  ui.get('filter-clear').emit('click');
  assert.equal(filterField(ui,'filter-rainfall-bin-0').checked,false);
  assert.equal(low.value,'');assert.equal(high.value,'');
  assert.match(filterField(ui,'filter-rainfall-summary').textContent,/Any value/);
  assert.equal([...ui.map.active].filter(layer=>layer.options?.pane==='filterMatches').length,0);
});

test('search-bar decimal coordinates select and center locally, retaining signs, order and zero', async () => {
  let calls=0;const ui=workspace(async()=>{calls++;throw new Error('Coordinate query must not use place search');},true);
  const cases=[['(6.955, 126.216)',6.955,126.216],[' 6.95,126.2 ',6.95,126.2],['(-6.5, +126.25)',-6.5,126.25],['(0, 0)',0,0],['(+.5, -1.25)',.5,-1.25]];
  for(const [query,latitude,longitude] of cases){
    ui.get('place-query').value=query;await ui.get('place-search-form').emit('submit');
    const point=JSON.parse([...ui.storage.values()][0]).selected;
    assert.equal(point.latitude,latitude);assert.equal(point.longitude,longitude);
    assert.equal(ui.map.center[0],latitude);assert.equal(ui.map.center[1],longitude);assert.equal(ui.map.zoom,15);
    assert.equal(ui.get('location-card').hidden,false);assert.equal(ui.get('search-results').hidden,true);
    assert.equal(ui.get('selection-postcode').hidden,true);
  }
  assert.equal(calls,0);
});

test('invalid coordinate queries preserve the selected point and never reach external place search', async () => {
  let calls=0;const ui=workspace(async()=>{calls++;return ok({places:[]});});
  await ui.select();const before=[...ui.storage.values()][0];
  for(const query of ['(91, 126)','(6.95, 181)','126.216, 6.955','(6.95, nope)','(6.95,126.2','6.95 126.2','(,126.2)','NaN,126.2']){
    ui.get('assessment-message').textContent='';
    ui.get('place-query').value=query;await ui.get('place-search-form').emit('submit');
    assert.equal([...ui.storage.values()][0],before,query);
    assert.match(ui.get('assessment-message').textContent,/Use \(latitude, longitude\)/,query);
    assert.equal(ui.get('assessment-message').classList.contains('error'),true);
  }
  assert.equal(calls,0);
});

test('coordinate search aborts an older place request and late results cannot revive its suggestions', async () => {
  const pending=deferred();let signal,calls=0;
  const ui=workspace((url,options)=>{calls++;signal=options.signal;return pending.promise;});
  ui.get('place-query').value='Dahican';const searching=ui.get('place-search-form').emit('submit');
  ui.get('place-query').value='(6.955,126.216)';await ui.get('place-search-form').emit('submit');
  assert.equal(signal.aborted,true);
  pending.resolve(ok({places:[{name:'Stale place',latitude:0,longitude:0}]}));await searching;
  assert.equal(calls,1);assert.equal(ui.get('search-results').hidden,true);
  assert.equal(ui.get('search-results-list').children.length,0);
  assert.match(ui.get('selection-hint').textContent,/6\.95500.*126\.21600/);
});

test('right-click shows and copies the clicked coordinates without replacing the selection or profile', async () => {
  const copied=[];let requests=0;
  const ui=workspace(async()=>{requests++;return ok(response());},true,false,undefined,{clipboard:{writeText:async text=>copied.push(text)}});
  ui.select();await ui.get('load-profile').emit('click');
  const selection=[...ui.storage.values()][0],profile=ui.get('profile-content').innerHTML;
  ui.map.listeners.contextmenu({latlng:{lat:7.12345678,lng:126.7654321}});
  const [button,status]=ui.map.popup.content.children;
  assert.equal(button.children[1].textContent,'Latitude: 7.123457');
  assert.equal(button.children[2].textContent,'Longitude: 126.765432');
  assert.equal(copied.length,0);
  let stopped=false;await button.emit('click',{stopPropagation(){stopped=true;}});
  assert.equal(stopped,true);
  assert.deepEqual(copied,['7.123457, 126.765432']);
  assert.match(status.textContent,/^Copied:/);
  assert.equal([...ui.storage.values()][0],selection);
  assert.equal(ui.get('profile-content').innerHTML,profile);
  assert.equal(requests,1);
});

test('right-click retains zero and negative coordinates, wraps longitude, and rejects nonfinite positions', async () => {
  const copied=[];
  const ui=workspace(async()=>ok(response()),true,false,undefined,{clipboard:{writeText:async text=>copied.push(text)}});
  for(const [lat,lng,expected] of [[0,0,'0.000000, 0.000000'],[-6.955,-126.216,'-6.955000, -126.216000'],[7,486.216,'7.000000, 126.216000']]){
    ui.map.listeners.contextmenu({latlng:{lat,lng}});
    await ui.map.popup.content.children[0].emit('click');
    assert.equal(copied.at(-1),expected);
  }
  const popup=ui.map.popup;
  for(const latlng of [{lat:NaN,lng:126},{lat:91,lng:126},{lat:7,lng:Infinity}])ui.map.listeners.contextmenu({latlng});
  assert.equal(ui.map.popup,popup);
  assert.equal(ui.storage.size,0);
});

test('clipboard rejection uses a temporary copy fallback and restores focus', async () => {
  const previous=new Element();const commands=[];
  const ui=workspace(async()=>ok(response()),true,false,undefined,{activeElement:previous,
    clipboard:{writeText:async()=>{throw new Error('denied');}},execCommand:command=>{commands.push(command);return true;}});
  ui.map.listeners.contextmenu({latlng:{lat:6.955,lng:126.216}});
  await ui.map.popup.content.children[0].emit('click');
  assert.deepEqual(commands,['copy']);
  assert.equal(ui.document.body.children.length,0);
  assert.equal(previous.focused,true);
  assert.match(ui.map.popup.content.children[1].textContent,/^Copied:/);
});

test('failed clipboard copy reports selectable coordinates without claiming success', async () => {
  const ui=workspace(async()=>ok(response()),true,false,undefined,{execCommand:()=>false});
  ui.map.listeners.contextmenu({latlng:{lat:6.955,lng:126.216}});
  await ui.map.popup.content.children[0].emit('click');
  assert.equal(ui.map.popup.content.children[1].textContent,'Copy unavailable. Select and copy: 6.955000, 126.216000');
  assert.equal(ui.document.body.children.length,0);
});

test('a late clipboard result does not replace the coordinates in a newer popup', async () => {
  const pending=deferred();
  const ui=workspace(async()=>ok(response()),true,false,undefined,{clipboard:{writeText:()=>pending.promise}});
  ui.map.listeners.contextmenu({latlng:{lat:6,lng:126}});
  const copying=ui.map.popup.content.children[0].emit('click');
  ui.map.listeners.contextmenu({latlng:{lat:7,lng:127}});
  const current=ui.map.popup.content;
  pending.resolve();await copying;
  assert.equal(current.children[0].children[1].textContent,'Latitude: 7.000000');
  assert.equal(current.children[1].textContent,'Click to copy latitude, longitude.');
});
