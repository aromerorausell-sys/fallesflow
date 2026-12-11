// FallesFlow · herramienta: calles cortadas, ¿mi calle? y ruta de fallas (mapa vectorial MapLibre con estilo propio y 3D)
"use strict";
const INICIO = new Date(2027, 2, 15, 0, 0);
const DIAS_N = [15, 16, 17, 18, 19];
const MOM_H = [10, 14, 18, 22, 1];
const CORTADA = 60, PUEDE = 35;           // umbrales de probabilidad (%)
const CENTRO = [-0.3763, 39.4699];        // [lon, lat]
const COL_FALLA = {E: "#1B2A41", P: "#3A78C2", R: "#A9BBCE"};
const grupo = s => s === "E" ? "E" : (s === "1A" || s === "1B") ? "P" : "R";
const SECCION = s => t().sec[s] || (s ? `${s[0]}ª ${s.slice(1)}` : "");
const movil = () => window.innerWidth < 860;
const $ = id => document.getElementById(id);

// paleta del mapa: claro y cálido, Turia verde, mar azul
const PALETA = {fondo: "#F5F0E8", residencial: "#F1EADF", agua: "#9FD3EA", verde: "#C5E6B3", calle: "#FFFFFF", borde: "#E4DACA", edificio: "#E7DFD2", texto: "#5F6673"};

let dia = 18, h = 14, TRAMOS, PRED, FALLAS, mapa, listo = false, marcaSalida = null, marcasRuta = [], salida = null, salidaTxt = null, eligiendo = false, es3D = true, popup;
const ruta = {sec: "E1", n: 5};
const idx = () => (dia - 15) * 24 + h;
const hhmm = x => `${String(x).padStart(2, "0")}:00`;
const nombreDia = d => t().diasLargo[d - 15];

function actoDe(d, hh) {
  const A = t().actos, a = [];
  if (hh === 13 || hh === 14) a.push(A.mascleta);
  if ((d === 15 && hh >= 20) || (d === 16 && hh <= 8)) a.push(A.planta);
  if ((d === 17 || d === 18) && hh >= 15) a.push(A.ofrenda);
  if ((d === 18 || d === 19) && hh <= 1) a.push(d === 19 ? A.nit : A.finOfrenda);
  if ([16, 17, 18].includes(d) && hh === 0) a.push(A.castillo);
  if (d === 19 && hh === 19) a.push(A.cabalgata);
  if (d === 19 && hh >= 20) a.push(A.crema);
  return a.join(t().y);
}
function dist(a, b) { // a, b = [lat, lon]
  const R = 6371000, r = Math.PI / 180, dp = (b[0] - a[0]) * r, dl = (b[1] - a[1]) * r;
  const x = Math.sin(dp / 2) ** 2 + Math.cos(a[0] * r) * Math.cos(b[0] * r) * Math.sin(dl / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(x));
}
const prob = (id, i = idx()) => (PRED.prob[id] || [])[i] || 0;
const base = n => n.split(" (")[0].replace(/\s+/g, " ").trim();
const nivel = p => p >= CORTADA ? "cortada" : p >= PUEDE ? "puede" : null;
const vacio = () => ({type: "FeatureCollection", features: []});

// ---------- mapa
mapa = new maplibregl.Map({
  container: "mapa", style: "https://tiles.openfreemap.org/styles/positron",
  center: CENTRO, zoom: 14.2, pitch: 50, bearing: -18, maxPitch: 70, attributionControl: false, cooperativeGestures: false
});
mapa.scrollZoom.disable();
mapa.on("click", () => mapa.scrollZoom.enable());
mapa.addControl(new maplibregl.NavigationControl({visualizePitch: true}), "top-left");
mapa.addControl(new maplibregl.AttributionControl({compact: true, customAttribution: "Ajuntament de València (CC-BY 4.0)"}), "bottom-left");

