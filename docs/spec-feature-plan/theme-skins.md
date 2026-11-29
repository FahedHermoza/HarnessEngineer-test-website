# Plan — Skins visuales por fecha/tema (motor + skin GTA6)

## Context

La Tarjeta digital es un sitio **estático** (un solo `index.html`, un `styles.css`,
JS vanilla; sin framework, sin build, desplegado como static assets en Cloudflare
Workers). Hoy tiene una sola paleta hardcodeada en el `:root` de `styles.css`.

El propietario quiere poder **tematizar la apariencia** en fechas/campañas
(Halloween, Navidad, un videojuego como GTA6) **sin tocar la estructura ni la
experiencia de navegación**: una "skin" = capa puramente visual sobre el diseño
actual. Debe ser fácil alternar entre el estado básico y una skin.

Decisiones ya tomadas con el propietario:
- **Activación: parámetro de URL** (`?theme=gta6`). Sin toggle visible, sin config
  en HTML, sin activación por fecha. Base = estado por defecto; la skin se aplica
  solo cuando la URL lleva el parámetro.
- **Alcance de esta entrega: el motor de temas + una skin GTA6** como prueba de
  concepto end-to-end.
- **Fidelidad GTA6: CSS ligero inspirado** (gradientes neón, glow, paleta Miami
  sobre el layout actual). Sin fotos pesadas nuevas.
- **Skins como módulos independientes:** cada skin es su propio archivo que **no
  toca el módulo base** (`styles.css`/`index.html` quedan intactos salvo una línea
  de script).
- **Tarjeta GTA6: variante oscura (fiel al mockup)** — fondo dusk + tarjeta oscura
  + texto claro + gradientes/glow neón (no la tarjeta clara con acentos).

Resultado esperado: visitar `/` muestra la tarjeta normal; visitar `/?theme=gta6`
muestra la misma tarjeta (misma estructura, mismos enlaces, mismo comportamiento)
con la piel GTA6. Quitar el parámetro vuelve a básico.

## Enfoque (encaja con la arquitectura de tokens existente)

El `:root` de `styles.css` ya concentra **todos** los colores/tipografía como CSS
custom properties que los componentes consumen con `var(--...)`. Una skin es, por
tanto, un bloque que **re-declara solo los tokens visuales** bajo un selector
`[data-theme]`, más unas pocas reglas decorativas scopeadas. El HTML (DOM,
anclas, orden de foco) **no cambia**.

**Cada skin es un módulo independiente que NO toca el módulo base.** El `styles.css`
base queda intacto; la skin vive en su propio archivo `themes/<id>.css` (+ sus
assets en `themes/<id>/` si los tuviera) y se carga **bajo demanda**. Añadir o
quitar una skin es un drop-in: un archivo nuevo + una entrada en la allowlist.

Tres piezas:

1. **Atributo `data-theme`** en `<html>`. Ausente = básico. Un JS mínimo lee
   `?theme=` y hace `document.documentElement.dataset.theme = <valor validado>`.
2. **Módulo de skin propio — `themes/gta6.css`** (archivo nuevo, separado). Contiene
   `[data-theme="gta6"] { ... }` que re-declara tokens de color/tipografía + reglas
   decorativas scopeadas (`[data-theme="gta6"] .page`, `[data-theme="gta6"] .card`,
   etc.). `theme.js` **inyecta su `<link>` solo cuando** `?theme=gta6` está presente,
   así el visitante base no descarga nada extra. Como todas las reglas están
   scopeadas a `[data-theme="gta6"]`, el archivo es **inerte** mientras el atributo
   no esté puesto. **No se toca** ningún token estructural (spacing, radios,
   geometría de `.card`, tap targets) → estructura y navegación intactas. `:root` y
   `styles.css` **no se editan**.
3. **Documentación + gate**: la paleta de la skin se declara primero en `DESIGN.md`
   (fuente de verdad) y `init.sh` se **extiende** (sin debilitar nada existente)
   para validar los tokens y el contraste de la skin **leyendo `themes/gta6.css`**
   (no `styles.css`). Al vivir en otro archivo, no hay riesgo de deriva en el
   conformance base — la separación es total.

### Por qué por URL es seguro frente al gate de publicación

`CONSTRAINTS.md` prohíbe query strings en el target canonical/og/compartir. El
`?theme` es solo un parámetro de **lectura local** para renderizar; nunca debe
filtrarse al canonical. `share.js` y `scripts.js` ya usan
`link[rel="canonical"].href` / una constante `CANONICAL_URL` fija — **no se
modifican**, así que compartir/QR siguen apuntando a la URL limpia. El plan
mantiene esa separación.

## Archivos a modificar

### 1. Decisión de diseño primero — `DESIGN.md` (fuente de verdad, se edita ANTES del CSS)
`CONSTRAINTS.md` exige que todo valor visual nuevo se refleje primero aquí.
- Añadir una sección nueva en el front-matter para temas. Es una clave de nivel
  superior **separada** del bloque `colors:` base; el awk actual del gate solo
  parsea el `colors:` base y se detiene en la siguiente clave no indentada, así que
  esto **no** genera falsos fallos en el check existente.
