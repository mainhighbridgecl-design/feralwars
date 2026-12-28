/* Feral Wars · página principal: menú, filtros de razas, macho/hembra,
   ficha de cada raza, mapa del juego con zoom y visor de capturas. Sin librerías. */
(function () {
  "use strict";

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  function foto(raza, sexo) {
    return "/img/razas/" + raza + (sexo === "hembra" ? "_hembra" : "") + ".webp?v=3";
  }

  /* ---------------- menú del celular ---------------- */
  var boton = $("#hamburguesa");
  var menu = $("#menu");
  if (boton && menu) {
    boton.addEventListener("click", function () {
      var abierto = menu.classList.toggle("abierto");
      boton.setAttribute("aria-expanded", abierto ? "true" : "false");
    });
    $$("a", menu).forEach(function (a) {
      a.addEventListener("click", function () {
        menu.classList.remove("abierto");
        boton.setAttribute("aria-expanded", "false");
      });
    });
  }

  /* ---------------- filtro de razas ---------------- */
  function filtrar(cual) {
    $$(".filtro").forEach(function (b) {
      var si = b.getAttribute("data-filtro") === cual;
      b.classList.toggle("activo", si);
      b.setAttribute("aria-pressed", si ? "true" : "false");
    });
    $$(".raza").forEach(function (r) {
      r.hidden = !(cual === "todas" || r.getAttribute("data-bando") === cual);
    });
  }
  $$(".filtro").forEach(function (b) {
    b.addEventListener("click", function () { filtrar(b.getAttribute("data-filtro")); });
  });

  /* Las tarjetas de bando filtran y bajan a las razas */
  $$("[data-ir-bando]").forEach(function (b) {
    b.addEventListener("click", function () {
      filtrar(b.getAttribute("data-ir-bando"));
      var destino = $("#razas");
      if (destino) destino.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });

  /* ---------------- macho / hembra ---------------- */
  function marcarSexo(grupo, sexo) {
    $$(".sexo-b", grupo).forEach(function (b) {
      var si = b.getAttribute("data-sexo") === sexo;
      b.classList.toggle("activo", si);
      b.setAttribute("aria-pressed", si ? "true" : "false");
    });
  }
  $$(".raza").forEach(function (tarjeta) {
    var raza = tarjeta.getAttribute("data-raza");
    var img = $(".raza-foto img", tarjeta);
    var nombre = $(".raza-nombre", tarjeta).textContent;
    $$(".sexo-b", tarjeta).forEach(function (b) {
      b.addEventListener("click", function () {
        var sexo = b.getAttribute("data-sexo");
        tarjeta.setAttribute("data-sexo", sexo);
        marcarSexo(tarjeta, sexo);
        img.src = foto(raza, sexo);
        img.alt = nombre;
      });
    });
  });

  /* ---------------- ficha de la raza ---------------- */
  var ficha = $("#ficha");
  var datos = null;
  var actual = null;

  function cargarDatos() {
    if (datos) return Promise.resolve(datos);
    return fetch("/datos/razas.json?v=5").then(function (r) {
      if (!r.ok) throw new Error("sin datos");
      return r.json();
    }).then(function (d) { datos = d; return d; });
  }

  function el(tag, clase, texto) {
    var n = document.createElement(tag);
    if (clase) n.className = clase;
    if (texto != null) n.textContent = texto;
    return n;
  }

  var ETIQUETA = { activa: "Activa", pasiva: "Pasiva", definitiva: "Definitiva" };

  function pintarFicha(raza, sexo) {
    var d = datos[raza];
    if (!d) return;
    actual = raza;
    var img = $("#ficha-img");
    img.src = foto(raza, sexo);
    img.alt = d.nombre;
    var bando = $("#ficha-bando");
    bando.textContent = d.bando === "gatos" ? "Bando gatos" : "Bando perros";
    bando.className = "ficha-bando " + d.bando;
    $("#ficha-nombre").textContent = d.nombre;
    $("#ficha-clase").textContent = (d.clases || [d.clase]).join(" · ");
    marcarSexo(ficha, sexo);

    var pas = $("#ficha-pasiva");
    pas.textContent = "";
    if (d.pasiva) {
      pas.appendChild(el("b", null, "Pasiva de raza: " + d.pasiva.nombre + ". "));
      pas.appendChild(document.createTextNode(d.pasiva.texto || ""));
    }
    if (d.pasiva_clase) {                        // la fija de su clase, aparte de la de raza
      pas.appendChild(el("br"));
      pas.appendChild(el("b", null, "Pasiva de " + d.clase + ": " + d.pasiva_clase.nombre + ". "));
      pas.appendChild(document.createTextNode(d.pasiva_clase.texto || ""));
    }

    pas.appendChild(el("br"));
    pas.appendChild(document.createTextNode("Parte como " + d.clase + ", con las habilidades de abajo. En el nivel 10 elige su clase para siempre."));

    var ramas = $("#ficha-ramas");
    ramas.textContent = "";
    (d.ramas || []).forEach(function (rama) {
      var caja = el("section", "rama");
      caja.appendChild(el("h3", null, rama.nombre));
      var ul = el("ul");
      (rama.habilidades || []).forEach(function (h) {
        var li = el("li");
        li.appendChild(el("b", null, h.nombre));
        li.appendChild(el("span", "hab-tag " + h.tipo, ETIQUETA[h.tipo] || h.tipo));
        li.appendChild(el("span", "hab-nv", "nv " + h.nivel));
        li.appendChild(el("p", null, h.texto));
        ul.appendChild(li);
      });
      caja.appendChild(ul);
      ramas.appendChild(caja);
    });
  }

  /* modelo 3D de la raza en la ficha (visor3d.js, con three.js: se baja solo al abrir una ficha) */
  var visorP = null;
  var escena = $("#ficha-escena");
  function hayWebGL() {
    try {
      var c = document.createElement("canvas");
      return !!(window.WebGL2RenderingContext && c.getContext("webgl2"));
    } catch (e) { return false; }
  }
  function visor3d() {
    if (!visorP) {
      visorP = import("/visor3d.js?v=6").then(function (m) {
        return m.montar(escena, {
          alCambiar: function (caminando) {
            var b = $('[data-accion="caminar"]', escena);
            if (b) b.setAttribute("aria-pressed", caminando ? "true" : "false");
          }
        });
      });
    }
    return visorP;
  }
  var sinRopa = false;
  var razaVisor = null;
  function marcarRopa() {
    $$("[data-ropa]", escena).forEach(function (b) {
      b.setAttribute("aria-pressed", (b.getAttribute("data-ropa") === "sin") === sinRopa ? "true" : "false");
    });
  }
  function modelo3d(raza, bando) {
    if (!escena || !hayWebGL()) return;
    if (raza !== razaVisor) { sinRopa = false; marcarRopa(); }
    razaVisor = raza;
    escena.classList.add("con-3d");
    visor3d().then(function (v) {
      v.pausar(false);
      v.cargar(raza, bando === "gatos" ? [1.0, 0.72, 0.45] : [0.6, 0.8, 1.0], sinRopa);
    }).catch(function () { escena.classList.remove("con-3d"); });
  }
  if (escena) {
    $$("[data-ropa]", escena).forEach(function (b) {
      b.addEventListener("click", function () {
        sinRopa = b.getAttribute("data-ropa") === "sin";
        marcarRopa();
        if (razaVisor) modelo3d(razaVisor, datos && datos[razaVisor] && datos[razaVisor].bando);
      });
    });
    $$("[data-accion]", escena).forEach(function (b) {
      b.addEventListener("click", function () {
        if (!visorP) return;
        visorP.then(function (v) {
          if (b.getAttribute("data-accion") === "atacar") v.atacar(); else v.caminar();
        });
      });
    });
  }

  function abrirFicha(raza, sexo) {
    if (!ficha) return;
    cargarDatos().then(function () {
      pintarFicha(raza, sexo);
      if (typeof ficha.showModal === "function") ficha.showModal();
      else ficha.setAttribute("open", "");
      ficha.scrollTop = 0;
      modelo3d(raza, datos[raza] && datos[raza].bando);
    }).catch(function () {});
  }

  function cerrarFicha() {
    if (!ficha) return;
    if (typeof ficha.close === "function") ficha.close();
    else ficha.removeAttribute("open");
    if (visorP) visorP.then(function (v) { v.pausar(true); });
  }

  $$(".raza").forEach(function (tarjeta) {
    $(".raza-abrir", tarjeta).addEventListener("click", function () {
      abrirFicha(tarjeta.getAttribute("data-raza"), tarjeta.getAttribute("data-sexo") || "macho");
    });
  });

  if (ficha) {
    $("#ficha-cerrar").addEventListener("click", cerrarFicha);
    ficha.addEventListener("click", function (e) { if (e.target === ficha) cerrarFicha(); });
    ficha.addEventListener("close", function () { if (visorP) visorP.then(function (v) { v.pausar(true); }); });
    $$(".sexo-b", ficha).forEach(function (b) {
      b.addEventListener("click", function () {
        if (actual) pintarFicha(actual, b.getAttribute("data-sexo"));
      });
    });
  }

  /* ---------------- visor de capturas ---------------- */
  var visor = $("#visor");
  var fotos = $$(".galeria .foto");
  var indice = 0;
  var antes = null;

  function mostrar(i) {
    indice = (i + fotos.length) % fotos.length;
    var f = fotos[indice];
    var img = $("#visor-img");
    img.src = f.getAttribute("data-src");
    img.alt = f.getAttribute("data-pie") || "";
    $("#visor-pie").textContent = f.getAttribute("data-pie") || "";
  }
  function abrirVisor(i) {
    antes = document.activeElement;
    mostrar(i);
    visor.hidden = false;
    document.body.classList.add("sin-scroll");
    $("#visor-cerrar").focus();
  }
  function cerrarVisor() {
    visor.hidden = true;
    document.body.classList.remove("sin-scroll");
    if (antes) antes.focus();
  }
  if (visor && fotos.length) {
    fotos.forEach(function (f, i) { f.addEventListener("click", function () { abrirVisor(i); }); });
    $("#visor-cerrar").addEventListener("click", cerrarVisor);
    $("#visor-ant").addEventListener("click", function () { mostrar(indice - 1); });
    $("#visor-sig").addEventListener("click", function () { mostrar(indice + 1); });
    visor.addEventListener("click", function (e) { if (e.target === visor) cerrarVisor(); });
    document.addEventListener("keydown", function (e) {
      if (visor.hidden) return;
      if (e.key === "Escape") cerrarVisor();
      else if (e.key === "ArrowLeft") mostrar(indice - 1);
      else if (e.key === "ArrowRight") mostrar(indice + 1);
    });
    /* deslizar con el dedo en el celular */
    var x0 = null;
    visor.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    visor.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 50) mostrar(indice + (dx < 0 ? 1 : -1));
      x0 = null;
    });
  }
  /* ---------------- ficha de una zona: sus monstruos y dónde salen ----------------
     datos/zonas.json (herramientas/zonas_web.py). El mapita usa la foto chica del mapa del juego. */
  var COLORES = ["#ff6b6b", "#ffd35a", "#6fdc8c", "#5aaaff", "#c792ff", "#ff9f45"];
  var fichaZona = $("#ficha-zona");
  var zonas = null, zonaActual = null, elegido = -1, planoChico = null, mapaDatos = null;

  function cargarZonas() {
    if (zonas) return Promise.resolve(zonas);
    return Promise.all([
      fetch("/datos/zonas.json?v=1").then(function (r) { return r.json(); }),
      fetch("/datos/mapa.json?v=1").then(function (r) { return r.json(); })
    ]).then(function (r) { zonas = r[0].zonas; mapaDatos = r[1]; return zonas; });
  }
  function miles(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "."); }

  function puntosDe(z) {
    var pts = [];
    z.monstruos.forEach(function (m, i) {
      if (elegido >= 0 && elegido !== i) return;
      m.puntos.forEach(function (q) { pts.push([q[0], q[1], COLORES[i % COLORES.length]]); });
    });
    return pts;
  }

  function mapita() {
    var z = zonaActual, canvas = $("#zona-canvas");
    if (!z || !canvas || !mapaDatos) return;
    var r = canvas.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(r.width * dpr); canvas.height = Math.round(r.height * dpr);
    var c = canvas.getContext("2d");
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.fillStyle = "rgb(" + mapaDatos.mar.join(",") + ")";
    c.fillRect(0, 0, r.width, r.height);
    var xs = z.poligono.map(function (q) { return q[0]; }), ys = z.poligono.map(function (q) { return q[1]; });
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    var esc = Math.min(r.width / ((x1 - x0) * 1.25), r.height / ((y1 - y0) * 1.25));
    var cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    function aP(q) { return [r.width / 2 + (q[0] - cx) * esc, r.height / 2 + (q[1] - cy) * esc]; }
    var k = mapaDatos.chico[0] / mapaDatos.ancho;
    if (planoChico && planoChico.complete && planoChico.naturalWidth) {
      var f0 = [cx - r.width / 2 / esc, cy - r.height / 2 / esc];
      c.imageSmoothingQuality = "high";
      c.drawImage(planoChico, f0[0] * k, f0[1] * k, r.width / esc * k, r.height / esc * k, 0, 0, r.width, r.height);
    }
    c.beginPath();
    z.poligono.forEach(function (q, i) { var a = aP(q); if (i) c.lineTo(a[0], a[1]); else c.moveTo(a[0], a[1]); });
    c.closePath();
    c.fillStyle = "rgba(255,211,90,.10)"; c.fill();
    c.setLineDash([7, 5]); c.lineWidth = 2.5; c.strokeStyle = "rgb(236,190,72)"; c.stroke(); c.setLineDash([]);
    var rad = elegido >= 0 ? 5 : 3.5;
    puntosDe(z).forEach(function (q) {
      var a = aP(q);
      c.beginPath(); c.arc(a[0], a[1], rad + 1.5, 0, Math.PI * 2); c.fillStyle = "rgb(15,13,20)"; c.fill();
      c.beginPath(); c.arc(a[0], a[1], rad, 0, Math.PI * 2); c.fillStyle = q[2]; c.fill();
    });
  }

  function tarjetaMonstruo(m, i) {
    var b = el("button", "monstruo");
    b.type = "button";
    var foto = el("div", "monstruo-foto");
    var img = el("img");
    img.src = m.img; img.alt = m.nombre; img.loading = "lazy";
    foto.appendChild(img);
    var punto = el("span", "monstruo-punto");
    punto.style.background = COLORES[i % COLORES.length];
    punto.title = "Color de sus puntos en el mapa";
    foto.appendChild(punto);
    b.appendChild(foto);
    var t = el("div");
    var h = el("h3", "", m.nombre);
    h.appendChild(el("span", "rango " + m.rango.toLowerCase(), m.rango));
    t.appendChild(h);
    t.appendChild(el("p", "monstruo-sub", "Nivel " + m.nivel + " · " + (m.agresivo ? "Te ataca si te acercas" : "Pelea solo si lo atacas") +
      " · vuelve a salir a los " + (m.reaparece >= 60 ? Math.round(m.reaparece / 60) + " min" : m.reaparece + " s")));
    var dl = el("dl", "stats");
    [["Vida", miles(m.vida)], ["Ataque", miles(m.ataque)], ["Exp", miles(m.exp)]].forEach(function (x) {
      var d = el("div");
      d.appendChild(el("dt", "", x[0]));
      d.appendChild(el("dd", "", x[1]));
      dl.appendChild(d);
    });
    t.appendChild(dl);
    var bo = m.botin, p = el("p", "suelta");
    p.innerHTML = "<b>Suelta:</b> " + bo.comunes.join(", ") + (bo.seguro ? ", " : " y a veces ") + bo.raros.join(", ") +
      (bo.montura ? ". Para tu montura: <b>" + bo.montura + "</b>" : "") +
      (bo.carta ? ". Muy rara vez su <b>" + bo.carta.nombre + "</b> (" + bo.carta.texto + ")" : "") + ".";
    t.appendChild(p);
    b.appendChild(t);
    b.addEventListener("click", function () {
      elegido = elegido === i ? -1 : i;
      $$(".monstruo", fichaZona).forEach(function (x, k) { x.classList.toggle("elegido", k === elegido); });
      mapita();
    });
    return b;
  }

  function abrirZona(nombre) {
    cargarZonas().then(function () {
      var z = zonas[nombre];
      if (!z) return;
      zonaActual = z; elegido = -1;
      var isla = $("#zona-isla");
      isla.textContent = z.isla;
      isla.className = "ficha-bando " + (z.bando === "neutral" ? "centro" : z.bando);
      $("#zona-nombre").textContent = z.nombre;
      $("#zona-nivel").textContent = z.nivel + " · " + z.monstruos.length + (z.monstruos.length === 1 ? " monstruo" : " monstruos");
      var lista = $("#zona-monstruos");
      lista.innerHTML = "";
      z.monstruos.forEach(function (m, i) { lista.appendChild(tarjetaMonstruo(m, i)); });
      if (!planoChico) { planoChico = new Image(); planoChico.onload = mapita; planoChico.src = "/img/mapa/plano_chico.webp"; }
      if (fichaZona.showModal) fichaZona.showModal(); else fichaZona.setAttribute("open", "");
      requestAnimationFrame(mapita);
    }).catch(function () {});
  }
  function cerrarZona() { if (fichaZona.close) fichaZona.close(); else fichaZona.removeAttribute("open"); }

  if (fichaZona) {
    $$(".zona-b").forEach(function (b) {
      b.addEventListener("click", function () { abrirZona(b.getAttribute("data-zona")); });
    });
    $("#zona-cerrar").addEventListener("click", cerrarZona);
    fichaZona.addEventListener("click", function (e) { if (e.target === fichaZona) cerrarZona(); });
    window.addEventListener("resize", function () { if (fichaZona.open) mapita(); });
    $("#zona-ver").addEventListener("click", function () {
      var z = zonaActual;
      cerrarZona();
      var cajaMapa = $("#mapa-juego");
      if (!z || !cajaMapa) return;
      cajaMapa.scrollIntoView({ behavior: "smooth", block: "center" });
      setTimeout(function () {
        if (cajaMapa.irAZona) cajaMapa.irAZona({ poligono: z.poligono, puntos: puntosDe(z) });
      }, 400);
    });
  }

  /* ---------------- mapa del juego (con zoom) ----------------
     Las mismas fotos del mapa del juego (tecla M): la foto entera en baldosas de 1024 px,
     una foto chica (1/3) y una mini (1/6) para cuando está alejado. Rueda, pellizco o botones
     para acercar, arrastrar para moverse, como en el juego. */
  var caja = $("#mapa-juego");
  if (caja) iniciarMapa(caja);

  function iniciarMapa(caja) {
    var lienzo = $(".mapa-lienzo", caja);
    var canvas = $("#mapa-canvas", caja);
    var ctx = canvas.getContext("2d");
    var D = null;                       // datos/mapa.json
    var px = 1, pxMin = 0.1, MAX = 4;   // píxeles de pantalla por píxel de la foto
    var centro = [0, 0];                // píxel de la foto al centro de la vista
    var W = 0, H = 0, dpr = 1;
    var mini = null, chico = null;
    var baldosas = {};                  // "i_j" -> Image
    var existen = {};
    var pedido = false, listo = false;
    var CREMA = "rgb(244,232,205)", DORADO = "rgb(236,190,72)", OSCURO = "rgb(15,13,20)";
    var resalte = null;                 // {poligono, puntos: [[x,y,color]]} de la ficha de zona
    var pendiente = null;
    var BANDO = { gatos: "rgb(250,160,60)", perros: "rgb(90,160,240)" };

    function imagen(src) {
      var im = new Image();
      im.decoding = "async";
      im.onload = dibujar;
      im.src = src;
      return im;
    }
    function cargada(im) { return im && im.complete && im.naturalWidth > 0; }

    function arrancar() {
      if (pedido) return;
      pedido = true;
      fetch(caja.getAttribute("data-datos")).then(function (r) { return r.json(); }).then(function (d) {
        D = d;
        d.baldosas.forEach(function (b) { existen[b] = true; });
        mini = imagen("/img/mapa/plano_mini.webp");
        listo = true;
        medir();
        verTodo();
        if (pendiente) { var z = pendiente; pendiente = null; ir(z); }
      }).catch(function () {});
    }

    function medir() {
      var r = lienzo.getBoundingClientRect();
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = Math.max(1, r.width); H = Math.max(1, r.height);
      canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
      if (D) { pxMin = Math.min(W / D.ancho, H / D.alto); px = Math.max(px, pxMin); limitar(); }
      dibujar();
    }

    function verTodo() { px = pxMin; centro = [D.ancho / 2, D.alto / 2]; dibujar(); }

    function limitar() {
      px = Math.min(Math.max(px, pxMin), MAX);
      var mx = W / 2 / px, my = H / 2 / px;
      centro[0] = mx * 2 >= D.ancho ? D.ancho / 2 : Math.min(Math.max(centro[0], mx), D.ancho - mx);
      centro[1] = my * 2 >= D.alto ? D.alto / 2 : Math.min(Math.max(centro[1], my), D.alto - my);
    }
    function aFoto(x, y) { return [centro[0] + (x - W / 2) / px, centro[1] + (y - H / 2) / px]; }
    function aPantalla(p) { return [W / 2 + (p[0] - centro[0]) * px, H / 2 + (p[1] - centro[1]) * px]; }

    function zoom(f, x, y) {
      if (!D) return;
      var antes = aFoto(x, y);
      px = Math.min(Math.max(px * f, pxMin), MAX);
      var despues = aFoto(x, y);
      centro[0] += antes[0] - despues[0];   // lo que está bajo el dedo o el mouse se queda ahí
      centro[1] += antes[1] - despues[1];
      limitar();
      dibujar();
    }

    var cuadro = 0;
    function dibujar() {
      if (cuadro) return;
      cuadro = requestAnimationFrame(function () { cuadro = 0; pintar(); });
    }

    function foto(im, k, f0, f1) {      // dibuja una foto reducida (k = su tamaño / el de la foto entera)
      if (!cargada(im)) return false;
      var a = aPantalla(f0), b = aPantalla(f1);
      ctx.drawImage(im, f0[0] * k, f0[1] * k, (f1[0] - f0[0]) * k, (f1[1] - f0[1]) * k, a[0], a[1], b[0] - a[0], b[1] - a[1]);
      return true;
    }

    function pintar() {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.fillStyle = "rgb(" + (D ? D.mar.join(",") : "63,137,146") + ")";
      ctx.fillRect(0, 0, W, H);
      if (!D) return;
      var f0 = aFoto(0, 0), f1 = aFoto(W, H);
      f0 = [Math.max(0, f0[0]), Math.max(0, f0[1])];
      f1 = [Math.min(D.ancho, f1[0]), Math.min(D.alto, f1[1])];
      if (f1[0] <= f0[0] || f1[1] <= f0[1]) return;
      var real = px * dpr;               // píxeles reales de la pantalla por píxel de la foto
      ctx.imageSmoothingEnabled = real < 1.5;
      ctx.imageSmoothingQuality = "high";
      foto(mini, D.mini[0] / D.ancho, f0, f1);
      if (real >= 0.2) {
        if (!chico) chico = imagen("/img/mapa/plano_chico.webp");
        foto(chico, D.chico[0] / D.ancho, f0, f1);
      }
      if (real >= 0.5) {                 // de cerca: las baldosas de la foto entera, solo las que se ven
        var b = D.baldosa;
        for (var j = Math.floor(f0[1] / b); j < Math.ceil(f1[1] / b); j++) {
          for (var i = Math.floor(f0[0] / b); i < Math.ceil(f1[0] / b); i++) {
            var n = i + "_" + j;
            if (!existen[n]) continue;   // solo mar
            var im = baldosas[n] || (baldosas[n] = imagen("/img/mapa/b_" + n + ".webp"));
            if (!cargada(im)) continue;
            var x0 = i * b, y0 = j * b;
            var a = aPantalla([x0, y0]);
            ctx.drawImage(im, a[0], a[1], b * px + 0.6, b * px + 0.6);
          }
        }
      }
      pintarResalte();
      rotulos();
    }

    function pintarResalte() {
      if (!resalte) return;
      ctx.save();
      ctx.beginPath();
      resalte.poligono.forEach(function (q, i) {
        var a = aPantalla(q);
        if (i) ctx.lineTo(a[0], a[1]); else ctx.moveTo(a[0], a[1]);
      });
      ctx.closePath();
      ctx.fillStyle = "rgba(255,211,90,.12)";
      ctx.fill();
      ctx.setLineDash([8, 6]);
      ctx.lineWidth = 3;
      ctx.strokeStyle = DORADO;
      ctx.stroke();
      ctx.setLineDash([]);
      var r = Math.min(Math.max(px * 14, 3), 7);
      resalte.puntos.forEach(function (q) {
        var a = aPantalla(q);
        ctx.beginPath(); ctx.arc(a[0], a[1], r + 1.5, 0, Math.PI * 2); ctx.fillStyle = OSCURO; ctx.fill();
        ctx.beginPath(); ctx.arc(a[0], a[1], r, 0, Math.PI * 2); ctx.fillStyle = q[2]; ctx.fill();
      });
      ctx.restore();
    }

    // centra el mapa en la zona y la marca (con los puntos donde salen sus monstruos)
    function ir(z) {
      if (!listo) { pendiente = z; arrancar(); return; }
      resalte = z;
      var xs = z.poligono.map(function (q) { return q[0]; }), ys = z.poligono.map(function (q) { return q[1]; });
      var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
      px = Math.min(W / (x1 - x0), H / (y1 - y0)) * 0.85;
      centro = [(x0 + x1) / 2, (y0 + y1) / 2];
      limitar();
      dibujar();
    }
    caja.irAZona = ir;

    function texto(t, x, y, tam, color, peso) {
      ctx.font = (peso || 700) + " " + tam + "px Inter, system-ui, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "alphabetic";
      ctx.lineJoin = "round";
      ctx.lineWidth = Math.max(3, tam / 4);
      ctx.strokeStyle = "rgba(0,0,0,.85)";
      ctx.strokeText(t, x, y);
      ctx.fillStyle = color;
      ctx.fillText(t, x, y);
    }

    function rotulos() {
      var chicoTxt = W < 600;
      var tn = chicoTxt ? 12 : 16, tv = chicoTxt ? 10 : 12;
      // nombres de las zonas (si uno pisa a otro ya puesto, se corre un poco arriba o abajo), como en el juego
      var puestas = [];
      D.zonas.forEach(function (z) {
        var p = aPantalla(z.p);
        if (p[0] < -60 || p[1] < -30 || p[0] > W + 60 || p[1] > H + 30) return;
        ctx.font = "700 " + tn + "px Inter, system-ui, sans-serif";
        var w = ctx.measureText(z.nombre).width;
        var alto = tn + tv + 6, elegido = null;
        [0, -tn, tn, -2 * tn, 2 * tn].some(function (dy) {
          var c = { x: p[0] - w / 2, y: p[1] - tn + dy, w: w, h: alto };
          var choca = puestas.some(function (o) { return c.x < o.x + o.w && o.x < c.x + c.w && c.y < o.y + o.h && o.y < c.y + c.h; });
          if (!choca) { elegido = c; return true; }
          return false;
        });
        if (!elegido) elegido = { x: p[0] - w / 2, y: p[1] - tn, w: w, h: alto };
        puestas.push(elegido);
        texto(z.nombre, p[0], elegido.y + tn, tn, CREMA);
        texto(z.nivel, p[0], elegido.y + tn + tv + 3, tv, DORADO, 600);
      });
      // bases y mazmorras (con nombre si está acercado)
      var t = Math.min(Math.max(px * 40, 7), chicoTxt ? 11 : 13);
      D.marcas.forEach(function (m) {
        var p = aPantalla(m.p);
        if (p[0] < -20 || p[1] < -20 || p[0] > W + 20 || p[1] > H + 20) return;
        if (m.tipo === "base") base(p[0], p[1], t, BANDO[m.bando] || CREMA);
        else mazmorra(p[0], p[1], t);
        if (px >= 0.35) {
          texto(m.nombre + (m.nivel ? "  " + m.nivel : ""), p[0], p[1] + t + (chicoTxt ? 12 : 15), chicoTxt ? 10 : 12,
            m.tipo === "mazmorra" ? "rgb(237,219,255)" : CREMA, 600);
        }
      });
    }

    function poligono(pts, color) {
      ctx.beginPath();
      pts.forEach(function (q, i) { if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); });
      ctx.closePath();
      ctx.fillStyle = color;
      ctx.fill();
    }
    function base(x, y, t, color) {        // escudo del color del bando con una casita
      var e = [[-t, -t], [t, -t], [t, t * 0.2], [0, t * 1.1], [-t, t * 0.2]];
      poligono(e.map(function (q) { return [x + q[0] * 1.25, y + q[1] * 1.25]; }), OSCURO);
      poligono(e.map(function (q) { return [x + q[0], y + q[1]]; }), color);
      var k = t * 0.5;
      poligono([[x - k, y - k * 0.1], [x, y - k * 1.1], [x + k, y - k * 0.1]], "#fff");
      ctx.fillStyle = "#fff";
      ctx.fillRect(x - k * 0.7, y - k * 0.1, k * 1.4, k);
    }
    function mazmorra(x, y, t) {           // rombo morado con una puerta oscura
      var r = [[0, -t], [t, 0], [0, t], [-t, 0]];
      poligono(r.map(function (q) { return [x + q[0] * 1.3, y + q[1] * 1.3]; }), OSCURO);
      poligono(r.map(function (q) { return [x + q[0], y + q[1]]; }), "rgb(170,110,230)");
      var w = t * 0.42;
      ctx.fillStyle = OSCURO;
      ctx.fillRect(x - w / 2, y - w * 0.3, w, w * 1.1);
      ctx.beginPath(); ctx.arc(x, y - w * 0.3, w / 2, 0, Math.PI * 2); ctx.fill();
    }

    /* ---- mover y acercar: mouse, dedos y botones ---- */
    var dedos = {}, ultimo = null, distDedos = 0;
    function puntos() { return Object.keys(dedos).map(function (k) { return dedos[k]; }); }
    function local(e) { var r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }

    canvas.addEventListener("pointerdown", function (e) {
      if (!listo) return;
      canvas.setPointerCapture(e.pointerId);
      dedos[e.pointerId] = local(e);
      var p = puntos();
      if (p.length === 2) distDedos = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]);
      ultimo = p.length === 1 ? p[0] : null;
      canvas.classList.add("arrastrando");
    });
    canvas.addEventListener("pointermove", function (e) {
      if (!dedos[e.pointerId]) return;
      dedos[e.pointerId] = local(e);
      var p = puntos();
      if (p.length >= 2) {
        var d = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]);
        if (distDedos > 0) zoom(d / distDedos, (p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2);
        distDedos = d;
      } else if (ultimo) {
        centro[0] -= (p[0][0] - ultimo[0]) / px;
        centro[1] -= (p[0][1] - ultimo[1]) / px;
        ultimo = p[0];
        limitar();
        dibujar();
      }
    });
    function soltar(e) {
      delete dedos[e.pointerId];
      var p = puntos();
      ultimo = p.length === 1 ? p[0] : null;
      distDedos = 0;
      if (!p.length) canvas.classList.remove("arrastrando");
    }
    canvas.addEventListener("pointerup", soltar);
    canvas.addEventListener("pointercancel", soltar);
    canvas.addEventListener("wheel", function (e) {
      if (!listo) return;
      e.preventDefault();
      var p = local(e);
      zoom(e.deltaY < 0 ? 1.2 : 1 / 1.2, p[0], p[1]);
    }, { passive: false });
    canvas.addEventListener("dblclick", function (e) { var p = local(e); zoom(2, p[0], p[1]); });

    var botonGrande = $('[data-mapa="grande"]', caja);
    function grande(si) {
      caja.classList.toggle("grande", si);
      document.body.classList.toggle("sin-scroll", si);
      botonGrande.setAttribute("aria-pressed", si ? "true" : "false");
      botonGrande.setAttribute("aria-label", si ? "Salir de pantalla completa" : "Ver el mapa en pantalla completa");
      botonGrande.innerHTML = si ? "&times;" : "&#x26F6;";
      setTimeout(medir, 30);
    }
    $$(".mapa-b", caja).forEach(function (b) {
      b.addEventListener("click", function () {
        var q = b.getAttribute("data-mapa");
        if (!listo) return;
        if (q === "mas") zoom(1.5, W / 2, H / 2);
        else if (q === "menos") zoom(1 / 1.5, W / 2, H / 2);
        else if (q === "todo") verTodo();
        else if (q === "grande") grande(!caja.classList.contains("grande"));
      });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && caja.classList.contains("grande")) grande(false);
    });

    if ("ResizeObserver" in window) new ResizeObserver(function () { if (listo) medir(); }).observe(lienzo);
    else window.addEventListener("resize", function () { if (listo) medir(); });

    // se carga recién cuando el mapa está por aparecer
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) {
        if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); arrancar(); }
      }, { rootMargin: "600px" });
      io.observe(caja);
    } else {
      arrancar();
    }
  }
})();

// Portada: video corto del juego encima de la foto (solo si no pidió menos movimiento ni ahorro de datos).
(function () {
  var v = document.querySelector(".portada-video");
  if (!v) return;
  var menos = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var ahorro = navigator.connection && navigator.connection.saveData;
  if (menos || ahorro) return;
  v.src = window.matchMedia("(min-width: 900px)").matches ? v.dataset.grande : v.dataset.chica;
  v.addEventListener("playing", function () { v.classList.add("lista"); });
  var p = v.play();
  if (p && p.catch) p.catch(function () {});
})();