function estilizar() {
  // repinta el estilo base con la paleta de FallesFlow
  for (const l of mapa.getStyle().layers) {
    const sl = l["source-layer"] || "", id = l.id;
    try {
      if (l.type === "background") mapa.setPaintProperty(id, "background-color", PALETA.fondo);
      else if (l.type === "fill" && sl === "water") mapa.setPaintProperty(id, "fill-color", PALETA.agua);
      else if (l.type === "fill" && (sl === "park" || /park|grass|wood|forest|garden|pitch|cemetery/.test(id))) { mapa.setPaintProperty(id, "fill-color", PALETA.verde); mapa.setPaintProperty(id, "fill-opacity", 1); }
      else if (l.type === "fill" && sl === "landcover") { mapa.setPaintProperty(id, "fill-color", PALETA.verde); mapa.setPaintProperty(id, "fill-opacity", .8); }
      else if (l.type === "fill" && sl === "landuse") mapa.setPaintProperty(id, "fill-color", PALETA.residencial);
      else if (l.type === "fill" && sl === "building") mapa.setLayoutProperty(id, "visibility", "none");
      else if (l.type === "line" && sl === "waterway") mapa.setPaintProperty(id, "line-color", PALETA.agua);
      else if (l.type === "line" && sl === "transportation") mapa.setPaintProperty(id, "line-color", /casing|outline/.test(id) ? PALETA.borde : PALETA.calle);
      else if (l.type === "line" && sl === "boundary") mapa.setLayoutProperty(id, "visibility", "none");
      else if (l.type === "symbol" && (sl === "poi" || sl === "aerodrome_label" || sl === "mountain_peak")) mapa.setLayoutProperty(id, "visibility", "none");
      else if (l.type === "symbol") { mapa.setPaintProperty(id, "text-color", PALETA.texto); mapa.setPaintProperty(id, "text-halo-color", "rgba(255,255,255,.9)"); }
    } catch (e) { /* capa sin esa propiedad */ }
  }
}

function primeraEtiqueta() { const l = mapa.getStyle().layers.find(x => x.type === "symbol"); return l && l.id; }
function fuente() { const l = mapa.getStyle().layers.find(x => x.type === "symbol" && x.layout && x.layout["text-font"]); return l ? l.layout["text-font"] : ["Noto Sans Regular"]; }

