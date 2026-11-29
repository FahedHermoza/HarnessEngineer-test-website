#!/usr/bin/env python3
"""Generate visual/DESIGN.html from DESIGN.md (durable mirror; see AGENTS.md).

Shows only a live preview (iframe of index.html) and a color palette
generated from DESIGN.md's frontmatter `colors:` block. The rest of
DESIGN.md's content lives in DESIGN.md itself; this page does not duplicate it.

Usage:
  python3 scripts/build_design_html.py          # (re)writes visual/DESIGN.html
  python3 scripts/build_design_html.py --check  # exit 1 if visual/DESIGN.html is stale
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN_MD = ROOT / "DESIGN.md"
DESIGN_HTML = ROOT / "visual" / "DESIGN.html"


def split_frontmatter(text):
    if not text.startswith("---\n"):
        return "", text
    end = text.find("\n---\n", 4)
    if end == -1:
        return "", text
    frontmatter = text[4:end]
    body = text[end + 5:]
    return frontmatter, body


def frontmatter_title(frontmatter):
    name = re.search(r"^name:\s*(.+)$", frontmatter, re.MULTILINE)
    return name.group(1).strip() if name else "Design Direction"


def parse_colors(frontmatter):
    block = re.search(r"^colors:[ \t]*\n((?:[ \t]+\S.*\n?)+)", frontmatter, re.MULTILINE)
    if not block:
        return []
    tokens = []
    for line in block.group(1).splitlines():
        m = re.match(r"^[ \t]+([A-Za-z0-9_-]+):\s*'?(#[0-9A-Fa-f]{3,8})'?", line)
        if m:
            tokens.append((m.group(1), m.group(2)))
    return tokens


def parse_themes(frontmatter):
    """Parse the top-level `themes:` key (independent of the base `colors:`
    block, see DESIGN.md). Each `themes.<id>.colors` sub-block is rendered as
    its own palette; non-color keys (contrastRatios, backgroundImages, etc.)
    are naturally skipped because their values are not `#hex` strings."""
    block = re.search(r"^themes:[ \t]*\n((?:[ \t]+\S.*\n?)+)", frontmatter, re.MULTILINE)
    if not block:
        return []
    body = block.group(1)
    theme_starts = list(re.finditer(r"^  ([A-Za-z0-9_-]+):[ \t]*\n", body, re.MULTILINE))
    themes = []
    for i, m in enumerate(theme_starts):
        theme_id = m.group(1)
        start = m.end()
        end = theme_starts[i + 1].start() if i + 1 < len(theme_starts) else len(body)
        theme_body = body[start:end]
        desc_m = re.search(r"^ {4}description:[ \t]*(.+)$", theme_body, re.MULTILINE)
        description = desc_m.group(1).strip().strip('"').strip("'") if desc_m else ""
        colors_m = re.search(r"^ {4}colors:[ \t]*\n((?:[ \t]+\S.*\n?)+)", theme_body, re.MULTILINE)
        tokens = []
        if colors_m:
            for line in colors_m.group(1).splitlines():
                cm = re.match(r"^[ \t]+([A-Za-z0-9_-]+):\s*'?(#[0-9A-Fa-f]{3,8})'?", line)
                if cm:
                    tokens.append((cm.group(1), cm.group(2)))
        themes.append({"id": theme_id, "description": description, "colors": tokens})
    return themes


def color_swatches_html(color_tokens):
    chips = []
    for name, hexval in color_tokens:
        chips.append(
            '<div class="design-doc__swatch">'
            f'<span class="design-doc__swatch-color" aria-hidden="true" style="background:{hexval}"></span>'
            f'<span class="design-doc__swatch-label"><code>{name}</code><br>{hexval}</span>'
            "</div>"
        )
    return "".join(chips)


def themes_section_html(themes):
    if not themes:
        return ""
    blocks = []
    for theme in themes:
        theme_id = html.escape(theme["id"], quote=False)
        description = html.escape(theme["description"], quote=False)
        blocks.append(
            '<div class="design-doc__theme">'
            f'<h3><code>?theme={theme_id}</code></h3>'
            f'<p>{description}</p>'
            '<div class="design-doc__preview">'
            f'<iframe src="../index.html?theme={theme_id}" '
            f'title="Vista previa de la Tarjeta con ?theme={theme_id} activo" loading="lazy"></iframe>'
            f'<p class="design-doc__preview-caption">Vista previa en vivo con <code>?theme={theme_id}</code> '
            "activo (mismo index.html, mismo iframe que arriba); requiere servir el sitio "
            "(<code>file://</code> puede no cargarlo).</p>"
            "</div>"
            f'<div class="design-doc__swatches">{color_swatches_html(theme["colors"])}</div>'
            "</div>"
        )
    theme_ids = ", ".join(f"<code>{html.escape(t['id'], quote=False)}</code>" for t in themes)
    return (
        "<h2>Temas / Skins visuales</h2>"
        "<p>Capa visual opcional, activada agregando <code>?theme=&lt;id&gt;</code> a la URL "
        f"de la Tarjeta (p. ej. <code>/?theme={html.escape(themes[0]['id'], quote=False)}</code>). "
        "Sin el parámetro, o con un valor fuera de la allowlist de <code>theme.js</code>, se "
        "muestra siempre la Tarjeta básica. Temas declarados en <code>DESIGN.md</code> hoy: "
        f"{theme_ids}.</p>"
        + "".join(blocks)
    )


PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{title} — preview</title>
    <link rel="icon" href="data:,">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap">
    <link rel="stylesheet" href="../styles.css">
    <style>
      body {{
        background: var(--color-background);
        color: var(--color-on-surface);
        font-family: var(--font-family-base);
        margin: 0;
      }}
      .design-doc {{
        max-width: 48rem;
        margin: 0 auto;
        padding: var(--space-xl) var(--space-gutter) calc(var(--space-xl) * 2);
      }}
      .design-doc__eyebrow {{
        font-size: var(--text-label-sm-font-size);
        font-weight: var(--text-label-sm-font-weight);
        line-height: var(--text-label-sm-line-height);
        letter-spacing: var(--text-label-sm-letter-spacing);
        text-transform: uppercase;
        color: var(--color-primary);
      }}
      .design-doc h1 {{
        font-size: var(--text-headline-lg-font-size);
        font-weight: var(--text-headline-lg-font-weight);
        line-height: var(--text-headline-lg-line-height);
        letter-spacing: var(--text-headline-lg-letter-spacing);
        margin: var(--space-xs) 0 var(--space-xl);
      }}
      .design-doc h2 {{
        font-size: var(--text-headline-md-font-size);
        font-weight: var(--text-headline-md-font-weight);
        line-height: var(--text-headline-md-line-height);
        letter-spacing: var(--text-headline-md-letter-spacing);
        border-top: 1px solid var(--color-border);
        margin-top: var(--space-xl);
        padding-top: var(--space-lg);
      }}
      .design-doc p {{
        font-size: var(--text-body-md-font-size);
        line-height: var(--text-body-md-line-height);
        color: var(--color-on-surface-variant);
      }}
      .design-doc code {{
        background: var(--color-surface-container-low);
        color: var(--color-primary);
        border-radius: var(--radius-sm);
        padding: 0.1em 0.35em;
        font-size: 0.92em;
      }}
      .design-doc__preview {{
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: var(--space-sm);
        margin: var(--space-md) 0 var(--space-xl);
      }}
      .design-doc__preview iframe {{
        width: 420px;
        max-width: 100%;
        height: 860px;
        border: 1px solid var(--color-border);
        border-radius: var(--radius-lg);
        background: var(--color-background);
      }}
      .design-doc__preview-caption {{
        font-size: var(--text-body-sm-font-size);
        color: var(--color-on-surface-variant);
        text-align: center;
        max-width: 38rem;
      }}
      .design-doc__swatches {{
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(9rem, 1fr));
        gap: var(--space-sm);
        margin: var(--space-md) 0;
      }}
      .design-doc__swatch {{
        display: flex;
        align-items: center;
        gap: var(--space-sm);
        border: 1px solid var(--color-border);
        border-radius: var(--radius-sm);
        padding: var(--space-xs);
      }}
      .design-doc__swatch-color {{
        display: block;
        width: 2rem;
        height: 2rem;
        flex-shrink: 0;
        border-radius: var(--radius-sm);
        border: 1px solid var(--color-border);
      }}
      .design-doc__swatch-label {{
        font-size: var(--text-body-sm-font-size);
        line-height: 1.3;
      }}
      .design-doc__theme {{
        margin-top: var(--space-lg);
      }}
      .design-doc__theme h3 {{
        font-size: var(--text-body-md-font-size);
        font-weight: 700;
        margin: 0 0 var(--space-xs);
      }}
    </style>
  </head>
  <body>
    <main class="design-doc">
      <p class="design-doc__eyebrow">DESIGN.md — preview</p>
      <h1>{title}</h1>

      <h2>Vista previa en vivo</h2>
      <p>Renderiza el <code>index.html</code> publicado en este mismo worktree/servidor. Puede
        no reflejar aún las secciones de "Dirección del rediseño" todavía no implementadas.</p>
      <div class="design-doc__preview">
        <iframe src="../index.html" title="Vista previa en vivo de la Tarjeta digital (index.html)" loading="lazy"></iframe>
        <p class="design-doc__preview-caption">390px de ancho simulado · si se sirve este archivo
          sin servidor (<code>file://</code>), el iframe puede no cargar por restricciones del
          navegador; usa <code>python3 -m http.server</code> para verlo en vivo.</p>
      </div>

      <h2>Paleta de color</h2>
      <p>Swatches generados directamente de <code>colors:</code> en el frontmatter de
        <code>DESIGN.md</code>; ningún valor está inventado aquí. El resto del contenido de
        <code>DESIGN.md</code> (tipografía, layout, componentes, dirección del rediseño) vive
        únicamente en <code>DESIGN.md</code>.</p>
      <div class="design-doc__swatches">{color_swatches_html}</div>

      {themes_section_html}
    </main>
  </body>
</html>
"""


def build():
    text = DESIGN_MD.read_text(encoding="utf-8")
    frontmatter, _body = split_frontmatter(text)
    title = frontmatter_title(frontmatter)
    color_tokens = parse_colors(frontmatter)
    themes = parse_themes(frontmatter)
    return PAGE_TEMPLATE.format(
        title=html.escape(title, quote=False),
        color_swatches_html=color_swatches_html(color_tokens),
        themes_section_html=themes_section_html(themes),
    )


def main():
    generated = build()
    if "--check" in sys.argv[1:]:
        current = DESIGN_HTML.read_text(encoding="utf-8") if DESIGN_HTML.exists() else None
        if current != generated:
            print("FAILED - visual/DESIGN.html is stale relative to DESIGN.md; "
                  "run: python3 scripts/build_design_html.py", file=sys.stderr)
            sys.exit(1)
        print("[ok] visual/DESIGN.html matches DESIGN.md")
        return
    DESIGN_HTML.parent.mkdir(parents=True, exist_ok=True)
    DESIGN_HTML.write_text(generated, encoding="utf-8")
    print(f"wrote {DESIGN_HTML}")


if __name__ == "__main__":
    main()
