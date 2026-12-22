# CSS: where it goes and what WordPress does to it

## Contents
- Where CSS lives
- Resets to port first
- Tokens
- Shared looks: buttons, cards, variants
- Block styles
- Decorations
- Beating core's CSS

## Where CSS lives

| Home | What goes there |
|---|---|
| `theme.json` → `styles` | Everything it can express for elements and core blocks: colours, type, buttons, links, and their hover, focus and active states. The owner can change it in Global Styles. |
| Child theme `style.css` | What theme.json can't: resets, transitions, header and footer, decorations, overrides of parent CSS. |
| Plugin `assets/common.css` | Pieces two or more custom blocks share. |
| Plugin `blocks/<name>/style.css` | One block. Loads only on pages that use it, and in the editor. |

## Resets to port first

WordPress has none of the resets a static site's CSS assumes, and each missing one shows up later
as a layout mystery. Before building sections:

```css
/* Scoped to your prefix. Never a global * reset: it breaks core and plugin blocks. */
[class*="acme-"], [class*="acme-"]::before, [class*="acme-"]::after, [class*="acme-"] * {
  box-sizing: border-box;
}
/* Focus ring for the keyboard only. */
:focus:not(:focus-visible) { outline: none; }
:focus-visible { outline: 2px solid var(--wp--preset--color--ink); outline-offset: 3px; }
/* The root block gap shows as white stripes between header, main and footer. */
.wp-site-blocks > * { margin-block-start: 0; }
```

Add the design's own base rules for `a` and `ul`.

## Tokens

Colours, font sizes, spacing, radii and shadows reference tokens (`--wp--preset--*`,
`--wp--custom--*`), in SVGs too, so Global Styles restyles custom blocks along with the rest.
Layout numbers such as a grid's `1fr 2fr` are fine as they are. Illustrations and logos keep their
own colours.

Scope selectors to the block wrapper or your own classes. Comment the rules whose reason isn't
obvious: overrides of core or the parent, `!important`, and workarounds. The next person needs to
know which of those are still needed after an update.

## Shared looks: buttons, cards, variants

theme.json **blocks** styles (`styles.blocks.core/button`) reach one block type. **Element**
styles (`styles.elements.button`) reach every button, including those in custom blocks with the
class `wp-element-button`.

1. **Buttons, links, headings, captions:** `styles.elements`. Custom blocks use plain `h2` and `a`
   tags and `wp-element-button`, and restyle nothing.
2. **Radii, borders, card padding:** `settings.custom`. Shadows: shadow presets.
3. **Variants only custom blocks use.** Core's block styles (`is-style-outline`) don't reach a
   custom block's button.
   - Every button in the block differs: `styles.blocks.<acme/hero>.elements.button`.
   - Some buttons differ: a class in `common.css`, written with two classes
     (`.acme-btn.acme-btn--dark`). WordPress prints theme.json styles after block stylesheets at
     one-class strength, so a single class loses, in the hover state as well.

## Block styles

For core blocks, register in `functions.php`:
`register_block_style('core/button', ['name' => 'ghost', 'label' => __('Ghost', 'acme')]);`

Style it in theme.json (`styles.blocks.core/button.variations.ghost`; hover and focus states work
there from WP 7.0). Use CSS for what theme.json can't do, such as a different radius per corner.

## Decorations

Borders, medallions and motifs are `::before` or `::after` backgrounds from the child theme's
`assets/images/`, not image blocks: the owner can't delete them by accident and screen readers
skip them. Use `isolation: isolate` on the section and `z-index: -1` on the pseudo-element. A block
that needs the same file keeps its own copy, so it doesn't depend on the theme.

## Beating core's CSS

Core's styles often print after yours, so equal strength loses. Check matched rules in the browser
instead of guessing.

- **Layout and menu-state classes** (`.is-layout-flex`, `.is-menu-open`): add a parent class.
- **Block gap margins** use `:where()`, so any single class beats them. The exception is top-level
  blocks in a constrained layout (`:root :where(.is-layout-constrained) > *`): use
  `:root .acme-section`.
- **Constrained layouts** centre their children with `margin-inline: auto !important`. Only your
  own scoped `!important` beats that.
- **Preset classes** (`.has-lg-font-size`) are `!important`.
- **Some parent block styles are inline CSS** (Ipsum has a few). Put `:root` before your selector.
- **Separators** need `opacity: 1` to beat `has-alpha-channel-opacity`.