- **Paleta propuesta `themes.gta6` (dark-card Miami Nights, contraste AA verificado):**
  ```yaml
  themes:
    gta6:
      description: Miami Nights neon skin (synthwave magenta/cian, tarjeta oscura)
      reference: docs/design/concepts/gta6-miami-nights.png   # inspiration
      colors:
        background: '#120a2b'              # page dusk
        surface: '#1c1140'                 # tarjeta oscura
        surface-container-low: '#2a1c55'   # botón neutro / círculos quick-action
        on-surface: '#f4f1ff'              # nombre / texto principal
        on-surface-variant: '#bcb0e6'      # handle / tagline / footer
        primary: '#4fe3ff'                 # icono quick-action + texto save-contact (cian)
        accent: '#ff63c4'                  # anillo de foco (hot pink)
        border: '#3a2a70'
        gradient-1: '#2b2a8f'
        gradient-2: '#4b2a95'
        gradient-3: '#6b249a'
        gradient-4: '#8f1f8f'
        gradient-5: '#b01a66'
        error: '#ffb4ab'
  ```
- **Contrastes calculados (WCAG, rest / hover `brightness(1.03)`), todos ≥4.5:1:**
  - etiquetas `#ffffff` sobre gradient-1..5: 11.5/10.2/9.0/7.6/6.6 (hover ≥6.3)
  - on-surface sobre surface: 15.7 · on-surface-variant: 8.7
  - primary (cian) sobre container: 9.9 (hover 9.7) · sobre surface: 11.4
  - accent (foco) sobre surface: 6.5 (umbral UI ≥3.0)
- **Nota de diseño:** los gradientes son **profundos a propósito** (el texto blanco
  exige luminancia baja). El "neón" NO viene del relleno del botón sino del **glow**
  (`box-shadow`), los acentos cian/magenta y el fondo de `.page` con gradiente dusk.
  Si se quiere más vibración se pueden subir los gradientes hacia ~4.6:1, perdiendo
  margen de seguridad. Es una **tarjeta oscura con texto claro**, así que TODOS los
  pares de texto se recalcularon sobre el nuevo `surface` (hechos arriba).
- Añadir también una sección narrativa breve describiendo la skin como capa visual
  (qué tokens cambia, qué NO cambia: estructura, orden, tap targets, contraste AA).

### 2. Regenerar el espejo — `visual/DESIGN.html`
`init.sh` falla si `visual/DESIGN.html` está desincronizado de `DESIGN.md`. Tras
editar `DESIGN.md`, correr `python3 scripts/build_design_html.py` y, si el
generador no contempla la sección `themes:`, **extender `scripts/build_design_html.py`**
para que `--check` siga verde (renderizar o al menos tolerar la nueva sección).

### 3. `index.html` (cambio mínimo: una sola línea de script)
- Añadir `theme.js` (preferiblemente en `<head>` para reducir FOUC; ver nota en
  `theme.js`). Es mejora progresiva: sin JS, no hay skin (degrada a básico).
- **No** se linkea `themes/gta6.css` de forma estática aquí: lo inyecta `theme.js`
  bajo demanda, así el visitante base no lo descarga. El módulo base de la página
  (DOM, `styles.css`, anclas, orden de foco) queda intacto.
- No se añade ningún control visible → **no cambia** el conteo de anclas/botones
  del gate de accesibilidad (sigue 11 anclas + 3 botones).

### 4. `theme.js` (nuevo, JS vanilla, dependency-free, patrón igual a `scripts.js`)
IIFE `"use strict"`, solo `addEventListener`/APIs nativas, sin inline handlers.
Lógica mínima:
- Leer `new URLSearchParams(location.search).get('theme')`.
- **Validar contra una allowlist** (`['gta6']`) — nunca asignar texto arbitrario
  del usuario al atributo ni construir rutas de archivo con él; si no está en la
  lista, no hacer nada (queda básico).
- `document.documentElement.setAttribute('data-theme', value)` e **inyectar el
  módulo de la skin**: crear un `<link rel="stylesheet" href="themes/<value>.css">`
  en `<head>` (ruta derivada del valor ya validado contra la allowlist).
- **FOUC:** para minimizar el parpadeo base→skin, `theme.js` debe correr temprano
  (script en `<head>`, o inline mínimo que fija `data-theme` + inyecta el link antes
  de pintar). Un flash breve en un deep-link `?theme=` es aceptable; mantenerlo
  mínimo.
- (Opcional, a confirmar en implementación) recordar la última skin en
  `localStorage` para que sobreviva navegación dentro del sitio. Mantenerlo mínimo.