mapa.on("load", () => {
  estilizar();
  const antesDe = primeraEtiqueta();
  mapa.addLayer({id: "edificios-3d", type: "fill-extrusion", source: "openmaptiles", "source-layer": "building", minzoom: 13.5,
    paint: {"fill-extrusion-color": PALETA.edificio, "fill-extrusion-opacity": .8,
      "fill-extrusion-height": ["coalesce", ["get", "render_height"], 9], "fill-extrusion-base": ["coalesce", ["get", "render_min_height"], 0]}}, antesDe);
  mapa.addSource("tramos", {type: "geojson", data: vacio()});
  mapa.addSource("foco", {type: "geojson", data: vacio()});
  mapa.addSource("fallas", {type: "geojson", data: vacio()});
  mapa.addSource("ruta", {type: "geojson", data: vacio()});
  mapa.addLayer({id: "foco", type: "line", source: "foco", paint: {"line-color": "#1B2A41", "line-width": 22, "line-opacity": .2}, layout: {"line-cap": "round"}});
  mapa.addLayer({id: "puede", type: "line", source: "tramos", filter: ["==", ["get", "nivel"], "puede"],
    paint: {"line-color": "#F08A00", "line-width": ["interpolate", ["linear"], ["zoom"], 12, 3, 16, 7], "line-dasharray": [0.2, 1.6]}, layout: {"line-cap": "round"}});
  mapa.addLayer({id: "cortada-base", type: "line", source: "tramos", filter: ["==", ["get", "nivel"], "cortada"],
    paint: {"line-color": "#E0301E", "line-width": ["interpolate", ["linear"], ["zoom"], 12, 5, 16, 12]}});
  mapa.addLayer({id: "cortada-cinta", type: "line", source: "tramos", filter: ["==", ["get", "nivel"], "cortada"],
    paint: {"line-color": "#FFFFFF", "line-width": ["interpolate", ["linear"], ["zoom"], 12, 2.5, 16, 6], "line-dasharray": [1.2, 1.2]}});
  mapa.addLayer({id: "cortada-nombre", type: "symbol", source: "tramos", minzoom: 15, filter: ["all", ["==", ["get", "nivel"], "cortada"], [">=", ["get", "p"], 80]],
    layout: {"symbol-placement": "line", "text-field": ["get", "base"], "text-font": fuente(), "text-size": 12.5, "text-offset": [0, -1.4]},
    paint: {"text-color": "#B0200F", "text-halo-color": "#fff", "text-halo-width": 2}});
  mapa.addLayer({id: "ruta", type: "line", source: "ruta", paint: {"line-color": "#1D5FA8", "line-width": 6, "line-opacity": .9}, layout: {"line-cap": "round", "line-join": "round"}});
  mapa.addLayer({id: "fallas", type: "circle", source: "fallas",
    paint: {"circle-color": ["match", ["get", "g"], "E", COL_FALLA.E, "P", COL_FALLA.P, COL_FALLA.R],
      "circle-radius": ["interpolate", ["linear"], ["zoom"], 12, ["match", ["get", "g"], "E", 4.5, "P", 3.5, 2.5], 16, ["match", ["get", "g"], "E", 9, "P", 7, 5]],
      "circle-stroke-color": "#fff", "circle-stroke-width": 2, "circle-pitch-alignment": "map"}});

  popup = new maplibregl.Popup({closeButton: false, closeOnClick: false, offset: 10});
  const hover = (capa, html) => {
    mapa.on("mousemove", capa, e => { mapa.getCanvas().style.cursor = "pointer"; popup.setLngLat(e.lngLat).setHTML(html(e.features[0].properties)).addTo(mapa); });
    mapa.on("mouseleave", capa, () => { mapa.getCanvas().style.cursor = ""; popup.remove(); });
  };
  hover("cortada-base", p => `<b>${p.nombre}</b><br>${t().cortada}`);
  hover("puede", p => `<b>${p.nombre}</b><br>${t().puedeLargo}`);
  hover("fallas", p => `<b>${p.nombre}</b><br>${t().fallaDe} ${SECCION(p.seccion)}`);
  mapa.on("click", "fallas", e => { const p = e.features[0].properties;
    new maplibregl.Popup({offset: 10}).setLngLat(e.lngLat).setHTML(`<h3>${p.nombre}</h3>${t().fallaDe} ${SECCION(p.seccion)}${p.lema ? `<br>${t().lema2026}: «${p.lema}»` : ""}`).addTo(mapa); });
  mapa.on("click", e => { if (eligiendo) ponerSalida([e.lngLat.lat, e.lngLat.lng], "puntoMapa"); });
  listo = true;
  if (TRAMOS) pintarMapa();
  if (FALLAS) mapa.getSource("fallas").setData({type: "FeatureCollection", features: FALLAS.features.map(f => ({...f, properties: {...f.properties, g: grupo(f.properties.seccion)}}))});
});

// botón 2D / 3D
$("btn-3d").onclick = () => {
  es3D = !es3D;
  mapa.easeTo({pitch: es3D ? 50 : 0, bearing: es3D ? -18 : 0, duration: 900});
  if (listo) mapa.setLayoutProperty("edificios-3d", "visibility", es3D ? "visible" : "none");
  $("btn-3d").textContent = es3D ? "2D" : "3D";
};

