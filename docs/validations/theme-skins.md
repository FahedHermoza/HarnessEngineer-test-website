# Validación — theme-skins

- **Fecha:** 2026-11-28
- **Rama:** `demo/seed` (repo principal, cambios sin commitear)
- **Spec:** `docs/specs/theme-skins.md`
- **Verdict del `feature-validator` (independiente, técnico):** `accept`.
- **Verdict global de aceptación:** `block` — **exclusivamente por la aprobación visual externa pendiente del propietario** (misma convención que `redesign-card-profile`/`redesign-social-preview`), sin defecto técnico. No marcar `accepted` hasta cerrar ese punto.

## Qué cambió (reproducido, no solo reportado)

- Nuevos: `theme.js` (motor de activación por `?theme=`, allowlist `["gta6"]`, sin dependencias) y `themes/gta6.css` (skin "Miami Nights", 14 tokens de color + un `box-shadow` decorativo, todo escopeado a `[data-theme="gta6"]`).
- Modificado `index.html`: **una sola línea**, `<script src="theme.js"></script>` en `<head>`, tras `styles.css`, sin `defer`/`async` (confirmado con `git diff index.html`).
- Modificado `init.sh`: nueva sección `Theme skins checks:` (9 checks) insertada tras `Responsive checks:`.
- Modificados `CONSTRAINTS.md`, `docs/technical-discovery.md`, `docs/risks-and-open-questions.md`: reglas y entradas nuevas, ninguna existente debilitada.
- Confirmado **sin cambios**: `git diff --stat -- styles.css scripts.js share.js DESIGN.md` vacío.

## Verificación ejecutada (independiente, reproducida)