### 5. `themes/gta6.css` (archivo NUEVO — el módulo de skin; `styles.css` NO se toca)
- `styles.css` y su `:root` quedan **intactos** → conformance base sigue verde.
- Todo el CSS de la skin scopeado a `[data-theme="gta6"]`, usando la paleta del
  punto 1:
  ```css
  [data-theme="gta6"] {
    --color-background: #120a2b;
    --color-surface: #1c1140;
    --color-surface-container-low: #2a1c55;
    --color-on-surface: #f4f1ff;
    --color-on-surface-variant: #bcb0e6;
    --color-primary: #4fe3ff;
    --color-accent: #ff63c4;
    --color-border: #3a2a70;
    --color-gradient-1: #2b2a8f;
    --color-gradient-2: #4b2a95;
    --color-gradient-3: #6b249a;
    --color-gradient-4: #8f1f8f;
    --color-gradient-5: #b01a66;
    --color-error: #ffb4ab;
    /* solo tokens visuales; NADA estructural */
  }
  [data-theme="gta6"] .page { background: <dusk/gradiente Miami>; }
  [data-theme="gta6"] .card { box-shadow: <neon glow>; border-color: ...; }
  /* detalles decorativos scopeados: glow en botones, acentos cian/magenta */
  ```
- Respetar `@media (prefers-reduced-motion: reduce)`: la skin no añade animaciones
  nuevas (el gate lo vigila). Glow estático, no parpadeos.
- Mantener invariantes responsive (sin `overflow-x`, misma fórmula de ancho de
  `.card`, `height:48px` de enlaces, tap targets 44×44).

### 6. `init.sh` — extender el gate (sin debilitar lo existente)
Añadir una sección nueva (p. ej. "Theme skins checks:") que:
- Verifique que cada token declarado en `themes.gta6.colors` de `DESIGN.md` existe
  en el bloque `[data-theme="gta6"]` de **`themes/gta6.css`** y coincide (mismo
  espíritu que el conformance base, scopeado al módulo de la skin).
- Recalcule/verifique el contraste de los pares críticos de la skin
  (etiquetas blancas sobre cada `gradient-N` de la skin, texto sobre fondo de la
  skin) ≥4.5:1 — reutilizar el helper de ratio que ya usa el gate de contraste
  base (~`init.sh:1038`).
- Verifique que `theme.js` existe, es dependency-free y usa allowlist (grep de
  patrón, como ya se hace con `scripts.js`).
- **No** tocar, reordenar ni debilitar los checks de accesibilidad, responsive,
  conformance base ni publicación existentes.

### 7. Convenciones de tracking del proyecto
- `feature_list.json`: añadir una entrada nueva al final del array siguiendo el
  schema exacto (id p. ej. `theme-skins`, `area: "design-system"` o nueva
  `"theming"`, `depends_on: ["design-tokens", ...]`, `status` progresando
  `not_started`→`passing`→`accepted`, `verification`, `evidence` compacto con
  puntero a `docs/validations/theme-skins.md`).
- `docs/specs/theme-skins.md`: spec de la feature.
- `docs/validations/theme-skins.md`: registro de validación.
- `PROGRESS.md`: nueva entrada en `## Session Log` (respetando el tope de 3
  sesiones + archivado) y actualizar `## Current Verified State`.
- Regenerar `visual/harness-status.html` si corresponde (espejo de
  `feature_list.json`).

## Extensibilidad futura (gratis con este diseño)

Gracias al diseño modular, añadir Halloween/Navidad luego es un **drop-in** que no
toca ni `styles.css` ni los otros módulos de skin: (a) un bloque `themes.<id>` en
`DESIGN.md`, (b) un archivo nuevo `themes/<id>.css`, (c) el `<id>` en la allowlist
de `theme.js`, (d) extender la iteración del gate. El motor no cambia. La
activación automática por fecha se podría sumar después en `theme.js` sin tocar CSS.

## Verificación (end-to-end)

1. **Gate:** `./init.sh` en verde (conformance base intacto + nuevos checks de la
   skin: tokens, contraste, `theme.js`).
2. **Visual en navegador** (matriz de 8 anchos 320–1280, herramientas MCP de Chrome):
   - `/` → tarjeta básica sin cambios (regresión visual).
   - `/?theme=gta6` → skin aplicada; verificar estructura, orden de foco, anclas y
     comportamiento idénticos; sin scroll horizontal; tap targets ≥44×44.
   - `/?theme=basura` (valor fuera de allowlist) → queda básico, sin errores en
     consola.
   - Con JS deshabilitado → siempre básico (degradación correcta).
3. **Contraste real:** medir con Lighthouse/axe que la skin mantiene AA (≥4.5:1) en
   texto e íconos, incluido el estado hover/focus.
4. **No fuga de query string:** confirmar que compartir/QR siguen usando la URL
   canónica limpia (sin `?theme`) — revisar que `share.js`/`scripts.js` no se
   tocaron.
5. **Aprobación visual del propietario** de la skin GTA6 antes de marcar la feature
   `accepted` (igual que el resto de features con UI).