function ponerLeyenda() {
  const l = t().leyenda;
  $("leyenda").innerHTML = `<div><span class="l-cinta"></span>${l[0]}</div><div><span class="l-puede"></span>${l[1]}</div>
    <div><span class="l-punto" style="background:${COL_FALLA.E}"></span>${l[2]}</div>
    <div><span class="l-punto" style="background:${COL_FALLA.P}"></span>${l[3]}</div>
    <div><span class="l-punto" style="background:${COL_FALLA.R}"></span>${l[4]}</div>`;
}

Promise.all(["data/tramos.geojson", "data/prediccion_2027.json", "data/fallas.geojson"].map(u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.json(); })))
  .then(([tr, p, f]) => {
    TRAMOS = tr; PRED = p; FALLAS = f;
    TRAMOS.features.forEach(ft => { const c = ft.geometry.coordinates, m = c[Math.floor(c.length / 2)]; ft.properties.medio = [m[1], m[0]]; ft.properties.base = base(ft.properties.nombre); });
    if (listo) mapa.getSource("fallas").setData({type: "FeatureCollection", features: FALLAS.features.map(x => ({...x, properties: {...x.properties, g: grupo(x.properties.seccion)}}))});
    iniciar();
  }).catch(() => { $("calles").innerHTML = `<li>${t().cargaError}</li>`; });

function iniciar() {
  $("hora").oninput = () => { h = +$("hora").value; actualizar(); };
  document.querySelectorAll(".accion").forEach(b => b.onclick = () => abrirPestana(b.getAttribute("aria-controls")));
  $("q").addEventListener("input", () => miCalle(true));
  const nombres = [...new Set(TRAMOS.features.map(f => f.properties.base))].sort((a, b) => a.localeCompare(b, "es"));
  $("lista-calles").innerHTML = nombres.map(n => `<option value="${n}">`).join("");
  $("b-mapa").onclick = () => { eligiendo = true; mapa.getCanvas().style.cursor = "crosshair"; $("salida-txt").textContent = t().tocaAhora;
    if (movil()) $("mapa").scrollIntoView({behavior: "smooth"}); };
  $("b-gps").onclick = () => navigator.geolocation ? navigator.geolocation.getCurrentPosition(
    p => ponerSalida([p.coords.latitude, p.coords.longitude], "tuUbic"), () => $("salida-txt").textContent = t().gpsError) :
    ($("salida-txt").textContent = t().gpsNo);
  $("b-ruta").onclick = hacerRuta;
  traducirApp();
}

function abrirPestana(id) {
  document.querySelectorAll(".accion").forEach(x => x.setAttribute("aria-selected", x.getAttribute("aria-controls") === id));
  document.querySelectorAll(".vista").forEach(v => v.hidden = v.id !== id);
}

// textos que dependen del idioma (al iniciar y al cambiar de idioma)
function traducirApp() {
  const T_ = t();
  document.querySelectorAll("[data-t]").forEach(el => { const v = T_[el.dataset.t]; if (typeof v === "string") el.textContent = v; });
  document.querySelectorAll("[data-tp]").forEach(el => { el.placeholder = T_[el.dataset.tp]; });
  document.querySelectorAll(".accion").forEach((b, k) => b.querySelector("span").textContent = T_.tabs[k]);
  $("dias").innerHTML = DIAS_N.map((d, k) => `<button type="button" class="dia" data-d="${d}" aria-pressed="${d === dia}"><span>${T_.diasCorto[k]}</span><b>${d}</b><span>${T_.diasActo[k]}</span></button>`).join("");
  $("momentos").innerHTML = MOM_H.map((hh, k) => `<button type="button" class="mom" data-h="${hh}" aria-pressed="${hh === h}">${T_.momentos[k]}</button>`).join("");
  document.querySelectorAll(".dia").forEach(b => b.onclick = () => { dia = +b.dataset.d; actualizar(); });
  document.querySelectorAll(".mom").forEach(b => b.onclick = () => { h = +b.dataset.h; actualizar(); });
  const ops = (id, txts, clave) => {
    $(id).innerHTML = txts.map((tx, k) => { const v = id === "op-seccion" ? ["E", "E1", "ALL"][k] : ["3", "5", "8"][k];
      return `<button type="button" class="op" data-v="${v}" aria-pressed="${String(ruta[clave]) === v}">${tx}</button>`; }).join("");
    $(id).querySelectorAll(".op").forEach(b => b.onclick = () => { $(id).querySelectorAll(".op").forEach(x => x.setAttribute("aria-pressed", x === b)); ruta[clave] = b.dataset.v; });
  };
  ops("op-seccion", T_.secOps, "sec"); ops("op-n", T_.nOps, "n");
  $("salida-txt").textContent = salida ? T_.salesDesde(T_[salidaTxt]) : T_.eligeSalida;
  $("resultado-ruta").innerHTML = "";
  ponerLeyenda();
  if (TRAMOS) actualizar();
}

