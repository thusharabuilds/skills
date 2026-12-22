"""Settings for build-child.py. Copy to wp-build/tools/child-config.py and make it yours.

The values are placeholders. The parent slugs on the left of the maps are Ipsum's; for another
parent, take them from its theme.json. Paths are relative to this file.
"""

PARENT_DIR = "../reference/ipsum"
CHILD_DIR = "../themes/acme"
PARENT_SLUG = "ipsum"
CHILD_SLUG = "acme"

# Files you edit by hand. Add one here when you start editing it, or the next run overwrites it.
HAND_BUILT = {
    "parts/header.html", "parts/footer.html", "parts/footer-wide.html", "parts/navigation-overlay.html",
    "patterns/header-default.php", "patterns/footer.php", "patterns/navigation-overlay.php",
}

# Markup to remove from every template. Ipsum pins a search bar into all of them.
STRIP = [r'\n*<!-- wp:template-part \{"slug":"search-bar"[^}]*\} /-->']

# Parent slug -> your slug
COLORS = {"base": "surface", "contrast": "ink", "accent-1": "accent", "accent-3": "ink-strong",
          "accent-5": "surface-soft", "accent-6": "line"}
COLORS_AS_BACKGROUND = {"accent-3": "dark", "contrast": "dark"}  # where the map differs for grounds
COLORS_AS_TEXT = {"base": "on-dark"}                             # and for text
FONT_SIZES = {"small": "base", "medium": "md", "large": "xl", "x-large": "xxl", "xx-large": "xxxl"}
FONT_FAMILIES = {"manrope": "heading", "archivo": "heading", "archivo-condensed": "heading",
                 "besley": "heading", "inter": "body", "stix-two-text": "body", "jetbrains-mono": "mono"}
SPACING = {"20": "20", "30": "40", "40": "60", "50": "70", "60": "80", "70": "90", "80": "100"}
SHADOWS = {"soft": "md"}


def preset(kind, slug):
    return f"var:preset|{kind}|{slug}"


def custom(path):
    return f"var(--wp--custom--{path})"


SETTINGS = {
    "appearanceTools": True,
    "useRootPaddingAwareAlignments": True,
    "layout": {"contentSize": "680px", "wideSize": "1200px"},
    "color": {
        "defaultPalette": False, "defaultGradients": False, "defaultDuotone": False, "gradients": [],
        "palette": [{"slug": s, "name": n, "color": c} for s, n, c in [
            ("surface", "Surface", "#ffffff"),
            ("surface-soft", "Surface Soft", "#f4f4f4"),
            ("ink", "Ink", "#222222"),
            ("ink-muted", "Ink Muted", "#5a5a5a"),
            ("ink-strong", "Ink Strong", "#111111"),
            ("dark", "Dark", "#111111"),
            ("on-dark", "On Dark", "#ffffff"),
            ("on-dark-muted", "On Dark Muted", "#cccccc"),
            ("accent", "Accent", "#0a58ca"),
            ("accent-hover", "Accent Hover", "#084298"),
            ("line", "Line", "#dddddd"),
        ]],
    },
    "typography": {
        "defaultFontSizes": False,
        "fluid": {"minViewportWidth": "360px", "maxViewportWidth": "1280px"},
        # Self-hosted: add "fontFace": [{"fontFamily", "fontStyle", "fontWeight": "100 900",
        #   "fontDisplay": "swap", "src": ["file:./assets/fonts/….woff2"]}] to each family.
        "fontFamilies": [
            {"slug": "heading", "name": "Heading", "fontFamily": "system-ui, sans-serif"},
            {"slug": "body", "name": "Body", "fontFamily": "system-ui, sans-serif"},
            {"slug": "mono", "name": "Monospace", "fontFamily": "ui-monospace, Menlo, Consolas, monospace"},
        ],
        # Fixed for reading text, fluid from headings up.
        "fontSizes": [{"slug": s, "name": n, "size": z, "fluid": {"min": f, "max": z} if f else False} for s, n, z, f in [
            ("base", "Base", "1rem", None),
            ("md", "Medium", "1.125rem", None),
            ("lg", "Large", "1.25rem", "1.125rem"),
            ("xl", "X-Large", "1.5625rem", "1.3125rem"),
            ("xxl", "2X-Large", "1.9375rem", "1.5rem"),
            ("xxxl", "3X-Large", "2.4375rem", "1.9375rem"),
            ("display", "Display", "3.8125rem", "2.4375rem"),
        ]],
    },
    "spacing": {
        "defaultSpacingSizes": False,
        "spacingSizes": [{"slug": s, "name": n, "size": z} for s, n, z in [
            ("10", "1", "0.25rem"), ("20", "2", "0.5rem"), ("30", "3", "0.75rem"), ("40", "4", "1rem"),
            ("50", "5", "clamp(1.25rem, 1.152rem + 0.435vw, 1.5rem)"),
            ("60", "6", "clamp(1.5rem, 1.304rem + 0.87vw, 2rem)"),
            ("70", "7", "clamp(2rem, 1.609rem + 1.739vw, 3rem)"),
            ("80", "8", "clamp(2.5rem, 1.913rem + 2.609vw, 4rem)"),
            ("90", "9", "clamp(3.5rem, 2.522rem + 4.348vw, 6rem)"),
            ("100", "10", "clamp(4rem, 2.435rem + 6.957vw, 8rem)"),
        ]],
    },
    "shadow": {"defaultPresets": False, "presets": [
        {"slug": "md", "name": "Medium", "shadow": "0 4px 12px rgb(0 0 0 / 0.08)"},
    ]},
    "custom": {  # become --wp--custom--radius--md and so on
        "radius": {"sm": "4px", "md": "8px", "lg": "12px"},
        "gutter": "clamp(1rem, 4vw, 2rem)",
        "headerHeight": "80px",
    },
}

