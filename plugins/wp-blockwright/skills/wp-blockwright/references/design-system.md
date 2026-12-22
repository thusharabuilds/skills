# Design system: child theme and theme.json

## Contents
- Pick the parent theme
- Why a child theme
- Token names: our own, by role
- Re-pointing the parent's styles
- Child theme recipe
- What goes in theme.json (v3)
- When a value isn't in the token set
- AGENTS.md, DESIGN.md and the design guide
- Self-hosting Google Fonts
- Site identity
- Verifying step 1

## Pick the parent theme

Any FSE block theme works. Two tested parents:

| Parent | When |
|---|---|
| **Ipsum** (default theme from WP 7.2) | New sites on WP 7.2+. Built for agents: token roles, a design-guide ability, one-line templates that delegate to patterns, its own AGENTS.md. |
| **Twenty Twenty-Five** | Sites below 7.2, or a site already on it. |

Before building on Ipsum, read its design guide so you know what each token is for:
`wp_get_ability('ipsum/get-design-guide')->execute([])` via execute-php. Read the parent's
AGENTS.md too if it ships one.

## Why a child theme

Theme updates wipe changes made in the parent, so the customized `theme.json` lives in a child.
Anything the child doesn't set comes from the parent. A style variation outside a child theme is
wiped as well, and the Create Block Theme plugin makes a standalone theme that loses parent
updates.

## Token names: our own, by role

Name tokens by role, with the same names on every site, not the parent's slugs (`base`,
`contrast`, `accent-1`). Block stylesheets then read the same everywhere, and the name says what a
colour is for. The one exception is a child theme that only changes the parent's look (see the next
section). A starting set:
- Grounds: `surface`, `surface-soft`, `surface-hover`
- Text on light grounds: `ink`, `ink-strong`, `ink-muted`
- Dark grounds: `dark`, `dark-soft`. Text on them: `on-dark`, `on-dark-muted`
- Brand: `accent`, `accent-hover`, `accent-soft`, `accent-strong`
- Borders: `line`. Add others as the design needs them.

Two roles may share a hex; keep both. Font sizes `xs sm md lg xl xxl xxxl display`; families `body`, `heading`, `mono`.

**The naming trap — never name a preset after a word core uses in its own classes.** A colour
slug `text` generates `.has-text-color{color:var(--wp--preset--color--text)!important}`, and core
adds `.has-text-color` to *every* block with a custom text colour — so that one colour overrides
all of them, silently. Same risk: `background`, `link`, `border`.

**Preset slugs: pure letters or pure digits, never mixed.** A slug like `2xl` breaks silently:
WP kebab-cases the emitted variable (`--wp--preset--font-size--2-xl`) but translates
`var:preset|font-size|2xl` literally — a dead variable, sizes fall back. Use `xxl`/`xxxl`.

## Re-pointing the parent's styles

A child preset array (palette, font sizes, families, spacing) **replaces** the parent's, so every
parent style, template and pattern that names a parent slug loses its look.

**If the site keeps the parent's header, footer and templates** and the child only changes the look,
skip the script. Write a short `theme.json` by hand that gives the parent's slugs your values, adds
the few roles the parent lacks, and names each one by its role. Nothing needs re-pointing. Hide the
parent's style variations (below) here too.

**If the child has its own templates or parts**, `scripts/build-child.py` does the re-pointing from
one config file:

1. Copy the parent theme to `wp-build/reference/<parent>/`. It is a read-only reference.
2. Copy `scripts/child-config.example.py` to `wp-build/tools/child-config.py` and fill in your
   tokens, the map from parent slugs to yours, and your design's styles.
3. Run `build-child.py wp-build/tools/child-config.py`. It writes `theme.json` and copies the
   parent's templates, parts and patterns with the slugs swapped. It never touches files listed in
   `HAND_BUILT`, so **add each template, part or pattern there when you start editing it by hand**.
   It ends by listing any parent slug left over.
4. Parent CSS that names its own slugs (in Ipsum: tables, the arrival bar, two block styles) needs
   the same selectors in the child `style.css` with your tokens.

After a parent update, refresh the reference copy, run the script again, and search the rendered
page for parent slugs.