function pintarMapa() {
  if (!listo || !TRAMOS) return;
  mapa.getSource("tramos").setData({type: "FeatureCollection", features: TRAMOS.features.map(f => {
    const p = prob(f.properties.id); return {type: "Feature", geometry: f.geometry, properties: {id: f.properties.id, nombre: f.properties.nombre, base: f.properties.base, p, nivel: nivel(p) || "no"}};
  })});
}

function zonas() {
  const z = {};
  TRAMOS.features.forEach(f => { const n = f.properties.zona; if (n !== "Resto de la ciudad") (z[n] = z[n] || []).push(prob(f.properties.id)); });
  return Object.entries(z).map(([n, v]) => [n, Math.round(v.reduce((a, b) => a + b, 0) / v.length)]).sort((a, b) => b[1] - a[1]);
}

function actualizar() {
  const T_ = t();
  document.querySelectorAll(".dia").forEach(b => b.setAttribute("aria-pressed", +b.dataset.d === dia));
  document.querySelectorAll(".mom").forEach(b => b.setAttribute("aria-pressed", +b.dataset.h === h));
  $("hora").value = h; $("hora-txt").textContent = hhmm(h);

  const n = TRAMOS.features.filter(f => prob(f.properties.id) >= CORTADA).length;
  const a = actoDe(dia, h);
  $("acto").textContent = `${nombreDia(dia)} ${T_.aLas} ${hhmm(h)}${a ? " · " + a : ""}`;
  $("n").textContent = n;
  const Z = zonas(), dificil = Z.filter(x => x[1] >= 50).map(x => x[0]).slice(0, 2).join(T_.y), facil = Z.filter(x => x[1] < 15).map(x => x[0]).slice(0, 2).join(T_.y);
  $("frase").textContent = n >= 40 ? T_.fraseMucho(dificil) : n >= 15 ? T_.fraseMedio(dificil, facil) : T_.frasePoco;

  $("zonas").innerHTML = Z.map(([nm, v]) => {
    const [c, k] = v >= 50 ? ["#E0301E", 0] : v >= 20 ? ["#F08A00", 1] : ["#1F9D6B", 2];
    return `<div class="zona"><span class="sem" style="background:${c}"></span><div><b>${nm}</b><span>${T_.estadoZona[k]}</span></div></div>`;
  }).join("");

  const lista = TRAMOS.features.map(f => ({f, p: prob(f.properties.id)})).filter(x => x.p >= PUEDE).sort((x, y) => y.p - x.p).slice(0, 30);
  $("calles").innerHTML = lista.length ? lista.map(({f, p}) => `<li data-id="${f.properties.id}" tabindex="0">
      <span class="etiqueta ${nivel(p)}">${nivel(p) === "cortada" ? T_.cortada : T_.puede}</span>
      <span><span class="n">${f.properties.nombre}</span><span class="z">${f.properties.zona}</span></span></li>`).join("")
    : `<li class="vacio">${T_.sinCortes}</li>`;
  $("calles").querySelectorAll("li[data-id]").forEach(li => { const go = () => enfocar(li.dataset.id, true); li.onclick = go; li.onkeydown = e => { if (e.key === "Enter") go(); }; });

  pintarMapa();
  miCalle(false);
}