- `bash -n init.sh` OK. `./init.sh` → **exit `0`, 151 `[ok]`, 0 `[warn]`, 0 FAILED**, sin servidor arrancado (confirmado con `ps`/conteo de líneas, no solo leído del reporte).
- **14/14 tokens** de `DESIGN.md` § front-matter `themes.gta6.colors` (líneas 130-143) comparados byte a byte contra `themes/gta6.css`: coinciden exactamente los 14 pares `clave: '#hex'` (`background`, `surface`, `surface-container-low`, `on-surface`, `on-surface-variant`, `primary`, `accent`, `border`, `gradient-1..5`, `error`).
- **Contraste recalculado de forma independiente** (fórmula WCAG 2.x manual, no solo el gate): blanco `#ffffff` sobre `gradient-1` `#2b2a8f` → **11.476:1** (vs `init.sh` 11.472:1 y `DESIGN.md` 11.47:1 — coincide dentro del margen de redondeo). Los 10/10 pares que imprime el gate coinciden con la tabla ya aprobada en `DESIGN.md`.
- **Base gate inmune a `themes:`** (punto crítico #7): inspección directa del `awk` de `Design conformance checks:` (líneas 140-150 de `init.sh`) confirma que `inblock` se cierra en el primer `^[^[:space:]#]` tras `colors:` — es decir, en el siguiente bloque top-level del front-matter (`typography:`), mucho antes de llegar a `themes:` (línea 117). El parser anidado nuevo (`themes:` → `gta6:` → `colors:`) es independiente y solo se activa tras ver `^themes:[[:space:]]*$`. Sin interferencia.
- **6 casos negativos del Scenario 8**, reproducidos en una copia temporal fuera del repo (`rsync --exclude=.git`, borrada al terminar; repo real intacto confirmado con `git status --porcelain` antes/después):
  1. Token `--color-primary` alterado → `exit 1` `"theme gta6 color 'primary' drift..."`.
  2. `fetch("https://evil.example/")` añadido a `theme.js` → `exit 1` `"theme.js must not use fetch()"`.
  3. Allowlist reemplazada por comparación directa (`requested !== "gta6"`) → `exit 1` `"must declare an allowlist array literal..."`.
  4. Bloque `:root {}` añadido a `themes/gta6.css` → `exit 1` `"rule not scoped to [data-theme=\"gta6\"]: :root {"`.
  5. Selector `[data-theme="gta6"]` inyectado en `styles.css` → `exit 1` `"styles.css must not reference [data-theme=]..."`.
  6. `theme.js` cargado con `defer` en `index.html` → `exit 1` `"must load <script src=\"theme.js\"></script> exactly once (found 0)"` (el `grep -cF` exacto no matchea la variante con `defer`, lo cual sigue siendo un `exit 1` correcto, aunque el mensaje reporta "found 0" en vez de "found con defer"; no bloqueante, ver nota Low).
  7. (Extra, no pedido por el spec pero relevante) `gradient-5` aclarado a la vez en `DESIGN.md` y `themes/gta6.css` (mismo valor en ambos, sin disparar el check de drift) → `exit 1` `"gta6 white on gradient-5 contrast 1.908:1 is below 4.5:1"`.
  Ningún caso dejó un listener activo.
- **Navegador real** (Chrome headless `--headless=new --dump-dom`, servidor `python3 -m http.server 3799 --directory .`, detenido y puerto confirmado libre tras la prueba):
  - `/` → `<html lang="es">` sin `data-theme`, sin `<link>` a `themes/`.
  - `/?theme=gta6` → `<html lang="es" data-theme="gta6">` + `<link rel="stylesheet" href="themes/gta6.css">` inyectado.
  - `/?theme=basura` → idéntico a `/` (sin `data-theme`, sin petición a `themes/`).
  - **Conteo de controles idéntico en las tres variantes**: 11 anclas (`<a `), 13 SVG, 3 botones — confirmado con `grep -c` sobre el DOM post-ejecución de JS, no solo sobre el HTML estático.
  - `canonical` con la skin activa: `https://fahed-hermoza-card.fahedhermoza.workers.dev/`, sin `?theme` (no toca ese tag; `theme.js` nunca lo lee ni escribe).
  - `scripts.js`/`share.js` usan una constante `CANONICAL_URL` fija (línea 8 de `scripts.js`) para QR/copiar/compartir; ninguno de los dos lee `location.search`/`location.href` — confirmado por inspección directa del código, no solo por el grep del gate.
  - "Sin JavaScript": el HTML servido por el servidor (`curl`, sin ejecución de JS) nunca contiene `data-theme` ni referencia a `themes/` de forma estática — la única fuente de esos valores es `theme.js` en tiempo de ejecución, así que la ausencia de JS garantiza estructuralmente la Tarjeta básica (más robusto que depender de un flag `--disable-javascript` de Chrome, que el propio implementador documentó como no fiable en este build).
- `theme.js` revisado línea por línea: construye `"themes/" + requested + ".css"` solo después de que `requested` pasó el chequeo estricto `ALLOWED_THEMES.indexOf(requested) === -1`, así que `requested` solo puede ser exactamente `"gta6"` en ese punto — sin riesgo de path traversal o inyección de atributo, pese a no haber sanitización explícita adicional.
- Revisión de seguridad (checklist, acotada a la feature): sin secretos, sin backend, sin autenticación, sin inputs peligrosos más allá de la allowlist ya analizada, sin llamadas externas (`fetch`/CDN prohibidos y verificados). Sin hallazgos.

## Hallazgos

Sin hallazgos Critical/High. Low, no bloqueantes:

- La evidencia de `feature_list.json` para `theme-skins` es mucho más extensa que el patrón "compacto + puntero" que usan el resto de features ya `accepted` (convención de `AGENTS.md`/memoria de presupuesto de contexto). El propio implementador dejó explícito que esperaba que el validador la ampliara en `docs/validations/theme-skins.md` y la compactara después; recomiendo que el orquestador, al persistir el verdict, recorte la entrada de `feature_list.json` a una línea + puntero a este archivo, igual que en el resto de features.
- `DESIGN.md` § "Skins visuales (temas)" → "Estado" sigue diciendo "pendiente de implementación", que ya no es exacto (el código existe y pasa el gate). Es coherente con la regla de que `DESIGN.md` es de solo lectura para el implementador y solo se edita con aprobación del propietario; no lo marco como defecto, pero el propietario/planner debería actualizar esa línea (o confirmarla como "implementado, pendiente de aprobación visual") en el mismo paso en que apruebe visualmente la skin.
- Caso negativo 6 (defer) produce el mensaje `"found 0"` en vez de reportar explícitamente la presencia de `defer`; el check sigue detectando la regresión (exit 1), solo el texto del diagnóstico podría ser más preciso si en el futuro se añade una variante con `defer` pero posición válida.

## Reglas durables del proyecto respetadas

- `styles.css`, `scripts.js`, `share.js`, `DESIGN.md` intactos — confirmado, no solo declarado.
- Conteos de anclas (11), botones no-ancla (3) y SVG decorativos (13) sin cambio — confirmado vía DOM real post-JS en las tres variantes.
- `CONSTRAINTS.md`/`docs/technical-discovery.md`/`docs/risks-and-open-questions.md` actualizados de forma explícita, sin debilitar ningún `MUST` existente.
- La dirección de diseño de `gta6` ya estaba aprobada por el propietario y commiteada (`ffe933e`, 2026-11-28) antes de esta implementación; el código transcribe esos valores sin inventar ninguno.

## Base de aceptación

- **Cerrado:** validación técnica independiente completa y verde.
- **Pendiente, bloqueante para `accepted` (owner-dependent, no fabricable):** aprobación visual explícita del propietario (Fahed Hermoza) de la piel `gta6` en móvil y escritorio. Hasta que esa aprobación se registre, la feature permanece en `passing`.

---

## Ronda 2 — Ampliación: fondo fotográfico + tarjeta translúcida (2026-11-28)

- **Alcance de esta ronda:** valida de forma independiente la ampliación descrita en PROGRESS.md Session 076 (fondo `background-wide.jpg`/`background-tall.jpg` + `.card` translúcida con `backdrop-filter`), implementada por el orquestador en vivo con el propietario tras dos fallos de infraestructura de un agente `implementer`. No repite en detalle lo ya validado en la Ronda 1 (motor + skin sin fotos); ver sección anterior.
- **Verdict del `feature-validator` (independiente, técnico) para esta ampliación:** `accept`, con un hallazgo Medium no bloqueante (ver abajo) sobre un gap preexistente del gate de scoping, no introducido por esta ampliación.
- **Verdict global de aceptación:** sigue `block` — **exclusivamente por la aprobación visual externa pendiente del propietario** sobre el resultado final (fondo + vidrio) en móvil y escritorio. No marcar `accepted` hasta cerrarla.

### Verificado de forma independiente (reproducido, no solo leído del reporte)

1. **`styles.css`/`scripts.js`/`share.js` intactos:** `git diff --stat -- styles.css scripts.js share.js` vacío. Confirmado.
2. **14 tokens de `themes.gta6.colors`:** comparación manual línea por línea de `DESIGN.md` (líneas 130-150) contra `themes/gta6.css` (líneas 11-24): los 14 pares coinciden byte a byte. El gate (`./init.sh`) los confirma también: `DESIGN.md themes.gta6.colors match themes/gta6.css tokens (14/14)`. Ningún token cambió con esta ampliación (solo se agregaron `backgroundImages`/`cardTranslucency` al front-matter y `background-color`/`backdrop-filter`/`background-image` al CSS, como se esperaba).
3. **JPEGs reales:** `file` y `PIL.Image.open` confirman `themes/gta6/background-wide.jpg` (1280×720, JPEG real) y `background-tall.jpg` (562×1000, JPEG real), ambos no vacíos. Las rutas de `DESIGN.md` § `themes.gta6.backgroundImages.wide`/`.tall` (`themes/gta6/background-wide.jpg`/`background-tall.jpg`) coinciden exactamente con los `url(...)` referenciados en `themes/gta6.css`.
4. **Check de `init.sh` que resuelve `url(...)` contra archivos reales — probado con un caso negativo propio:** en una copia temporal fuera del repo (`rsync --exclude=.git` a un directorio del scratchpad, borrada al terminar; repo real intacto confirmado con `git status --porcelain` antes/después), vacié `themes/gta6/background-tall.jpg` (`: > archivo`). `./init.sh` → **`exit 1`**, mensaje exacto `"Harness status: FAILED - themes/gta6/background-tall.jpg is empty"`. El check funciona de verdad, no es un placeholder.
5. **Chequeo de scoping ampliado para `@media` — probado con varios casos propios:**
   - `@media (min-width: 1px) { :root { --color-primary: red; } }` (multilínea) → detectado, `exit 1`, `"rule not scoped to [data-theme=\"gta6\"]: :root {"`.
   - La misma regla **minificada en una sola línea física** (`@media (min-width: 1px) { :root { --color-primary: red; } }` sin saltos de línea) → también detectado, `exit 1`, mismo mensaje. Confirma que la normalización (forzar salto de línea tras cada `{`/`}`) funciona como describe el comentario del propio `init.sh` y el Scenario 12 del spec.
   - `@media (min-width: 1px) { .card { background: red; } }` (selector de clase sin el atributo, dentro de `@media`) → también detectado, `exit 1`, `"rule not scoped to [data-theme=\"gta6\"]: .card {"`.
   - **Hallazgo real (Medium, no bloqueante, preexistente — no introducido por el soporte de `@media` de esta ampliación):** probé además una lista de selectores separados por coma: `[data-theme="gta6"], :root { --color-primary: red; }`. El gate la deja pasar (**`exit 0`**, sin ningún `FAILED`), porque el check de scoping solo compara el *prefijo* de la línea contra el patrón `[data-theme="gta6"]*` (case `\[data-theme=\"gta6\"\]*`) y no analiza cada selector de una lista separada por comas. Esto significa que una regla como `[data-theme="gta6"], .algo-sin-escopar { ... }` pasaría el gate sin ser detectada como "no escopeada", violando literalmente la regla de `CONSTRAINTS.md` ("no unscoped class selector"). **Impacto real en esta app, hoy:** bajo — `themes/gta6.css` solo se carga vía el `<link>` que `theme.js` inyecta cuando `data-theme="gta6"` ya está fijado en `<html>`, así que `:root` y `[data-theme="gta6"]` apuntan al mismo elemento en la práctica actual, y no hay una ruta de carga que exponga este archivo fuera de ese estado. Pero el gate existe precisamente para hacer esa invariante verificable sin depender de ese razonamiento indirecto, y hoy no la cierra para selectores en lista. No estaba cubierto por el Scenario 12 del spec (que solo prueba `:root` solo y la variante minificada, no listas de selectores) ni por los casos negativos ya documentados en `feature_list.json`/PROGRESS.md.
   - Los tres primeros casos se revirtieron con una copia de respaldo (`cp ... .bak`) y se confirmó `git status --porcelain` limpio en el repo real en todo momento; el repo real nunca se tocó.
6. **Estimación de contraste real — reproducida de forma independiente con método propio (no solo repetida la del orquestador):** capturé mis propias screenshots (`Google Chrome --headless=new --screenshot`) de `/?theme=gta6` en 1280×800 y 390×844, serví el sitio en un puerto propio (`python3 -m http.server 3799`, detenido y puerto confirmado libre al terminar). Con Pillow, localicé los bordes reales de `.card` por detección de salto de color (no asumidos), excluí píxeles de texto/iconos (para no contaminar la medición con un falso "contraste 1:1 contra sí mismo") y escaneé franjas de margen interiores de `.card` sin texto (encima del header, a los lados del avatar, entre filas de botones, al pie). Resultado: **peor caso real en escritorio `on-surface` 10.84:1 / `on-surface-variant` 6.03:1; peor caso real en móvil `on-surface` ≈ alto / `on-surface-variant` 6.34:1** — ambos cómodamente ≥4.5:1 y del mismo orden de magnitud que lo reportado por el orquestador (desktop 10.31:1/5.73:1; móvil 13.73:1/7.63:1). **Conclusión: mi medición independiente es consistente con la del orquestador** (mismo rango, misma conclusión: ningún punto muestreado cae por debajo de 4.5:1), con diferencias numéricas esperables por usar puntos de muestreo y una metodología distintos. Nota metodológica propia: un primer escaneo ingenuo (grilla completa del área de la tarjeta sin excluir texto, y con un bbox de tarjeta mal estimado en móvil) produjo lecturas falsas de contraste 1.0:1 y 4.33:1 — ambas eran artefactos (comparar un píxel de texto contra sí mismo, y muestrear fuera del borde real de la tarjeta en la foto de fondo) que corregí antes de reportar el resultado final; lo dejo explícito porque confirma que esta clase de medición pixel-based es sensible a errores de método y hay que validar el bounding box antes de confiar en un mínimo.
7. **Navegador real en anchos por debajo de 485px (cierra la limitación que el orquestador declaró no poder probar en su sesión):** sin herramienta MCP de navegador disponible, controlé Chrome headless directamente por CDP (`--remote-debugging-port`, `Emulation.setDeviceMetricsOverride`) desde un venv aislado del scratchpad (`websocket-client`+`requests`, fuera del repo). Probé `/?theme=gta6` en **320×844, 360×844, 375×844, 390×844 y 480×844** (los cinco anchos reales que el orquestador no pudo repetir en su sesión por el límite de ventana de su Chrome), más `/` y `/?theme=gta6` en 1280×800 y `/?theme=basura` en 390×844. En los ocho casos: `document.documentElement.scrollWidth === clientWidth` y `body.scrollWidth === clientWidth` (sin overflow horizontal), 11 anclas/3 botones/13 SVG idénticos, consola **0 mensajes**, `canonical`/`og:url` exactamente `https://fahed-hermoza-card.fahedhermoza.workers.dev/` sin `?theme` en todos los casos (incluida la variante con la skin activa), `data-theme`/`<link href="themes/...">` presentes solo cuando `?theme=gta6` es válido. Confirmé además, por `Network.responseReceived`, que en **retrato (320×844)** se solicita y responde 200 `themes/gta6/background-tall.jpg`, y en **apaisado (844×390)** se solicita y responde 200 `themes/gta6/background-wide.jpg` — la selección por `orientation` funciona en la práctica, no solo en el CSS.
8. **`./init.sh` completo, ejecutado por mí:** `exit 0`, **153 `[ok]`, 0 `[warn]`, 0 `[FAILED]`**, incluyendo `Design conformance checks:` (`visual/DESIGN.html` en sync tras regenerarlo yo mismo con `python3 scripts/build_design_html.py` — no hubo diff adicional, confirma que ya estaba sincronizado), los 10/10 pares de contraste de la skin y los dos nuevos checks de fondo fotográfico/drift.

### Hallazgos de esta ronda

- **Medium, no bloqueante, no introducido por esta ampliación:** el check de scoping de `init.sh` (sección "Theme skins checks:", punto 2) no detecta selectores no escopeados cuando aparecen en una **lista separada por comas** después de un primer selector válido (`[data-theme="gta6"], :root { ... }` pasa el gate). Ver reproducción en el punto 5 de arriba. **Recomendación (no bloqueante para esta feature, sí para endurecer el gate):** antes de clasificar una línea candidata a selector, dividirla por `,` y exigir que **cada** segmento resultante comience con `[data-theme="gta6"]`, en vez de solo mirar el primer segmento/el string completo. Verificación tras el fix: repetir exactamente el caso `[data-theme="gta6"], :root { ... }` de este informe y confirmar `exit 1`.
- Ningún otro hallazgo Critical/High/Medium en esta ronda. Los hallazgos Low de la Ronda 1 (evidencia de `feature_list.json` muy extensa; "Estado" de `DESIGN.md` desactualizado hasta entonces, ya corregido en esta ampliación; mensaje de diagnóstico del caso `defer`) siguen aplicando como estaban, sin cambios.

### Base de aceptación (actualizada tras esta ronda)

- **Cerrado:** validación técnica independiente de la ampliación (fondo fotográfico + tarjeta translúcida), con un hallazgo Medium no bloqueante documentado arriba (gap preexistente del gate de scoping, recomendado para un endurecimiento futuro, no achacable a este cambio ni a esta skin).
- **Pendiente, bloqueante para `accepted` (owner-dependent, no fabricable):** aprobación visual explícita del propietario (Fahed Hermoza) del resultado final —fondo fotográfico + tarjeta de vidrio— en móvil y escritorio. Hasta que esa aprobación se registre, la feature permanece en `passing`.

### Fix aplicado al hallazgo Medium (orquestador, post-validación)

El hallazgo del punto "Hallazgos de esta ronda" se corrigió de inmediato: el loop de scoping de `init.sh` ahora separa la lista de selectores de cada línea candidata por `,` y exige que **cada** segmento (no solo el primero) comience con `[data-theme="gta6"]`. Verificación exacta del repair recomendado por el validador: repetí el caso `[data-theme="gta6"], :root { ... }` en una copia temporal fuera del repo (`rsync --exclude=.git`, borrada al terminar; repo real intacto confirmado con `git status --porcelain` antes/después) → ahora `exit 1`, `"FAILED - themes/gta6.css rule not scoped to [data-theme=\"gta6\"]: [data-theme=\"gta6\"], :root {"`. Reconfirmé `./init.sh` sobre el `themes/gta6.css` real (sin el selector inyectado): exit `0`, **153 `[ok]`, 0 `[FAILED]`**, sin cambio de resultado. Outcome: **fixed**.