The parent's style variations still show under Styles and would break the look, because they set
the parent's slugs. Core has no filter for this. Empty the Site Editor's REST response in
`functions.php`:
```php
add_filter('rest_request_after_callbacks', function ($response, $handler, $request) {
  if ($response instanceof WP_REST_Response && 'GET' === $request->get_method()
      && preg_match('#^/wp/v2/global-styles/themes/[^/]+/variations$#', $request->get_route())) {
    $response->set_data([]);
  }
  return $response;
}, 10, 3);
```

## Child theme recipe

Files (author locally in `wp-build/themes/<slug>/`):
- `style.css` — header (`Template: <parent dir>`) plus the site's global CSS (references/css-rules.md).
- `theme.json`, `functions.php`, `templates/`, `parts/`, `patterns/`, `assets/fonts/`, `assets/images/`.
- `AGENTS.md` and `DESIGN.md` (below).

`functions.php` essentials:
```php
add_action('wp_enqueue_scripts', function () {
  wp_enqueue_style('acme-style', get_stylesheet_uri(), ['ipsum-style'] /* the parent's style handle */, wp_get_theme()->get('Version'));
  wp_style_add_data('acme-style', 'path', get_stylesheet_directory() . '/style.css'); // lets WP inline it
});
```
The child `functions.php` loads **before** the parent's, so a parent function wrapped in
`function_exists` (Ipsum's `ipsum_get_color_roles()`) can be overridden by defining it first.
Register block styles here too (`register_block_style`) — references/css-rules.md.

Deliver it (references/novamira.md) and activate with `switch_theme('<slug>')`.

## What goes in theme.json (v3)

- `"version": 3`. All defaults inside theme.json use token syntax `var:preset|color|accent`
  (not raw `var()`), so the editor UI renders them correctly.
- **Palette**, **typography** (`fontFamilies` + `fontFace` for self-hosted fonts; `fontSizes`
  with per-size `fluid: {min, max}` plus global `"fluid": true`), **spacing** (`spacingSizes`,
  pure-digit slugs `10`–`90` are safe).
- **Fluid where it matters, fixed where it doesn't.** Large type (h4 and up) and large spacing
  (section padding, gutter) fluid; body/small text and small gaps fixed — body text shouldn't
  shrink on phones. Write sizes and spacing in **rem**, with a rem part in the fluid middle value
  (`clamp(2rem, 1.5618rem + 1.7978vw, 3rem)`, not `clamp(32px, 4vw, 48px)`) so they also follow
  the reader's browser text size. WP builds font-size clamps itself; spacing clamps you write.
- **`settings.layout`**: `contentSize` = the design's default content width; `wideSize` = its
  widest breakout. Without them you silently inherit the parent's widths.
- **`settings.shadow.presets`** for shadows, and **`settings.custom`** for tokens core has no preset
  for: radius, easing, gutter, control sizes. Custom values
  become `--wp--custom--{key}` variables; keys are kebab-cased and nested keys join with `--`
  (`radius.md` → `--wp--custom--radius--md`). Verify the emitted name before using it.
- **`appearanceTools: true`** — needed for controls like sticky position on groups.
- **`styles`**: root colours/font/size, root padding, element styles (`link`, `heading`, `h1`–`h6`,
  `button`, `caption`). **Hover/focus/active states belong here** (`":hover"`, `":focus"`,
  `":focus-visible"`, `":active"` on `elements.button` and `elements.link`, tested) — the owner
  can retune them in Global Styles. Only animation (transitions, lifts) stays in CSS. Put the
  **focus ring on `:focus-visible`**, not `:focus`: it then shows for keyboard users and not on
  mouse clicks. Keep `:focus` for the colours and set its `outline` to `none` — otherwise a
  parent theme's own `:focus` outline merges in. Core Button block styles (an Outline or Ghost
  style) also take `:hover` / `:focus-visible` / `:active` in theme.json on WP 7.0+
  (`styles.blocks.core/button[.variations.<name>]`); use that where theme.json can express the
  look, CSS only for what it can't.