function encuadre(coords, max = 17) {
  const b = coords.reduce((bb, c) => bb.extend(c), new maplibregl.LngLatBounds(coords[0], coords[0]));
  mapa.fitBounds(b, {padding: 60, maxZoom: max, pitch: es3D ? 50 : 0, duration: 900});
}

function enfocar(id, desplazar) {
  const f = TRAMOS.features.find(x => x.properties.id === id); if (!f || !listo) return;
  mapa.getSource("foco").setData({type: "FeatureCollection", features: [{type: "Feature", geometry: f.geometry, properties: {}}]});
  encuadre(f.geometry.coordinates);
  if (desplazar && movil()) $("mapa").scrollIntoView({behavior: "smooth"});
}

function miCalle(mover) {
  const T_ = t(), q = ($("q").value || "").trim().toLowerCase(), out = $("respuesta");
  if (q.length < 3) { out.innerHTML = ""; return; }
  const tramos = TRAMOS.features.filter(f => f.properties.nombre.toLowerCase().includes(q));
  if (!tramos.length) { out.innerHTML = `<div class="respuesta quiza"><h3>${T_.sinDatos[0]}</h3><p>${T_.sinDatos[1]}</p></div>`; return; }
  const i = idx(), max = Math.max(...tramos.map(f => prob(f.properties.id, i))), nv = nivel(max);
  const [cls, r] = nv === "cortada" ? ["si", T_.resSi] : nv === "puede" ? ["quiza", T_.resQuiza] : ["no", T_.resNo];
  const horas = [...Array(24).keys()].map(hh => Math.max(...tramos.map(f => prob(f.properties.id, (dia - 15) * 24 + hh))));
  const libres = horas.filter(p => p < PUEDE).length;
  out.innerHTML = `<div class="respuesta ${cls}"><h3>${r[0]}</h3><p>${tramos[0].properties.base} · ${nombreDia(dia)} ${T_.aLas} ${hhmm(h)}. ${r[1]}</p></div>
    <p class="todo-dia">${T_.todoDia(nombreDia(dia))}</p>
    <div class="pista-dia" aria-hidden="true">${horas.map((p, hh) => `<i class="${nivel(p) === "cortada" ? "c" : nivel(p) === "puede" ? "p" : ""}${hh === h ? " ahora" : ""}" title="${hhmm(hh)}"></i>`).join("")}</div>
    <div class="pista-leyenda"><span>0 h</span><span>6 h</span><span>12 h</span><span>18 h</span><span>23 h</span></div>
    <p class="nota">${libres === 24 ? T_.abiertaTodo : libres === 0 ? T_.cortadaTodo : T_.pistaLeyenda}</p>`;
  if (mover) enfocar(tramos.slice().sort((a, b) => prob(b.properties.id, i) - prob(a.properties.id, i))[0].properties.id, false);
}

function marcador(html, ll) {
  const el = document.createElement("div"); el.innerHTML = html;
  return new maplibregl.Marker({element: el.firstElementChild}).setLngLat([ll[1], ll[0]]).addTo(mapa);
}

function ponerSalida(ll, clave) {
  eligiendo = false; mapa.getCanvas().style.cursor = ""; salida = ll; salidaTxt = clave;
  if (marcaSalida) marcaSalida.remove();
  marcaSalida = marcador('<div class="pin-salida"></div>', ll);
  $("salida-txt").textContent = t().salesDesde(t()[clave]);
  $("b-ruta").disabled = false;
}

function presion(ll, i) { let m = 0; for (const f of TRAMOS.features) if (dist(ll, f.properties.medio) < 350) m = Math.max(m, prob(f.properties.id, i)); return m; }

