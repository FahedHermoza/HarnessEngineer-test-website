# Feature Implementation Spec: Motor de skins visuales por URL con piel gta6 Miami Nights

## Source Feature

- `id`: `theme-skins`
- `area`: `theming`
- `depends_on`: `design-tokens` (`accepted`)
- `status`: `not_started` (al planificar; este spec no cambia el estado en `feature_list.json`)
- `source`: `feature_list.json` (`user_visible_behavior`, `verification`, `notes`); `docs/spec-feature-plan/theme-skins.md` (plan técnico completo: motor de activación, archivos, gate); `DESIGN.md` §§ front-matter `themes.gta6` (colores + `contrastRatios`) y «Skins visuales (temas) — dirección de diseño» (narrativa, paleta, tabla de contraste, «Qué no cambia»), ya aprobadas por el propietario el 2026-11-28; `docs/design/concepts/gta6-miami-nights.jpg` (referencia de inspiración, confirmada presente en el repo).

## Goal

Introducir un **motor de skins visuales activado por parámetro de URL** (`?theme=<id>`) y, como primera skin de prueba de concepto, la piel **`gta6` "Miami Nights"**. Visitar `/` muestra la Tarjeta básica sin ningún cambio. Visitar `/?theme=gta6` muestra **la misma Tarjeta** (mismo DOM, mismos enlaces, mismo orden de foco, mismo comportamiento) con los tokens de color re-declarados a la paleta synthwave oscura ya aprobada en `DESIGN.md`. Quitar el parámetro, usar el valor reservado `?theme=classic` (alias explícito del tema por defecto, pedido por el propietario antes de la aprobación final, 2026-11-28), o usar cualquier otro valor fuera de una allowlist explícita (p. ej. `?theme=basura`), degrada siempre a la Tarjeta básica sin errores. Sin JavaScript, la Tarjeta es siempre básica (mejora progresiva).

Cada skin es un **módulo independiente** (`themes/<id>.css`) que no toca `styles.css` ni el `:root` base; `index.html` solo gana **una línea de `<script>`** (`theme.js`). El slice termina cuando el motor, la skin `gta6`, los checks nuevos de `init.sh`, el navegador en 320–1280px (base, skin, valor inválido, sin JS), Lighthouse móvil con la skin activa y la ausencia de fuga de `?theme` hacia canonical/compartir/QR están verificados y registrados, y `./init.sh` sale `0`. La aceptación final requiere además la **aprobación visual del propietario** de la piel `gta6` en móvil y escritorio.

## Non-Goals

- **No** implementar Halloween, Navidad ni ninguna otra skin: solo el motor + `gta6`. La extensibilidad a futuras skins es un efecto del diseño modular, no trabajo de este slice.
- **No** añadir activación automática por fecha, ni un toggle visible en la UI, ni configuración en `index.html`: la **única** vía de activación es `?theme=` en la URL.
- **No** persistir la skin en `localStorage`/`sessionStorage`/cookies entre navegaciones. `user_visible_behavior` exige que `/` muestre **siempre** la Tarjeta básica; cualquier mecanismo de "recordar la última skin" violaría ese contrato (una visita a `/` tras haber visitado `/?theme=gta6` debe seguir básica). Queda explícitamente fuera de alcance, no solo diferido.
- **No** tocar `styles.css`, su bloque `:root`, ni ningún token/color/geometría del tema base. `DESIGN.md` § «Qué no cambia» ya lo fija.
- **No** editar `DESIGN.md`: la dirección de diseño (paleta `themes.gta6`, narrativa, tabla de contraste) ya está aprobada y es de **solo lectura** para este spec/implementación. Si al implementar se cree necesario un valor, tono o regla distinta a la ya aprobada, **detenerse y escalar** la decisión al propietario/planner antes de codear; no editar `DESIGN.md` unilateralmente para que calce con el código.
- **No** cambiar el DOM: ningún control, ancla, botón o SVG nuevo. Los conteos existentes de `init.sh` (11 anclas, 13 SVG decorativos) deben seguir exactamente iguales con o sin skin activa.
- **No** fugar `?theme` a `canonical`, `og:url`, `og:image`, `twitter:image`, al script de Compartir (`share.js`) ni al de QR (`scripts.js`): la URL compartida/copiada/codificada en el QR sigue siendo la canónica limpia de producción, con o sin skin activa.
- **No** introducir frameworks, bundlers, dependencias de runtime, librerías de temas (p. ej. CSS-in-JS) ni fuentes/fotos nuevas pesadas. CSS/JS vanilla, sin build. **Superseded parcialmente (2026-11-28, excepción aprobada por el propietario, ver `DESIGN.md` § "Fondo fotográfico y tarjeta translúcida"):** `gta6` sí incorpora dos fotos (`themes/gta6/background-wide.jpg` 1280×720, `themes/gta6/background-tall.jpg` 562×1000, comprimidas desde PNG originales de ~2.7MB) como `background-image` de `body`, seleccionadas por `orientation`, más una tarjeta translúcida (`backdrop-filter: blur`) en vez del relleno sólido. Es una excepción **exclusiva de esta skin**, no un precedente general para el motor ni para futuras skins (ver `CONSTRAINTS.md` § Theming, "Scoped exception").
- **No** marcar `accepted`: el implementador deja `passing` con evidencia; el validador independiente acepta; la aprobación visual del propietario de la piel `gta6` es un paso separado.

## Job Story

When el propietario quiere mostrar una versión temática de su Tarjeta digital para una fecha o campaña (aquí, una prueba de concepto inspirada en GTA VI),
I want poder enviar un enlace con `?theme=gta6` que active esa piel visual sin afectar el enlace base ni la experiencia de navegación,
so I can reutilizar la misma Tarjeta para distintos contextos/audiencias sin duplicar contenido ni arriesgar la versión pública por defecto.

## Users And Permissions

- Visitante anónimo en `/` (con o sin JS): ve siempre la Tarjeta básica. Sin autenticación ni estado.
- Visitante anónimo en `/?theme=gta6` con JS: ve la piel Miami Nights aplicada sobre la misma estructura; sin JS, ve la Tarjeta básica (degradación, no error).
- Visitante anónimo en `/?theme=<valor-no-permitido>`: ve la Tarjeta básica, sin mensajes de error visibles ni en consola.
- Propietario/agente: aprueba visualmente la piel `gta6` en móvil y escritorio; decide la aceptación final.
- Implementador/validador: conforma el código a `DESIGN.md` (ya aprobado, de solo lectura), extiende `init.sh`/`CONSTRAINTS.md`/`docs/technical-discovery.md` de forma explícita, verifica en navegador + Lighthouse y registra evidencia.

## Acceptance Scenarios

### Scenario 1: `/` básico, sin cambios

