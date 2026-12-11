// FallesFlow · portada animada: escenas de Fallas, silueta de València en capas, partículas y parallax
"use strict";
(() => {
  const ESCENAS = ["bienvenida", "mascleta", "ofrenda", "nit", "crema"];
  const hero = document.getElementById("hero");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let escena = 0, auto = true, visible = true, temporizador = null;

  // ---------- silueta de València (SVG generado)
  const almenas = (x0, x1, y, w = 14, g = 10, hgt = 14) => { let s = ""; for (let x = x0; x < x1 - w / 2; x += w + g) s += `<rect x="${x}" y="${y - hgt}" width="${w}" height="${hgt}"/>`; return s; };
  const palmera = (x, y, hgt, inc = 1) => `
    <path d="M${x} ${y} q${8 * inc} ${-hgt / 2} ${-4 * inc} ${-hgt}" stroke-width="7" fill="none"/>
    <g transform="translate(${x - 4 * inc} ${y - hgt})">${[-160, -120, -70, -30, 10, 50].map(a => `<path d="M0 0 q${Math.cos(a * Math.PI / 180) * 30} ${Math.sin(a * Math.PI / 180) * 30 - 12} ${Math.cos(a * Math.PI / 180) * 62} ${Math.sin(a * Math.PI / 180) * 62 + 14}" stroke-width="6" fill="none"/>`).join("")}</g>`;
  const lejos = `<svg viewBox="0 0 1600 600" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
    <g class="sil">
      <rect x="0" y="470" width="1600" height="130"/>
      ${[[40, 420, 60], [110, 395, 50], [170, 430, 70], [1180, 400, 60], [1250, 380, 46], [1300, 420, 80], [1390, 390, 55], [1450, 430, 70], [1530, 400, 60]].map(([x, y, w]) => `<rect x="${x}" y="${y}" width="${w}" height="${600 - y}"/>`).join("")}
      <path d="M250 520 Q300 330 470 300 Q575 290 610 380 L610 520 Z"/>
      <path d="M240 455 Q400 230 660 260" stroke-width="10" fill="none"/>
      <path d="M640 520 Q740 430 840 520 Z"/>
      ${Array.from({length: 14}, (_, k) => `<path d="M${880 + k * 20} 520 L${890 + k * 20} ${430 - Math.sin(k / 13 * Math.PI) * 50} L${900 + k * 20} 520 Z"/>`).join("")}
    </g></svg>`;
  const medio = `<svg viewBox="0 0 1600 600" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
    <g class="sil">
      <rect x="0" y="520" width="1600" height="80"/>
      <!-- Torres de Serranos -->
      <rect x="300" y="300" width="90" height="300"/><rect x="500" y="300" width="90" height="300"/>
      <path d="M390 360 H500 V600 H470 V470 Q445 430 420 470 V600 H390 Z"/>
      ${almenas(300, 390, 300)}${almenas(500, 590, 300)}${almenas(390, 500, 360, 12, 9, 12)}
      <rect x="318" y="240" width="54" height="60"/><rect x="518" y="240" width="54" height="60"/>
      ${almenas(318, 372, 240, 10, 8, 12)}${almenas(518, 572, 240, 10, 8, 12)}
      <!-- tejados y cúpula de la Basílica -->
      <rect x="640" y="440" width="140" height="160"/><rect x="790" y="470" width="120" height="130"/>
      <path d="M800 470 Q850 380 900 470 Z"/><rect x="842" y="360" width="16" height="30"/><circle cx="850" cy="356" r="8"/>
      <!-- Micalet -->
      <path d="M1000 600 V230 H1070 V600 Z"/>
      <path d="M992 230 H1078 V214 H992 Z"/>
      <path d="M1008 214 V170 H1062 V214 Z"/><path d="M1016 170 L1035 128 L1054 170 Z"/>
      <rect x="1031" y="110" width="8" height="20"/>
      <rect x="1080" y="460" width="160" height="140"/><rect x="1250" y="490" width="120" height="110"/>
      <g stroke="currentColor" class="sil-trazo">${palmera(210, 560, 190, -1)}${palmera(640, 540, 150)}${palmera(1390, 560, 210)}</g>
    </g></svg>`;
  // monumento fallero en primer plano: base escalonada, ninot principal y ninots pequeños
  const cerca = `<svg viewBox="0 0 1600 600" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
    <g class="sil sil-cerca">
      <path d="M1040 600 L1080 540 H1520 L1560 600 Z"/>
      <path d="M1110 545 L1140 500 H1460 L1490 545 Z"/>
      <!-- ninot principal: fallera con peineta, abanico y falda de volantes -->
      <path d="M1220 540 Q1225 420 1260 380 L1340 380 Q1375 420 1380 540 Z"/>
      <path d="M1236 470 Q1300 455 1364 470 L1372 500 Q1300 486 1228 500 Z" class="sil-luz"/>
      <path d="M1270 380 Q1265 330 1278 310 L1322 310 Q1335 330 1330 380 Z"/>
      <ellipse cx="1300" cy="270" rx="38" ry="44"/>
      <path d="M1262 250 Q1300 196 1338 250 Q1300 232 1262 250 Z"/>
      <path d="M1276 214 L1300 150 L1324 214 Z"/>
      <circle cx="1266" cy="262" r="15"/><circle cx="1334" cy="262" r="15"/>
      <path d="M1330 330 Q1380 320 1404 288" stroke-width="16" fill="none" stroke-linecap="round"/>
      <path d="M1404 288 L1372 244 A54 54 0 0 1 1448 262 Z"/>
      <path d="M1270 330 Q1235 360 1232 400" stroke-width="16" fill="none" stroke-linecap="round"/>
      <!-- ninots pequeños -->
      <circle cx="1160" cy="455" r="24"/><ellipse cx="1160" cy="495" rx="26" ry="22"/>
      <circle cx="1450" cy="462" r="22"/><ellipse cx="1450" cy="498" rx="24" ry="20"/>
      
    </g></svg>`;
  hero.querySelector(".capa-lejos").innerHTML = lejos;
  hero.querySelector(".capa-medio").innerHTML = medio;
  hero.querySelector(".capa-cerca").innerHTML = cerca;

  // ---------- iconos de las escenas (círculos de la derecha)
  const ICON = {
    bienvenida: `<path d="M8 30h32M12 30V18l12-8 12 8v12M20 30v-7h8v7"/><circle cx="24" cy="10" r="2"/>`,
    mascleta: `<circle cx="17" cy="26" r="7"/><circle cx="29" cy="22" r="9"/><circle cx="24" cy="31" r="6"/><path d="M10 12l3 3M24 6v4M36 10l-3 3"/>`,
    ofrenda: `<circle cx="24" cy="20" r="5"/><circle cx="17" cy="16" r="4"/><circle cx="31" cy="16" r="4"/><circle cx="18" cy="25" r="4"/><circle cx="30" cy="25" r="4"/><path d="M24 26v14M24 34l-6-4"/>`,
    nit: `<path d="M24 24l0-14M24 24l10-10M24 24l14 0M24 24l10 10M24 24l0 14M24 24l-10 10M24 24l-14 0M24 24l-10-10"/><circle cx="24" cy="24" r="3"/>`,
    crema: `<path d="M24 40c-8 0-12-6-10-13 2-6 7-8 6-15 6 4 9 9 8 14 2-2 3-4 3-7 4 4 5 9 4 13-1 5-5 8-11 8z"/>`
  };
  const cont = document.getElementById("escenas");
  cont.innerHTML = ESCENAS.map((e, k) => `<button type="button" class="esc" data-k="${k}" aria-label="${e}"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">${ICON[e]}</svg></button>`).join("");
  cont.querySelectorAll(".esc").forEach(b => b.addEventListener("click", () => { auto = false; ponerEscena(+b.dataset.k); }));

  // ---------- textos
  function textos() {
    const T_ = t(), [tit, sub] = T_.escenas[ESCENAS[escena]];
    const h1 = document.getElementById("hero-titulo");
    h1.setAttribute("aria-label", tit);
    h1.innerHTML = tit.split(" ").map((w, i) => `<span class="pal" style="--i:${i}" aria-hidden="true">${w}</span>`).join(" ");
    document.getElementById("hero-sub").textContent = sub;
    document.getElementById("lema").textContent = T_.lema;
    document.getElementById("cta-calles").textContent = T_.ctaCalles;
    document.getElementById("cta-ruta").textContent = T_.ctaRuta;
    document.getElementById("bajar-txt").textContent = T_.bajar;
    cont.querySelectorAll(".esc").forEach((b, k) => b.setAttribute("aria-label", T_.escenas[ESCENAS[k]][0]));
  }
  function ponerEscena(k) {
    escena = (k + ESCENAS.length) % ESCENAS.length;
    hero.dataset.escena = ESCENAS[escena];
    cont.querySelectorAll(".esc").forEach((b, i) => b.setAttribute("aria-pressed", i === escena));
    textos();
    reiniciarAuto();
  }
  function reiniciarAuto() {
    clearTimeout(temporizador);
    if (auto && !reduce) temporizador = setTimeout(() => { if (visible) ponerEscena(escena + 1); else reiniciarAuto(); }, 7000);
  }

  // ---------- idioma
  const sel = document.getElementById("idioma");
  sel.innerHTML = Object.entries(IDIOMAS).map(([k, v]) => `<option value="${k}" ${k === LANG ? "selected" : ""}>${v}</option>`).join("");
  document.documentElement.lang = LANG === "va" ? "ca" : LANG;
  sel.addEventListener("change", () => {
    guardarIdioma(sel.value);
    document.documentElement.lang = LANG === "va" ? "ca" : LANG;
    textos();
    if (typeof traducirApp === "function") traducirApp();
  });

  // ---------- botones
  document.getElementById("cta-calles").onclick = () => { abrirPestana("v-calles"); document.getElementById("app").scrollIntoView({behavior: reduce ? "auto" : "smooth"}); };
  document.getElementById("cta-ruta").onclick = () => { abrirPestana("v-ruta"); document.getElementById("app").scrollIntoView({behavior: reduce ? "auto" : "smooth"}); };

  // ---------- parallax (ratón) y "vuelo" hacia la ciudad (scroll)
  if (!reduce) {
    hero.addEventListener("pointermove", e => {
      const r = hero.getBoundingClientRect();
      hero.style.setProperty("--mx", ((e.clientX - r.left) / r.width - .5).toFixed(3));
      hero.style.setProperty("--my", ((e.clientY - r.top) / r.height - .5).toFixed(3));
    });
    const alScroll = () => hero.style.setProperty("--s", Math.min(1, Math.max(0, window.scrollY / hero.offsetHeight)).toFixed(3));
    window.addEventListener("scroll", alScroll, {passive: true}); alScroll();
  }

  // ---------- partículas
  const cv = document.getElementById("particulas"), cx = cv.getContext("2d");
  let W = 0, H = 0, P = [], ultimo = 0;
  const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
  function medir() { W = hero.clientWidth; H = hero.clientHeight; cv.width = W * dpr; cv.height = H * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0); }
  window.addEventListener("resize", medir); medir();
  const rnd = (a, b) => a + Math.random() * (b - a);
  const COLS_FUEGO = ["#FFD166", "#FF7A45", "#F2E8FF", "#7FD1FF", "#FF5C8A", "#B8F28C"];

  function emitir(dt) {
    const e = ESCENAS[escena], k = dt / 16;
    if (e === "bienvenida" && Math.random() < .25 * k) P.push({t: "brasa", x: rnd(0, W), y: H + 10, vx: rnd(-.2, .2), vy: rnd(-1.1, -.5), r: rnd(1, 2.4), v: 1, c: "#FFB067"});
    if (e === "mascleta") {
      if (Math.random() < .5 * k) P.push({t: "humo", x: rnd(W * .2, W * .8), y: rnd(H * .55, H * .85), vx: rnd(-.25, .25), vy: rnd(-.5, -.15), r: rnd(30, 70), v: 1});
      if (Math.random() < .12 * k) P.push({t: "flash", x: rnd(W * .25, W * .75), y: rnd(H * .5, H * .8), r: rnd(20, 60), v: 1});
    }
    if (e === "ofrenda" && Math.random() < .9 * k) P.push({t: "petalo", x: rnd(-50, W), y: -20, vx: rnd(.2, .9), vy: rnd(.8, 1.8), r: rnd(4, 8), a: rnd(0, 6.28), va: rnd(-.06, .06), v: 1, c: Math.random() < .55 ? "#E3264B" : "#FFF4F2"});
    if (e === "nit" && Math.random() < .05 * k) P.push({t: "cohete", x: rnd(W * .15, W * .85), y: H, vx: rnd(-.6, .6), vy: rnd(-9.5, -7), v: 1, c: COLS_FUEGO[Math.floor(rnd(0, COLS_FUEGO.length))], fin: rnd(H * .12, H * .42)});
    if (e === "crema") {
      for (let i = 0; i < 4 * k; i++) P.push({t: "llama", x: rnd(W * .62, W * .95), y: H - rnd(0, H * .08), vx: rnd(-.6, .6), vy: rnd(-3.2, -1.4), r: rnd(6, 18), v: 1});
      if (Math.random() < .5 * k) P.push({t: "brasa", x: rnd(W * .6, W * .97), y: H * .75, vx: rnd(-.8, .8), vy: rnd(-2.5, -1), r: rnd(1, 2.6), v: 1, c: "#FFC16B"});
    }
  }
  function dibujar(ts) {
    const dt = Math.min(50, ts - (ultimo || ts)); ultimo = ts;
    if (visible) {
      cx.clearRect(0, 0, W, H);
      emitir(dt);
      if (P.length > 700) P.splice(0, P.length - 700);
      const k = dt / 16, nuevos = [];
      for (const p of P) {
        if (p.t === "brasa") { p.x += p.vx * k + Math.sin(p.y / 40) * .3; p.y += p.vy * k; p.v -= .004 * k;
          cx.globalAlpha = Math.max(0, p.v); cx.fillStyle = p.c; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.28); cx.fill(); }
        else if (p.t === "humo") { p.x += p.vx * k; p.y += p.vy * k; p.r += .35 * k; p.v -= .006 * k;
          const g = cx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r); g.addColorStop(0, "rgba(235,232,228,.55)"); g.addColorStop(1, "rgba(235,232,228,0)");
          cx.globalAlpha = Math.max(0, p.v); cx.fillStyle = g; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.28); cx.fill(); }
        else if (p.t === "flash") { p.v -= .09 * k;
          const g = cx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r); g.addColorStop(0, "rgba(255,250,220,1)"); g.addColorStop(1, "rgba(255,200,120,0)");
          cx.globalAlpha = Math.max(0, p.v); cx.fillStyle = g; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.28); cx.fill(); }
        else if (p.t === "petalo") { p.x += (p.vx + Math.sin(p.y / 50) * .6) * k; p.y += p.vy * k; p.a += p.va * k; if (p.y > H + 20) p.v = 0;
          cx.globalAlpha = .95; cx.fillStyle = p.c; cx.save(); cx.translate(p.x, p.y); cx.rotate(p.a); cx.beginPath(); cx.ellipse(0, 0, p.r, p.r * .55, 0, 0, 6.28); cx.fill(); cx.restore(); }
        else if (p.t === "cohete") { p.x += p.vx * k; p.y += p.vy * k; p.vy += .09 * k;
          cx.globalAlpha = 1; cx.fillStyle = "#FFE7B0"; cx.fillRect(p.x - 1, p.y, 2, 8);
          if (p.y <= p.fin || p.vy >= -1) { p.v = 0; const n = Math.floor(rnd(50, 90));
            for (let i = 0; i < n; i++) { const a = i / n * 6.28, s = rnd(1.5, 4.2); nuevos.push({t: "chispa", x: p.x, y: p.y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, v: 1, c: p.c}); } } }
        else if (p.t === "chispa") { p.x += p.vx * k; p.y += p.vy * k; p.vx *= .985; p.vy = p.vy * .985 + .045 * k; p.v -= .011 * k;
          cx.globalAlpha = Math.max(0, p.v); cx.fillStyle = p.c; cx.beginPath(); cx.arc(p.x, p.y, 1.8, 0, 6.28); cx.fill(); }
        else if (p.t === "llama") { p.x += p.vx * k; p.y += p.vy * k; p.r *= .985; p.v -= .014 * k;
          const g = cx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 2); g.addColorStop(0, "rgba(255,230,140,.9)"); g.addColorStop(.4, "rgba(255,120,40,.6)"); g.addColorStop(1, "rgba(200,30,10,0)");
          cx.globalAlpha = Math.max(0, p.v); cx.fillStyle = g; cx.beginPath(); cx.arc(p.x, p.y, p.r * 2, 0, 6.28); cx.fill(); }
        if (p.v > 0 && p.y > -80 && p.x > -100 && p.x < W + 100) nuevos.push(p);
      }
      P = nuevos; cx.globalAlpha = 1;
    }
    requestAnimationFrame(dibujar);
  }
  new IntersectionObserver(es => { visible = es[0].isIntersecting; }, {threshold: .05}).observe(hero);
  if (!reduce) requestAnimationFrame(dibujar);

  ponerEscena(0);
})();