# One button shape, written to the element (custom blocks) and to the core Button block, because
# the parent's core/button styles outrank element styles.
BUTTON = {
    "border": {"radius": custom("radius--md"), "width": "2px", "style": "solid", "color": "transparent"},
    "spacing": {"padding": {"top": preset("spacing", "30"), "bottom": preset("spacing", "30"),
                            "left": preset("spacing", "50"), "right": preset("spacing", "50")}},
    "typography": {"fontFamily": preset("font-family", "body"), "fontSize": preset("font-size", "base"),
                   "fontWeight": "600", "lineHeight": "1.15", "letterSpacing": "0", "textDecoration": "none"},
    "color": {"background": preset("color", "accent"), "text": preset("color", "on-dark")},
    ":hover": {"color": {"background": preset("color", "accent-hover"), "text": preset("color", "on-dark")}},
    # Ipsum draws a dotted border and outline on :focus, so reset both here.
    ":focus": {"color": {"background": preset("color", "accent-hover"), "text": preset("color", "on-dark")},
               "border": {"style": "solid", "width": "2px"},
               "outline": {"style": "none", "width": "0", "offset": "0", "color": "transparent"}},
    ":focus-visible": {"outline": {"color": preset("color", "accent"), "offset": "3px", "style": "solid", "width": "3px"}},
    ":active": {"color": {"background": preset("color", "accent-hover"), "text": preset("color", "on-dark")}},
}

STYLES = {
    "color": {"background": preset("color", "surface"), "text": preset("color", "ink")},
    "typography": {"fontFamily": preset("font-family", "body"), "fontSize": preset("font-size", "base"),
                   "lineHeight": "1.6"},
    "spacing": {"padding": {"left": custom("gutter"), "right": custom("gutter")}},
    "elements": {
        "link": {"color": {"text": preset("color", "accent")}},
        "button": BUTTON,
        "heading": {"color": {"text": preset("color", "ink-strong")},
                    "typography": {"fontFamily": preset("font-family", "heading"), "fontWeight": "700",
                                   "lineHeight": "1.15"}},
        "h1": {"typography": {"fontSize": preset("font-size", "display")}},
        "h2": {"typography": {"fontSize": preset("font-size", "xxxl")}},
        "h3": {"typography": {"fontSize": preset("font-size", "lg")}},
        "h4": {"typography": {"fontSize": preset("font-size", "md")}},
        "h5": {"typography": {"fontSize": preset("font-size", "base")}},
        "h6": {"typography": {"fontSize": preset("font-size", "base")}},
        "caption": {"color": {"text": preset("color", "ink-muted")},
                    "typography": {"fontSize": preset("font-size", "base")}},
    },
    "blocks": {"core/button": BUTTON},
}