Given la Tarjeta servida sin parámetros de URL,
When se carga `/` a 390×844 o 1280×800,
Then el documento se ve, estructuralmente y visualmente, exactamente igual que antes de esta feature: `<html>` **no** tiene atributo `data-theme`, no se solicita `themes/gta6.css`, los 11 controles ancla y los 13 SVG decorativos son idénticos, y la consola/red no muestran cambios respecto al comportamiento ya aceptado.

### Scenario 2: `/?theme=gta6` aplica la skin Miami Nights

Given la Tarjeta servida con `?theme=gta6` y JavaScript habilitado,
When se carga la página,
Then `theme.js` valida `gta6` contra su allowlist, fija `document.documentElement.dataset.theme = "gta6"`, inyecta `<link rel="stylesheet" href="themes/gta6.css">` en `<head>`, y los tokens de color visibles (fondo, superficie, texto, Acciones rápidas, degradado de Enlaces) corresponden a la paleta `themes.gta6` de `DESIGN.md`; la estructura (DOM, anclas, orden de foco, tap targets ≥44×44, comportamiento de cada control) es **idéntica** a la base, y no hay scroll horizontal ni errores de consola.

### Scenario 3: Valor fuera de la allowlist (o el reservado `classic`) degrada a básico

Given la Tarjeta servida con `?theme=basura` (o cualquier valor no incluido en la allowlist de `theme.js`) o con `?theme=classic`,
When se carga la página,
Then `theme.js` no fija `data-theme`, no inyecta ningún `<link>` de skin, la Tarjeta se ve exactamente como la base, y la consola queda limpia (sin excepciones, sin `404` de un archivo `themes/basura.css` ni `themes/classic.css` inexistentes). `classic` se comprueba explícitamente antes que la allowlist (no es una skin, no tiene archivo propio); cualquier valor no reconocido cae en el mismo camino de degradación sin distinción.

### Scenario 4: Sin JavaScript, siempre básico

Given la Tarjeta cargada con JavaScript deshabilitado, con o sin `?theme=gta6` en la URL,
When se inspecciona la página,
Then no hay atributo `data-theme`, no se solicita ningún archivo bajo `themes/`, y la Tarjeta se comporta y se ve exactamente como la base (mejora progresiva: la skin nunca es el estado por defecto ni deja un control inerte).

### Scenario 5: El motor no introduce FOUC inaceptable ni rompe el orden de carga

Given `/?theme=gta6` con JS habilitado,
When se observa la carga inicial,
Then `theme.js` se ejecuta de forma bloqueante en `<head>` (sin `defer`/`async`), antes de pintar `<body>`, de modo que el parpadeo base→skin es mínimo (un breve flash en un deep-link es aceptable; una transición visible y prolongada no lo es); `theme.js` no retrasa ni reordena la carga de `styles.css`, `scripts.js` ni `share.js`.

### Scenario 6: No fuga de `?theme` a canonical, compartir ni QR

Given `/?theme=gta6` con JS habilitado y el panel QR o Compartir activados,
When se inspecciona `<link rel="canonical">`, el QR mostrado/descargado y la URL copiada/compartida,
Then los cuatro siguen siendo byte-idénticos a `PRODUCTION_URL` (`https://fahed-hermoza-card.fahedhermoza.workers.dev/`), sin `?theme` ni ningún otro parámetro; `share.js` y `scripts.js` no se modifican en esta feature.

### Scenario 7: Accesibilidad, foco y contraste se mantienen con la skin activa

Given `/?theme=gta6` recorrida con `Tab`, con hover y `prefers-reduced-motion: reduce`,
Then cada control mantiene `outline: 2px solid var(--color-accent); outline-offset: 2px;` al enfocar (con el nuevo valor de `--color-accent` de la skin), el texto/icono de cada botón mantiene contraste ≥4.5:1 (etiquetas blancas sobre cada `gradient-N` de la skin, pares neutros sobre la nueva superficie) conforme a la tabla ya verificada en `DESIGN.md`, y ninguna animación nueva aparece bajo `prefers-reduced-motion: reduce`.

### Scenario 8: El gate detecta regresiones de la skin

Given una copia temporal fuera del repo con (a) un token de `themes.gta6.colors` ausente o distinto en `themes/gta6.css`, (b) `theme.js` con un `fetch`/`<script src="https://...">` de terceros, o sin una allowlist verificable, (c) `themes/gta6.css` que declara reglas fuera del selector `[data-theme="gta6"]` tocando `:root`/`.link-button` global, o (d) `styles.css`/`:root` modificado para introducir tokens de la skin,
When se ejecuta `./init.sh`,
Then sale con código 1, imprime el check concreto en stderr y no arranca ningún servidor.

### Scenario 9: Consola, red, responsive y Lighthouse limpios con la skin activa

Given la página servida manualmente y cargada en `/?theme=gta6` a 390×844 y 1280×800 y en la matriz de ocho anchos,
When se ejecuta Lighthouse móvil de accesibilidad,
Then la consola muestra 0 mensajes, todas las peticiones responden 2xx/3xx (incluida `themes/gta6.css`) sin `/favicon.ico`, no hay scroll horizontal en ningún ancho, y la accesibilidad es ≥95 sin auditorías `critical`/`serious`. **Nota de alcance ampliado (2026-11-28):** con el fondo fotográfico + tarjeta translúcida activos, el score puede ser menor a 100 por falta de garantía matemática de contraste del texto sobre `.card`; ver Scenario 11 y "Risks And Open Questions" — no se exige ≥95 si el motivo documentado es exactamente ese y no un hallazgo nuevo no relacionado.

### Scenario 10: Fondo fotográfico y tarjeta translúcida (excepción aprobada, 2026-11-28)

Given `/?theme=gta6` con JS habilitado, en apaisado y en retrato,
When se carga la página,
Then `body` muestra `themes/gta6/background-wide.jpg` en apaisado y `themes/gta6/background-tall.jpg` en retrato (vía `@media (orientation: portrait)`), con el scrim degradado oscuro ya aprobado en `DESIGN.md`; `.card` usa `background-color: rgba(28, 17, 64, 0.6)` + `backdrop-filter: blur(18px)` en vez del relleno sólido; el resto de la estructura (DOM, anclas, foco, tap targets) permanece idéntico al resto de la skin; ambas fotos se solicitan exclusivamente bajo `[data-theme="gta6"]`, nunca en `/` ni con un valor de `?theme` fuera de la allowlist.

### Scenario 11: Advertencia de contraste honesta sobre el fondo compuesto real

Given `/?theme=gta6` con la tarjeta translúcida sobre la foto de fondo,
When se inspecciona el texto que se apoya directamente en `.card` (Nombre, Handle, Tagline) en las zonas más claras de la foto detrás de la tarjeta,
Then el gate de `./init.sh` permanece verde porque solo compara tokens de color declarados, no píxeles renderizados (no puede probar el contraste real compuesto); la verificación en navegador/captura real debe medir o estimar ese contraste y reportarlo con honestidad, incluido cualquier punto de riesgo, en vez de inferir que "pasa" solo porque el gate pasó. Los botones de Enlace no cambian (siguen con relleno sólido `gradient-1..5`, contraste ya cubierto por la tabla de `DESIGN.md`).