async function hacerRuta() {
  if (!salida) return;
  const T_ = t(), out = $("resultado-ruta");
  out.innerHTML = `<p class="nota">${T_.calculando}</p>`;
  const sec = ruta.sec, n = +ruta.n;
  const cand = FALLAS.features.filter(f => sec === "ALL" || (sec === "E" ? f.properties.seccion === "E" : ["E", "1A", "1B"].includes(f.properties.seccion)))
    .map(f => ({f, ll: [f.geometry.coordinates[1], f.geometry.coordinates[0]]})).filter(c => dist(salida, c.ll) < 4000);
  if (!cand.length) { out.innerHTML = `<p class="nota">${T_.sinFallas}</p>`; return; }
  const VEL = 75, PARADA = 12, i0 = idx();
  let pos = salida, tt = 0;
  const paradas = [];
  while (paradas.length < Math.min(n, cand.length)) {
    let mejor = null;
    for (const c of cand) {
      if (paradas.includes(c)) continue;
      const d = dist(pos, c.ll) * 1.3, ll = tt + d / VEL, pr = presion(c.ll, Math.min(PRED.horas - 1, i0 + Math.floor(ll / 60)));
      const coste = d * (1 + 2.5 * pr / 100);
      if (!mejor || coste < mejor.coste) mejor = {c, coste, d, ll, pr};
    }
    Object.assign(mejor.c, {llegada: mejor.ll, pr: mejor.pr, d: mejor.d});
    paradas.push(mejor.c); pos = mejor.c.ll; tt = mejor.ll + PARADA;
  }
  const pts = [salida, ...paradas.map(p => p.ll)];
  let linea = null, metros = paradas.reduce((a, p) => a + p.d, 0);
  try {
    const r = await fetch(`https://routing.openstreetmap.de/routed-foot/route/v1/driving/${pts.map(p => `${p[1].toFixed(5)},${p[0].toFixed(5)}`).join(";")}?overview=full&geometries=geojson`);
    const j = await r.json(); if (j.code === "Ok") { linea = j.routes[0].geometry.coordinates; metros = j.routes[0].distance; }
  } catch (e) { /* sin servidor de rutas: línea recta */ }
  const recta = !linea; if (recta) linea = pts.map(p => [p[1], p[0]]);
  mapa.getSource("ruta").setData({type: "Feature", geometry: {type: "LineString", coordinates: linea}, properties: {}});
  mapa.setPaintProperty("ruta", "line-dasharray", recta ? [2, 2] : null);
  marcasRuta.forEach(m => m.remove());
  marcasRuta = paradas.map((p, k) => marcador(`<div class="pin-num">${k + 1}</div>`, p.ll)
    .setPopup(new maplibregl.Popup({offset: 14}).setHTML(`<h3>${p.f.properties.nombre}</h3>${T_.fallaDe} ${SECCION(p.f.properties.seccion)}`)));
  encuadre(linea, 16);
  const t0 = new Date(INICIO.getTime() + i0 * 3600e3);
  const hm = m => { const d = new Date(t0.getTime() + m * 60e3); return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`; };
  const min = Math.round(metros / VEL + PARADA * paradas.length);
  const dur = `${Math.floor(min / 60) ? Math.floor(min / 60) + " h " : ""}${min % 60} min`;
  out.innerHTML = `<div class="total-ruta">${T_.total((metros / 1000).toFixed(1), dur, PARADA)}</div>
    <ol class="itinerario">${paradas.map((p, k) => `<li><span class="num">${k + 1}</span><div><b>${p.f.properties.nombre}</b><span>${T_.llegas} ${hm(p.llegada)} · ${SECCION(p.f.properties.seccion)} · ${T_.gente[p.pr >= 60 ? 0 : p.pr >= 30 ? 1 : 2]}</span></div></li>`).join("")}</ol>
    ${recta ? `<p class="nota">${T_.recta}</p>` : ""}<p class="nota">${T_.notaRuta}</p>`;
  if (movil()) $("mapa").scrollIntoView({behavior: "smooth"});
}
