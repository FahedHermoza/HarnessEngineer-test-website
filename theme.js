// Tarjeta digital — motor de skins visuales por parámetro de URL (?theme=).
// Sin dependencias, sin almacenamiento/cookies entre visitas, sin fetch, sin
// CDN de terceros. Degradación: sin JS, con `?theme` ausente, con el valor
// reservado "classic", o con cualquier valor fuera de la allowlist, la
// Tarjeta queda siempre básica (mejora progresiva). No cambia el DOM ni el
// comportamiento, solo re-declara tokens de color vía el módulo
// themes/<id>.css (ver styles.css, que no se toca).
(function () {
  "use strict";

  var BASE_THEME = "classic";
  var ALLOWED_THEMES = ["gta6"];

  var requested = new URLSearchParams(location.search).get("theme");
  if (requested === BASE_THEME || ALLOWED_THEMES.indexOf(requested) === -1) {
    return;
  }

  document.documentElement.setAttribute("data-theme", requested);

  var link = document.createElement("link");
  link.rel = "stylesheet";
  link.href = "themes/" + requested + ".css";
  document.head.appendChild(link);
})();