### Scenario 12: El gate detecta regresiones nuevas del fondo fotográfico

Given una copia temporal fuera del repo con (a) `themes/gta6.css` referenciando una ruta de imagen que no existe (`url("gta6/background-typo.jpg")`), (b) el archivo de imagen referenciado vacío o no siendo un JPEG real, o (c) una regla minificada en una sola línea del tipo `@media (orientation: landscape) { :root { ... } }` que intenta esconder un selector no escopeado detrás del prefijo `@` de su wrapper,
When se ejecuta `./init.sh`,
Then sale con código 1, imprime el check concreto en stderr (ruta rota/archivo vacío/no-JPEG, o "rule not scoped to [data-theme=\"gta6\"]: :root {") y no arranca ningún servidor. El check de scoping normaliza el archivo (fuerza un salto de línea tras cada `{`/`}`) antes de clasificar cada línea, precisamente para que un selector no pueda heredar el prefijo `@` de su wrapper por estar en la misma línea física.

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONSTRAINTS.md`, `PROGRESS.md`, `feature_list.json` — workflow, reglas durables de diseño/AA/responsive/publicación, estado actual (todas las features de rediseño `accepted`).
- `docs/spec-feature-plan/theme-skins.md` — plan técnico completo y ya aprobado conceptualmente: motor por `?theme=`, módulo `themes/gta6.css` independiente, `theme.js` con allowlist, extensión de `init.sh`.
- `DESIGN.md` líneas 21-37 (`colors:` base), 117-154 (front-matter `themes.gta6`: `colors`, `contrastRatios`) y 643-741 (§ «Skins visuales (temas) — dirección de diseño»: narrativa, paleta `gta6` con sus 14 valores [corrección de implementación: el front-matter `themes.gta6.colors` tiene 14 claves — `background`, `surface`, `surface-container-low`, `on-surface`, `on-surface-variant`, `primary`, `accent`, `border` y `gradient-1..5` y `error` —, no 13 como se contó al planificar; no cambia ningún valor, solo el conteo narrativo], tabla de 10 pares de contraste ≥4.5:1/≥3:1, «Qué no cambia», «Estado»). **Ya aprobado por el propietario el 2026-11-28 y ya commiteado** (`git log` → `ffe933e: design: dirección de diseño para skin visual gta6 (Miami Nights)`).
- `docs/design/concepts/gta6-miami-nights.jpg` — confirmado presente en el repo (263 062 bytes).
- `index.html` — documento actual completo: `<head>` con `canonical`/`og:*`/`twitter:*` y `<link rel="stylesheet" href="styles.css">`; `<body>` con `.quick-actions` (3 anclas: Celular, Correo, QR + 1 botón `.quick-action--share` oculto), `.share-status`, `.links` (5 `.link-button`), `.save-contact`, `<footer class="page-footer">` (1 ancla), `<dialog class="qr-panel">` (2 botones + 1 ancla `.qr-panel__save`), y al final del `<body>`: `<script src="scripts.js" defer></script>` y `<script src="share.js" defer></script>`. **Cero `<script>` en `<head>` hoy.**
- `styles.css` (692 líneas) — `:root` con los 16 `--color-*` (líneas 2-18 aprox.) + tipografía/espaciado/radios; `.link-button--gradient-N` asignan `--link-button-bg: var(--color-gradient-N)`; reglas de foco, hover (`filter: brightness(1.03)`) y `@media (prefers-reduced-motion: reduce)` por selector de clase (no por `:root`, así que ya cubren cualquier skin sin cambios).
- `init.sh` (2855 líneas) — gates relevantes con línea real:
  - 11-13: `PRODUCTION_ORIGIN`/`PRODUCTION_URL`/`PRODUCTION_IMAGE_URL`.
  - 129-183: `Design conformance checks:` — el `awk` que compara `colors:` del front-matter contra `--color-<name>` (líneas 140-150) se detiene en `/^colors:[[:space:]]*$/ ... /^[^[:space:]#]/ { inblock = 0 }`, es decir, en la **siguiente línea no indentada**. Confirmado en el archivo real que `themes:` (línea 117 de `DESIGN.md`) es justamente esa línea no indentada que cierra el bloque `colors:`; el bloque `themes.gta6.colors` (indentado dos niveles bajo `themes:` → `gta6:` → `colors:`) **nunca** entra al `inblock` de este `awk`, porque el regex de entrada exige que la línea completa sea literalmente `colors:` sin indentación. **No hay riesgo de interferencia**, confirmado por inspección directa, no solo por el plan.
  - 185-196: regeneración/chequeo de `visual/DESIGN.html` (`scripts/build_design_html.py --check`). **Ya pasa en verde hoy** (`python3 scripts/build_design_html.py --check` → `[ok]`) porque la sección `themes:` de `DESIGN.md` ya está commiteada y el generador ya la tolera; el implementador no necesita tocar `scripts/build_design_html.py` salvo que quiera enriquecer el espejo visual (opcional, no bloqueante).
  - 2213-2282: `anchor_total` (11), `quick_action_total` (3) — deben permanecer exactamente iguales.
  - 2317-2350: controles no-ancla permitidos (3) y `svg_total` (13) — deben permanecer exactamente iguales.
  - 2497-2580: helper de contraste WCAG en `awk` (`hexval`/`parse_hex`/`linear`/`luminance`/`contrast`/`check`), ya parametrizado por variables de tokens (`ON_PRIMARY`, `SURFACE`, …) leídas con una función `token_value --color-X` sobre `styles.css`; verifica 15 pares (5 gradientes × rest/hover + `on-surface-variant`/`accent`/`on-surface` + `primary` × rest/hover) y exige `passed == 15`. **Patrón directamente reutilizable** para los pares de la skin, parametrizando los mismos tokens pero leídos de `themes/gta6.css` en vez de `styles.css`.
  - 2041-2047: `BLOB_SCAN_FILES=(index.html styles.css)` (+ `share.js` si existe) para el check de `data:text/vcard|new Blob`; `scripts.js` **no** está incluido hoy (gap preexistente, fuera de alcance de esta feature).
  - 1407: `grep -qE '<script[^>]*src="https?://' index.html` ya prohíbe cualquier `<script src>` de dominio absoluto en todo el documento — cubre automáticamente a `theme.js` sin cambios.
  - 2848-2855: fin del gate (`Responsive checks:` cierra en 2848); después solo quedan los dos `echo` informativos (2850-2851) y el arranque opcional del servidor (2853-2855). **Punto de inserción de la nueva sección** `Theme skins checks:`.
- `scripts.js`, `share.js` — confirmados: ambos leen `link[rel="canonical"]`/usan una constante `CANONICAL_URL` fija, ninguno lee `location.search` ni ningún parámetro de query. **No requieren cambios** para esta feature; su inmunidad a `?theme` es automática.
- `CONSTRAINTS.md` — pinea 11 anclas (5+3+1+1+1), 3 controles no-ancla, 13 SVG decorativos, pares de contraste base y la regla «siempre URL canónica de producción, nunca query string» ya genérica para Compartir/QR (reutilizable sin cambio para la skin, que no toca URLs). No menciona hoy nada sobre JavaScript condicionado por query string ni sobre un inventario de archivos de la skin (`themes/*.css`, `theme.js`): requiere una regla nueva.
- `docs/technical-discovery.md` líneas 7-22 — ya documenta `share.js`/`scripts.js` como el único JS del sitio, «sin framework, sin bundler, sin build step»; no menciona el motor de temas: requiere una entrada nueva.

### Existing Patterns To Follow

- Tokens CSS custom properties consumidos por selector de componente (`var(--color-*)`), nunca hardcodeados; una skin re-declara esos mismos nombres de variable bajo un selector más específico/posterior, aprovechando la cascada — mismo mecanismo que ya usan `.link-button--gradient-N` para `--link-button-bg`.
- Gate aditivo y no bloqueante en `init.sh`, con secciones `echo "<Nombre> checks:"` seguidas de `[ok]`/`fail "..."` a stderr y `exit 1`; casos negativos probados en copias temporales fuera del repo.
- Assets/scripts nuevos siempre acompañados de su propio bloque de checks (`scripts.js` → «QR panel script checks:»; `share.js` → «Share action checks:»); seguir el mismo patrón con `theme.js`/`themes/gta6.css` → «Theme skins checks:».
- Decisión de diseño resuelta en `DESIGN.md` **antes** de implementar, con el implementador conformando el código a lo ya aprobado (mismo patrón que `redesign-share-action`/`redesign-qr-panel`).

### Current Gaps

- No existen `theme.js` ni el directorio `themes/`.
- `init.sh` no tiene ninguna sección que valide tokens/contraste/allowlist de una skin.
- `CONSTRAINTS.md` no tiene ninguna regla sobre el motor de temas (archivo `theme.js`, allowlist, convención `themes/<id>.css`, inmunidad de `canonical`/compartir/QR a `?theme`).
- `docs/technical-discovery.md` no menciona el motor de temas como parte del stack.
- No existe E2E persistente; añadirlo introduciría dependencias prohibidas. Cobertura = `init.sh` + navegador (`/`, `/?theme=gta6`, `/?theme=basura`, sin JS) + Lighthouse + aprobación visual.

## Technical Approach

### 1. `theme.js` (nuevo, raíz del repo, JS vanilla, dependency-free, patrón IIFE `"use strict"` como `scripts.js`/`share.js`)

- Declarar una allowlist literal, p. ej. `var ALLOWED_THEMES = ["gta6"];` (nombre de variable a elección del implementador, pero debe ser un **array literal grepeable**, no una expresión dinámica).
- Leer `new URLSearchParams(location.search).get("theme")`.
- Si el valor **no** está en la allowlist (incluido ausente/vacío), no hacer nada: la Tarjeta queda básica.
- Si está en la allowlist: `document.documentElement.setAttribute("data-theme", value)` y crear un `<link rel="stylesheet" href="themes/" + value + ".css">` (la ruta se construye **solo** a partir del valor ya validado contra la allowlist, nunca de texto arbitrario del usuario) e insertarlo en `<head>`.
- **No** leer/escribir `localStorage`/`sessionStorage`/cookies (ver Non-Goals).
- **No** usar `fetch`, `import`, ni cargar ningún recurso de terceros/CDN.
- Mantener el script corto (< ~20 líneas), sin polyfills.

### 2. Carga de `theme.js` en `index.html` (la única línea de cambio en este archivo)

- Añadir `<script src="theme.js"></script>` dentro de `<head>`, **después** de `<link rel="stylesheet" href="styles.css">` y **sin** `defer`/`async`: debe ejecutarse de forma bloqueante antes de que el navegador empiece a pintar `<body>`, para minimizar el FOUC base→skin (Scenario 5). No se toca nada más de `index.html`: ningún control, atributo `data-*` estático, ancla ni SVG nuevo.

### 3. `themes/gta6.css` (nuevo, módulo de skin — `styles.css` y su `:root` quedan intactos)

- Un único bloque `[data-theme="gta6"] { --color-background: #120a2b; ...; --color-error: #ffb4ab; }` con los 14 pares `--color-<key>: <hex>` tomados **literalmente** de `DESIGN.md` § front-matter `themes.gta6.colors` (líneas 130-143; corrección de conteo: son 14 claves, no 13). Solo tokens de color; **nada estructural** (sin `padding`, `width`, `border-radius`, `height`, `transition` nuevos).
- Reglas decorativas adicionales scopeadas (p. ej. `[data-theme="gta6"] .card { box-shadow: ...glow...; }`) si se desean, siempre dentro del selector `[data-theme="gta6"]` y sin introducir animaciones nuevas (el glow es estático, no pulsante) ni tocar ningún selector no scopeado.
- Todo el archivo es **inerte** mientras `data-theme="gta6"` no esté puesto en `<html>`, porque cada regla está scopeada.

### 4. `init.sh` — nueva sección «Theme skins checks:» (insertar tras `Responsive checks:`, antes de la línea `echo "Serving command: ..."`, hoy en la línea 2850)

1. **Existencia de archivos:** `themes/gta6.css` y `theme.js` existen y no están vacíos.
2. **Scoping del módulo:** `themes/gta6.css` no declara ninguna regla fuera de un selector que empiece por `[data-theme="gta6"]` (grep/awk que rechace cualquier línea de apertura de regla, p. ej. `^[^\[]*\{`, que no sea un comentario ni esté dentro de ese bloque); y no contiene `:root` ni ningún selector de clase sin el atributo de datos. **Extensión (2026-11-28, fondo fotográfico):** el archivo normaliza primero un salto de línea forzado tras cada `{`/`}` (para que ninguna regla pueda esconder un selector no escopeado detrás del prefijo `@` de su propio wrapper, escribiendo ambos en una sola línea física), y solo entonces clasifica cada línea resultante como comentario, wrapper `@` (p. ej. `@media (orientation: portrait) {`, que no tiene selector propio y por eso se permite como contenedor) o selector `[data-theme="gta6"]`; cualquier selector anidado dentro de un wrapper `@` sigue exigiendo el mismo prefijo.
3. **`styles.css` sin cambios de tokens de skin:** confirmar que `styles.css` sigue teniendo exactamente sus tokens base (reutilizar el conteo `REQUIRED_TOKENS`/`Design conformance checks:` ya existente, que no necesita cambios) y que no aparece ninguna cadena `[data-theme=` dentro de `styles.css` (el módulo base no debe empezar a conocer skins).
4. **Tokens de la skin == `DESIGN.md`:** extraer con `awk` los pares `key: '#hex'` bajo `themes:` → `gta6:` → `colors:` del front-matter de `DESIGN.md` (mismo patrón de parsing indentado que el gate de `colors:` base, pero navegando un nivel de indentación adicional) y verificar que cada uno aparece como `--color-<key>: <hex>;` dentro del bloque `[data-theme="gta6"]` de `themes/gta6.css`, byte-idéntico (case-insensitive en el hex). Fallar listando cualquier token ausente o con drift, igual que el gate base.
5. **Contraste de la skin ≥4.5:1 (≥3:1 para el acento):** reutilizar el helper `awk` de contraste ya existente (líneas 2497-2580: `hexval`/`parse_hex`/`linear`/`luminance`/`contrast`), parametrizado con los 14 valores leídos de `themes/gta6.css` (no de `styles.css`), y verificar los **10 pares** ya calculados y documentados en `DESIGN.md` § «Contraste — pares verificados ≥4.5:1»: blanco sobre `gradient-1..5`, `on-surface` sobre `surface`, `on-surface-variant` sobre `surface`, `primary` sobre `surface-container-low`, `primary` sobre `surface`, `accent` sobre `surface` (umbral 3:1 para este último, no 4.5:1, por ser un indicador de foco no textual). No inventar pares ni umbrales nuevos: usar exactamente los que `DESIGN.md` ya verificó y aprobó. *(Nota de cobertura, no bloqueante: a diferencia del gate base, `DESIGN.md` no publica una variante "hover/`brightness(1.03)`" para estos 10 pares porque el margen de contraste de la skin es amplio; si el implementador quiere paridad total con el gate base, puede extender el mismo check para validar también el estado hover reutilizando el parámetro `lighten` del helper — es un cálculo determinístico sobre tokens ya aprobados, no una decisión de diseño nueva, así que no requiere aprobación adicional del propietario.)*
6. **`theme.js` dependency-free + allowlist:** `grep -qF 'addEventListener'` no es aplicable aquí (no hay listeners), pero sí verificar: (a) no hay `<script src="https?://` ni `fetch(` ni `import` en `theme.js`; (b) existe un array literal con al menos `"gta6"` como único valor permitido hoy (grep de un patrón tipo `\[\s*["']gta6["']`); (c) el archivo construye la ruta del `<link>` a partir de la variable ya validada, no de `location.search` directamente (grep negativo simple: `location.search` solo debe aparecer una vez, asociado a la lectura, no repetida en la construcción del `href`).
7. **`index.html` carga `theme.js` una sola vez, en `<head>`, sin `defer`/`async`:** `grep -c '<script src="theme.js">' index.html` == 1, y que esa línea aparece antes de `</head>` y después de `<link rel="stylesheet" href="styles.css">`.
8. **Sin fuga de `?theme`:** confirmar que `canonical`/`og:url` (ya cubiertos por `Sharing metadata production checks:`) no contienen `?`; y que ni `scripts.js` ni `share.js` contienen la cadena `theme` referida a `location.search` (gate simple de que esos dos archivos no cambiaron su contrato de URL canónica, reutilizando los checks ya existentes en las líneas 1368-1397 y 1532-1541, que siguen verdes sin tocarlos).
9. **No debilitar nada existente:** `anchor_total` sigue 11, controles no-ancla siguen 3, `svg_total` sigue 13 (los checks ya existentes, sin modificar, sirven como regresión automática).
10. **Fondo fotográfico (2026-11-28, excepción aprobada):** cada `url("...")` referenciado por `themes/gta6.css` debe resolver a un archivo real bajo `themes/` (las rutas CSS son relativas al directorio donde vive el CSS), no vacío y reportado como JPEG real por `file`; y las rutas declaradas en `DESIGN.md` § front-matter `themes.gta6.backgroundImages.wide`/`.tall` deben ser exactamente las que `themes/gta6.css` referencia (misma protección de drift que los tokens de color). Cubre imagen ausente, ruta rota, archivo vacío y archivo que no es un JPEG real.

## Expected File Changes

- `theme.js` — **crear**; motor de activación por `?theme=`, allowlist, inyección del `<link>` de la skin.
- `themes/gta6.css` — **crear**; módulo de skin escopeado a `[data-theme="gta6"]` con los 14 tokens de color de `DESIGN.md` § `themes.gta6.colors` + reglas decorativas opcionales escopeadas. **Ampliado (2026-11-28, excepción aprobada):** además de los tokens, el archivo declara `[data-theme="gta6"] .card` con relleno translúcido (`rgba(28, 17, 64, 0.6)` + `backdrop-filter: blur(18px)`) en vez del relleno sólido, y `[data-theme="gta6"] body` con `background-image` (scrim + foto), más un bloque `@media (orientation: portrait) { [data-theme="gta6"] body { ... } }` que intercambia la foto por la variante vertical. Sigue sin tocar `styles.css`/`:root`.
- `themes/gta6/background-wide.jpg` (nuevo, 1280×720 JPEG) y `themes/gta6/background-tall.jpg` (nuevo, 562×1000 JPEG) — **crear**; fotos aportadas por el propietario, comprimidas desde PNG originales de ~2.7MB. Binarios nuevos, no CSS/JS.
- `index.html` — **modificar** (una línea): añadir `<script src="theme.js"></script>` en `<head>`, tras `styles.css`. Ningún otro cambio.
- `init.sh` — **modificar**; añadir la sección «Theme skins checks:» descrita arriba, sin tocar ni reordenar ninguna sección existente. **Ampliado (2026-11-28):** el check de scoping (punto 2) normaliza saltos de línea tras cada `{`/`}` antes de clasificar, y se añade el check 10 (existencia/formato/consistencia de las dos fotos de fondo).
- `CONSTRAINTS.md` — **actualizar** (ver «Durable Documentation Impact»).
- `docs/technical-discovery.md` — **actualizar** (ver «Durable Documentation Impact»).
- `styles.css`, `scripts.js`, `share.js` — **no se tocan**.
- `DESIGN.md` — **modificado por el propietario (2026-11-28), no por el implementador**: añadió al front-matter `themes.gta6.backgroundImages` y `.cardTranslucency`, y la sección narrativa «Fondo fotográfico y tarjeta translúcida (excepción aprobada, 2026-11-28)». Sigue siendo de solo lectura para quien implementa el código; esta excepción documental específica la decidió y escribió el propietario directamente, no el implementador.
- `feature_list.json`, `PROGRESS.md` — el implementador registra `passing` + evidencia y sesión; el validador crea `docs/validations/theme-skins.md`.
- `docs/specs/theme-skins.md` — este spec (no es código de producto); actualizado 2026-11-28 para describir con fidelidad el fondo fotográfico + tarjeta translúcida ya aprobados y codeados.

## Visual Design Impact

- UI involved: **yes**. Design source: `DESIGN.md` front-matter `themes.gta6` + § «Skins visuales (temas) — dirección de diseño» (ya aprobada por el propietario, 2026-11-28; **no editar**).
- **Ampliación aprobada (2026-11-28):** tras la revisión visual inicial, el propietario pidió acercar la skin al mockup con fotos reales de fondo y una tarjeta tipo vidrio; esa decisión se iteró en vivo con el propietario y quedó registrada en `DESIGN.md` § «Fondo fotográfico y tarjeta translúcida (excepción aprobada, 2026-11-28)» y en `CONSTRAINTS.md` § Theming → «Scoped exception (gta6 only, owner-approved 2026-11-28)». Es una excepción exclusiva de esta skin, no un precedente para el motor ni para skins futuras. El texto que se apoya directamente en `.card` (Nombre, Handle, Tagline) ya no tiene un fondo sólido garantizado matemáticamente — el gate de `./init.sh` sigue verde porque solo compara tokens declarados, no píxeles renderizados con la foto difuminada detrás; ver Scenario 11 y «Risks And Open Questions».
- Estados afectados: toda la Tarjeta (fondo, superficie, texto, Acciones rápidas, degradado de Enlaces, acento de foco, panel QR) bajo `[data-theme="gta6"]`, en reposo/hover/foco/reduced-motion, a 320–1280px.
- New design artifact required: **no**. La paleta, la narrativa y los 10 pares de contraste ya están calculados y aprobados en `DESIGN.md`; el implementador transcribe esos valores literales a `themes/gta6.css` sin inventar ni ajustar ninguno. Si durante la implementación algo pareciera requerir un valor distinto (p. ej. un tono que "se vea mejor" pero no esté en la tabla), **detenerse** y escalarlo como una nueva decisión de diseño al propietario/planner, en vez de editar `DESIGN.md` o introducir un color no aprobado.

## Durable Documentation Impact

- `ARCHITECTURE.md`: not needed — no existe y esta feature no introduce dominios/runtime/capas nuevas (sigue siendo un sitio estático).
- `CONSTRAINTS.md`: **update** — añadir una sección nueva (o subsección bajo la base de diseño/AA existente) que fije: (a) el motor de temas se activa **solo** por `?theme=` en la URL, nunca por `localStorage`/cookies/fecha automática en este alcance; (b) cada skin es un módulo independiente `themes/<id>.css` que no modifica `styles.css`/`:root`; (c) `theme.js` es dependency-free, usa una allowlist explícita y nunca construye rutas de archivo a partir de texto no validado; (d) sin JavaScript, o con un valor de `?theme` fuera de la allowlist, la Tarjeta es siempre la básica (mejora progresiva, nunca un estado roto); (e) `canonical`/`og:url`/`og:image`/`twitter:image` y la URL compartida/copiada/codificada en el QR **nunca** incluyen `?theme` ni ningún parámetro de tema — extensión explícita de la regla ya existente «siempre la URL canónica de producción»; (f) los conteos de anclas (11)/controles no-ancla (3)/SVG decorativos (13) deben permanecer idénticos con cualquier skin activa. No se debilita ningún MUST existente.
- `AGENTS.md`: not needed — el workflow, el startup path y el DoD no cambian; `AGENTS.md` no contiene conteos ni reglas de temas.
- `DESIGN.md`: **not edited by this feature** — la dirección de diseño de `gta6` ya está aprobada y commiteada (`ffe933e`); el implementador la lee y conforma el código, no la reescribe.
- `docs/technical-discovery.md`: **update** — añadir una entrada bajo "Candidate Stack" documentando `theme.js` como segundo script del sitio (tras `share.js`/`scripts.js`), su alcance estricto (lectura de `?theme=`, allowlist, inyección de un `<link>` de skin), y la convención `themes/<id>.css` como mecanismo de extensión futura sin tocar el motor.
- `docs/risks-and-open-questions.md`: update si procede — registrar que la aprobación visual final de `gta6` en móvil/escritorio queda pendiente del propietario tras la implementación (mismo patrón que el resto de features de rediseño).
- `CONTEXT.md` / `docs/domain-model.md`: not needed — no se introduce vocabulario de dominio nuevo (la "skin" es presentación, no una entidad del dominio de la Tarjeta/Perfil/Enlace).

## Implementation Plan

1. Confirmar baseline: `bash -n init.sh && ./init.sh` → exit 0 (estado actual, sin la feature).
2. Crear `themes/gta6.css` transcribiendo literalmente los 14 tokens de `DESIGN.md` § `themes.gta6.colors` bajo `[data-theme="gta6"]`, más reglas decorativas opcionales escopeadas (glow, acentos), sin tocar `styles.css`.
3. Crear `theme.js`: lectura de `?theme=`, allowlist `["gta6"]`, `setAttribute("data-theme", ...)` + inyección del `<link>`, sin `localStorage`, sin dependencias.
4. `index.html`: añadir `<script src="theme.js"></script>` en `<head>`, tras `styles.css`, sin `defer`/`async`.
5. `init.sh`: añadir la sección «Theme skins checks:» (existencia, scoping, tokens == `DESIGN.md`, contraste 10 pares, allowlist/dependency-free, única carga en `<head>`, inmunidad de canonical/compartir/QR), insertada tras `Responsive checks:` y antes del `echo "Serving command: ..."`.
6. Actualizar `CONSTRAINTS.md` y `docs/technical-discovery.md` con las reglas/entradas descritas arriba.
7. Ejecutar el gate completo + casos negativos; navegador en `/`, `/?theme=gta6`, `/?theme=basura` y sin JS, en 390×844/1280×800 y la matriz de ocho anchos; Lighthouse móvil con la skin activa. Registrar `passing` + evidencia y solicitar la aprobación visual del propietario.

## Implementation Tasks

- [ ] Confirmar baseline `bash -n init.sh && ./init.sh` exit 0.
- [ ] Crear `themes/gta6.css` (14 tokens de color de `DESIGN.md`, escopeados a `[data-theme="gta6"]`; sin tocar `styles.css`/`:root`; sin reglas estructurales ni animaciones nuevas).
- [ ] Crear `theme.js` (allowlist `["gta6"]`, lectura de `URLSearchParams`, `setAttribute`, inyección de `<link>`; sin `localStorage`, sin CDN, sin `fetch`).
- [ ] `index.html`: añadir `<script src="theme.js"></script>` en `<head>` tras `styles.css` (única línea de cambio).
- [ ] `init.sh`: añadir «Theme skins checks:» (archivos, scoping, tokens, contraste 10 pares reutilizando el helper existente, allowlist/dependency-free, carga única en `<head>`, inmunidad canonical/compartir/QR); confirmar que `anchor_total`/controles no-ancla/`svg_total` siguen 11/3/13.
- [ ] `CONSTRAINTS.md`: nueva sección/regla del motor de temas (activación solo por URL, módulo independiente, allowlist, degradación sin JS/valor inválido, inmunidad de URLs compartidas, conteos sin cambio).
- [ ] `docs/technical-discovery.md`: documentar `theme.js` como segundo script del sitio y la convención `themes/<id>.css`.
- [ ] Gate + casos negativos; navegador `/`, `/?theme=gta6`, `/?theme=basura`, sin JS, en 390×844/1280×800 y ocho anchos; Lighthouse con la skin activa; registrar `passing` + evidencia; solicitar aprobación visual del propietario.

## Verification Plan

- `bash -n init.sh` → sin errores de sintaxis.
- `./init.sh` → exit 0, con la nueva sección `Theme skins checks:` en verde (archivos, scoping, 14/14 tokens, 10/10 pares de contraste, allowlist/dependency-free, única carga en `<head>`), `Design conformance checks:` intacto (incluido `visual/DESIGN.html` ya en sync hoy), `anchor_total` 11, controles no-ancla 3, `svg_total` 13, `Accessibility checks:`/`Responsive checks:`/`Sharing metadata production checks:` sin cambios de condición; **sin** arrancar servidor.
- Casos negativos en copias temporales fuera del repo (borrar; sin listener): (1) token de `themes.gta6.colors` ausente/alterado en `themes/gta6.css` → `exit 1`; (2) `theme.js` con `<script src="https://...">`/`fetch(` de terceros o sin allowlist verificable → `exit 1`; (3) `themes/gta6.css` con una regla fuera de `[data-theme="gta6"]` (p. ej. tocando `:root` o `.link-button` sin scope) → `exit 1`; (4) `styles.css` modificado para incluir un token de la skin o una referencia a `[data-theme=` → `exit 1`; (5) `theme.js` cargado con `defer`/`async`, o cargado más de una vez, o fuera de `<head>` → `exit 1`; (6) un valor de contraste de la skin por debajo de 4.5:1 (o 3:1 para el acento) tras alterar un token → `exit 1`. Cada fallo con `FAILED - …` concreto.
- Servido manual (solo implementador/validador, worktree aislada; puerto nuevo y aislado, p. ej. el siguiente libre tras 3630): `python3 -m http.server <puerto> --directory .`; detener y dejar el puerto libre al terminar. El planner no arranca servidores.
- Navegador 390×844 y 1280×800 (recarga fresca) en **cuatro** variantes:
  - `/` → sin `data-theme`, sin petición a `themes/`, Tarjeta idéntica a la aceptada; consola 0.
  - `/?theme=gta6` → `data-theme="gta6"`, `themes/gta6.css` solicitada (200), paleta aplicada visualmente, estructura/foco/anclas/comportamiento idénticos a la base, sin scroll horizontal, tap targets ≥44×44; consola 0.
  - `/?theme=basura` → sin `data-theme`, sin petición 404 a `themes/basura.css`, Tarjeta idéntica a la base; consola 0.
  - JavaScript deshabilitado (con y sin `?theme=gta6` en la URL) → sin `data-theme`, sin petición a `themes/`, Tarjeta idéntica a la base.
  - Con la skin activa: abrir el panel QR y activar Compartir; confirmar que la URL mostrada/copiada/codificada sigue siendo `https://fahed-hermoza-card.fahedhermoza.workers.dev/`, sin `?theme`.
- Matriz de ocho anchos (320, 360, 375, 390, 480, 736, 768, 1280 CSS px) con `/?theme=gta6`: sin scroll horizontal, tap ≥44×44, sin recorte; confirmar en cada ancho (por `orientation` real del viewport probado) cuál de las dos fotos se solicita.
- Lighthouse móvil en `http://localhost:<puerto>/?theme=gta6`: Accessibility, reportado con honestidad — puede ser <100/≥95 por la falta de garantía matemática de contraste con la foto difuminada detrás de `.card`; no inflar ni ocultar el resultado real.
- E2E: no existe harness persistente y añadirlo introduciría dependencias prohibidas; cobertura = `init.sh` + navegador (cuatro variantes) + Lighthouse + aprobación visual.
- `./init.sh` ejecuta el gate estándar no bloqueante; no arranca procesos de larga duración y puede imprimir comandos manuales tras pasar los checks.
- **Ampliado (2026-11-28, fondo fotográfico + tarjeta translúcida):**
  - Casos negativos nuevos en copia temporal fuera del repo: imagen de fondo ausente, ruta rota (`url()` apuntando a un archivo que no existe), archivo vacío o que no es un JPEG real → `exit 1` con el check concreto; y una regla `@media` mal formada/minificada que esconde un selector no escopeado (p. ej. `@media (...) { :root { ... } } ` en una sola línea física) → `exit 1` "rule not scoped to...".
  - Navegador: con `/` y `/?theme=basura`, confirmar en la pestaña de red (no solo inferirlo) que `themes/gta6/background-wide.jpg`/`background-tall.jpg` **nunca** se solicitan.
  - Capturas reales a 390×844/1280×800 con `/?theme=gta6` (apaisado y retrato) para confirmar visualmente la foto correcta por orientación, sin scroll horizontal, sin errores de consola/red, foco visible y tap targets ≥44×44 sin cambios respecto a la skin sin fondo.
  - Estimación de contraste real (no solo tokens): sobre las capturas reales, medir o estimar el contraste del texto "Fahed Hermoza"/Handle/Tagline contra el fondo compuesto (tarjeta translúcida + foto + blur) en al menos las zonas más claras de la foto detrás de la tarjeta, y reportar honestamente cualquier punto de riesgo (no solo repetir que "el gate no lo puede probar").

## Evidence To Capture

- Salida de `bash -n init.sh` y `./init.sh` (nueva sección `Theme skins checks:` completa, conteos 11/3/13 sin cambio, exit 0, sin servidor).
- Stderr de cada caso negativo sin listener en el puerto usado.
- Tablas de navegador 390×844 y 1280×800 para las cuatro variantes (`/`, `/?theme=gta6`, `/?theme=basura`, sin JS): presencia/ausencia de `data-theme`, petición a `themes/gta6.css`, paleta aplicada, estructura/foco/anclas idénticos, consola/red limpias, Lighthouse móvil con la skin activa.
- Confirmación de que la URL compartida/copiada/codificada en QR con la skin activa sigue siendo byte-idéntica a `https://fahed-hermoza-card.fahedhermoza.workers.dev/` (sin `?theme`).
- Diff que prueba que `styles.css`, `scripts.js`, `share.js` y `DESIGN.md` no cambiaron.
- Registro honesto de la **solicitud de aprobación visual del propietario** de la piel `gta6` en móvil y escritorio; si falta, `owner visual review: pending` y **no** marcar `accepted`.

## Validator Checklist

- [ ] `/` se comporta y se ve exactamente igual que antes de esta feature (regresión cero); `/?theme=gta6` aplica la skin con DOM/anclas/foco/comportamiento idénticos a la base; `/?theme=basura` y "sin JS" degradan siempre a básico sin errores.
- [ ] `theme.js` es dependency-free, usa una allowlist explícita, no persiste en `localStorage`/cookies, no construye rutas desde texto no validado, y se carga una sola vez en `<head>` sin `defer`/`async`.
- [ ] `themes/gta6.css` existe, está íntegramente escopeado a `[data-theme="gta6"]`, transcribe exactamente los 14 tokens aprobados en `DESIGN.md`, y no introduce reglas estructurales ni animaciones nuevas; `styles.css`/`:root` no cambiaron.
- [ ] Los 10 pares de contraste de la skin (9 a ≥4.5:1 + el acento a ≥3:1) pasan, calculados sobre los tokens reales de `themes/gta6.css`, no inventados.
- [ ] `canonical`/`og:url`/`og:image`/`twitter:image` y la URL compartida/copiada/codificada en el QR nunca incluyen `?theme`, con la skin activa o no; `scripts.js`/`share.js` sin cambios.
- [ ] `init.sh`/`CONSTRAINTS.md`/`docs/technical-discovery.md` adaptados **explícitamente** (sección de checks de la skin, regla del motor de temas, entrada de stack) sin debilitar ningún check existente; `anchor_total` 11, controles no-ancla 3, `svg_total` 13 sin cambio.
- [ ] `DESIGN.md` no fue editado por la implementación; el código conforma exactamente los valores ya aprobados.
- [ ] `./init.sh` sale 0 sin servidor y detecta todos los casos negativos; navegador en las cuatro variantes a 390×844/1280×800 y ocho anchos sin scroll horizontal; Lighthouse móvil con la skin activa ≥95 sin `critical`/`serious`; aprobación visual del propietario solicitada y, si falta, no `accepted`.

## Risks And Open Questions

- **Corrección de conteo (implementación):** este spec contaba "13 tokens" en varios lugares al describir `themes.gta6.colors`; el front-matter real de `DESIGN.md` (líneas 130-143) tiene **14** claves (`background`, `surface`, `surface-container-low`, `on-surface`, `on-surface-variant`, `primary`, `accent`, `border`, `gradient-1..5`, `error`). No es una decisión de diseño nueva ni un valor distinto a lo ya aprobado — es solo un recuento corregido de lo que `DESIGN.md` ya tenía aprobado; las referencias a "13" se corrigieron a "14" en este documento. `themes/gta6.css` y el gate de `init.sh` transcriben/verifican las 14 claves reales, dinámicamente (sin hardcodear el número), para no reabrir esta ambigüedad en el futuro.
- **FOUC del deep-link:** un `<script>` bloqueante en `<head>` minimiza, pero no elimina, el parpadeo base→skin en `/?theme=gta6` (la hoja de la skin aún requiere una petición de red). El plan y este spec lo aceptan como un flash breve, no como un defecto; no se debe intentar "arreglarlo" con una técnica más compleja (p. ej. inlinear la skin completa en el HTML) sin antes escalarlo, porque cambiaría el enfoque de módulo independiente ya aprobado.
- **Paridad hover/`brightness(1.03)` de los 10 pares de contraste:** `DESIGN.md` no publica una variante hover explícita para la skin (a diferencia del gate base, que sí la exige para 7 de sus pares). Extender el check automático a esa variante es recomendable por paridad, pero no inventa un umbral nuevo: es el mismo cálculo determinístico sobre tokens ya aprobados.
- **Gap preexistente no corregido aquí:** `BLOB_SCAN_FILES` en `init.sh` (línea 2041) no incluye `scripts.js`; esta feature no lo toca porque está fuera de su alcance (no relacionado con el motor de temas ni con la vCard).
- **Extensibilidad futura (Halloween, Navidad):** queda fuera de este slice; el diseño modular (bloque `themes.<id>` en `DESIGN.md`, archivo `themes/<id>.css`, entrada en la allowlist de `theme.js`, extensión del bucle del gate) la deja como un "drop-in" sin tocar el motor, pero añadir una skin nueva requiere su propio spec/aprobación de diseño, no se auto-autoriza por este documento.
- **Aprobación visual del propietario (móvil + escritorio)** de la piel `gta6` bloquea la aceptación final, no la implementación/prueba local.
- **Fondo fotográfico y tarjeta translúcida (2026-11-28, excepción aprobada en vivo con el propietario):** tras la aprobación visual inicial del motor sin fondo, el propietario pidió iterar hacia el mockup con fotos reales de fondo y una tarjeta tipo vidrio; esa decisión se tomó y se iteró en vivo (no es una re-apertura de diseño no autorizada) y quedó registrada en `DESIGN.md`/`CONSTRAINTS.md` antes de esta verificación. Riesgo durable y explícito: el contraste del texto sobre `.card` (Nombre, Handle, Tagline) ya no tiene garantía matemática — depende de qué tan clara sea la zona de la foto detrás de la tarjeta en cada punto. El gate de `./init.sh` no puede probar esto (solo compara tokens declarados). Mitigación parcial de esta sesión: verificación real en navegador (capturas en los 8 anchos, ambas orientaciones) y una estimación de contraste sobre las capturas reales en las zonas más claras detrás de la tarjeta — ver evidencia en `feature_list.json`/`PROGRESS.md`. Si en el futuro se requiere una prueba pixel-based automatizada, es trabajo nuevo, no cubierto por este spec.
- **Hueco cerrado en el gate de scoping (2026-11-28):** la primera versión de la extensión del check de scoping (que permite wrappers `@media` como contenedores) tenía un hueco real: una regla minificada en una sola línea física, p. ej. `@media (...) { :root { ... } }`, heredaba el prefijo `@` de su propio wrapper y pasaba el check sin ser detectada (confirmado reproduciendo el caso, exit 0 indebido). Se corrigió normalizando el archivo (forzando un salto de línea tras cada `{`/`}`) antes de clasificar cada línea, de modo que un selector ya no puede compartir línea física con su wrapper `@`. Reproducido antes y después del fix: antes, exit 0 indebido; después, exit 1 con el diagnóstico correcto. El fix no afecta el formato multi-línea ya usado por `themes/gta6.css` (153 `[ok]`, 0 `[warn]`, 0 `FAILED` sin cambio de condición en ningún otro check).