- **The whole button look goes in `elements.button`** — shape (radius, padding, border, font) as
  well as colours. Element styles print on every page and in the editor, for `.wp-element-button`,
  so custom blocks that use that class match the core Button block. Styles put only under
  `styles.blocks.core/button` load only when a core Button block is on the page.
- **Block-level styles out-rank element styles.** If the parent theme sets
  `styles.blocks.core/button` (radius, padding, typography), that wins over your
  `elements.button` on core Button blocks — and removing the child's own `core/button` values
  lets the parent's come back (child and parent theme.json merge). So write the button shape
  and typography to `styles.blocks.core/button` too, from one definition in the config.
- **Font sizes: defaults per level, token exceptions.** Each heading level (`h1`–`h6`) and body
  text gets a default size token in `elements` — if every section heading looks the same,
  that's `elements.h2`, not a class each block re-declares. A section, page or template that
  needs something else picks **another size token**, never a typed number: on the block (the
  owner-editable font size), in a custom block's CSS (`var(--wp--preset--font-size--*)`), or on
  the template's own blocks. Line height and letter spacing may need to change with the size.
  Choose the heading level for the page outline (screen readers, search), not for its size.
  **Don't scope a size to a shared container like `core/post-content`** — pages render inside
  it too, so a "smaller h2 in posts" rule there shrinks every page's section headings.
- **Root padding + full-bleed**: `styles.spacing.padding` left/right is the site gutter — pair it
  with `settings.useRootPaddingAwareAlignments: true` so `alignfull` sections reach the edge while
  their content keeps the gutter.
- **Keep the root `blockGap`.** Setting it to 0 to remove the white stripes between sections also
  collapses the spacing in posts and plain pages. Zero it only on the frame
  (references/css-rules.md) and on section blocks (references/custom-blocks.md).
- **Per-screen-size styles (WP 7.1, not yet tested):** `@tablet` / `@mobile` keys in `styles` with
  breakpoints in `settings.viewport`. Worth trying before writing a media query for a core block;
  test it shows in Global Styles and renders at 390/700/desktop before relying on it.

## When a value isn't in the token set

Add it to `theme.json` and re-deploy — cheap. The boundary test: **would the owner ever want to
change it site-wide?** Colour, font size, spacing step, radius → theme.json. "This grid is
`1fr 2fr`" → the block's own CSS.

A design full of in-between sizes (15, 18, 19, 21px…) is the opposite case: map each to the
**nearest token** and move on, without a new preset or a comment per rule. A scale that grows one
preset per stray value stops being a scale, and the owner's size picker fills with near-duplicates.

## AGENTS.md, DESIGN.md and the design guide

Every site gets two short files, in the child theme (and an AGENTS.md in the blocks plugin):
- **AGENTS.md** — what lives where, which files are generated (and by what) vs hand-built, the
  rules (tokens only, don't reformat block markup), what to re-check after a parent update.
- **DESIGN.md** — the design system by role: a table of every colour slug, hex and role; which
  text colours go on which grounds; type scale with uses; spacing with uses; custom tokens;
  button styles; known gaps.

They're how the next agent (or the next session of this one) works on the site without
re-deriving it. Keep them current with every change.

On Ipsum, also make the design-guide ability tell the truth: override `ipsum_get_color_roles()`
in the child `functions.php` to return your roles, so `ipsum/get-design-guide` describes your
tokens, not Ipsum's.

## Self-hosting Google Fonts

curl the css2 API **with a Chrome user-agent** (otherwise you get legacy formats) → take the
`latin` subset variable `.woff2` per style → child theme `assets/fonts/` → `fontFace` entries
with `"src": ["file:./assets/fonts/..."]` and a range `fontWeight` (e.g. `"100 900"`).

## Site identity

Via execute-php: `update_option('blogname', '...')`, `update_option('blogdescription', '...')`.
Logo: references/site-frame.md.

## Verifying step 1

curl the front page and grep for: your `--wp--preset--*` values, the layout widths
(`--wp--style--global--content-size` / `wide-size`), the `@font-face` URLs; HEAD each font file
(expect 200). Grep for parent slugs left over. On Ipsum, run the design-guide ability and check
its roles match your slugs.
