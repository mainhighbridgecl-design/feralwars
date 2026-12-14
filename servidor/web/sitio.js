/* Feral Wars · página principal: menú, filtros de razas, macho/hembra,
   ficha de cada raza y visor de capturas. Sin librerías. */
(function () {
  "use strict";

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  function foto(raza, sexo) {
    return "/img/razas/" + raza + (sexo === "hembra" ? "_hembra" : "") + ".webp";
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
        img.alt = nombre + " " + sexo;
      });
    });
  });

  /* ---------------- ficha de la raza ---------------- */
  var ficha = $("#ficha");
  var datos = null;
  var actual = null;

  function cargarDatos() {
    if (datos) return Promise.resolve(datos);
    return fetch("/datos/razas.json?v=1").then(function (r) {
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
    img.alt = d.nombre + " " + sexo;
    var bando = $("#ficha-bando");
    bando.textContent = d.bando === "gatos" ? "Bando gatos" : "Bando perros";
    bando.className = "ficha-bando " + d.bando;
    $("#ficha-nombre").textContent = d.nombre;
    $("#ficha-clase").textContent = d.clase;
    marcarSexo(ficha, sexo);

    var pas = $("#ficha-pasiva");
    pas.textContent = "";
    if (d.pasiva) {
      pas.appendChild(el("b", null, "Pasiva de raza: " + d.pasiva.nombre + ". "));
      pas.appendChild(document.createTextNode(d.pasiva.texto || ""));
    }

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

  function abrirFicha(raza, sexo) {
    if (!ficha) return;
    cargarDatos().then(function () {
      pintarFicha(raza, sexo);
      if (typeof ficha.showModal === "function") ficha.showModal();
      else ficha.setAttribute("open", "");
      ficha.scrollTop = 0;
    }).catch(function () {});
  }

  function cerrarFicha() {
    if (!ficha) return;
    if (typeof ficha.close === "function") ficha.close();
    else ficha.removeAttribute("open");
  }

  $$(".raza").forEach(function (tarjeta) {
    $(".raza-abrir", tarjeta).addEventListener("click", function () {
      abrirFicha(tarjeta.getAttribute("data-raza"), tarjeta.getAttribute("data-sexo") || "macho");
    });
  });

  if (ficha) {
    $("#ficha-cerrar").addEventListener("click", cerrarFicha);
    ficha.addEventListener("click", function (e) { if (e.target === ficha) cerrarFicha(); });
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
})();
