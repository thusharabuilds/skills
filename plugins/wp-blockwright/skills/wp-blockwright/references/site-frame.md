# Header, footer and mobile menu

## Contents
- Where the frame lives
- Logo and menu
- The header
- Sticky header with a top bar that scrolls away
- The mobile menu
- The footer
- Things that go wrong

## Where the frame lives

Files in the child theme, the way Ipsum does it:

- `parts/header.html` is one line: `<!-- wp:pattern {"slug":"acme/header-default"} /-->`
- `patterns/header-default.php` holds the blocks. Its docblock needs `Title`, `Slug`, `Categories`,
  `Block Types: core/template-part/header`, `Viewport width`, and a `Description` that says what is
  in it: people and agents choose patterns by that text.
- The same for the footer and the mobile menu. Ipsum also has `footer-wide`, used by its sidebar
  templates; point it at the same footer pattern.

Give groups a `metadata.name` ("Header Row", "Brand") so List View reads like the design. Pass
text through `esc_html__()` and URLs through `esc_url(home_url('/#book'))`.

Pattern markup has to match exactly what each block saves. Check it in the Site Editor with
`scripts/editor-check.js`, then don't reformat it: tidying can make valid blocks invalid.

**When the owner edits a part or template in the Site Editor, WordPress saves a database copy, and
that copy wins over your file.** Before re-deploying one, look for a `wp_template_part` or
`wp_template` post with that slug. If there is one, tell the owner; don't delete their edits.

Keep the header and footer as core blocks. As one custom block, the owner would lose normal menu
editing, and you would have to rebuild the mobile menu's keyboard and screen-reader support.

## Logo and menu

- **Logo:** Site Logo block, with the image set as `site_logo`. An SVG needs its size set by hand
  or it shows huge: `wp_insert_attachment()`, then
  `wp_update_attachment_metadata($id, ['width' => 200, 'height' => 200, 'file' => …])`.
- **Menu:** Navigation blocks with no `ref` use the newest `wp_navigation` post, so one "Main menu"
  serves the header, the mobile menu and the footer. A new site may already have one; update it
  instead of adding a second. Menu items are `core/navigation-link` blocks, so
  `serialize_blocks()` through execute-php is enough.
- **Booking button:** a normal Button block. Its link can come from the options page through a
  binding, and it works with no `href` in the markup.
- **Links on dark grounds:** set `style.elements.link.color` and its `:hover` on the group.

## The header

A full-width group, then a wide flex row with the brand, the Navigation and a Buttons block.
For a plain sticky header, set `style.position.type: "sticky"` on the group (needs
`appearanceTools`).

On phones, keep everything on one row: `white-space: nowrap` on the title and button, and
`flex-shrink: 0` on the logo.

## Sticky header with a top bar that scrolls away

A sticky group inside the header part can only stick within the part. Make the part itself sticky
and shift it up by the top bar's height, so the top bar leaves and the main bar stays:

```css
.wp-site-blocks > header.wp-block-template-part {
  position: sticky;
  top: calc(var(--wp-admin--admin-bar--height, 0px) - var(--wp--custom--size--topbar));
  z-index: 50;
}
/* On phones the admin bar scrolls away, so it needs no offset. */
@media (max-width: 600px) {
  .admin-bar .wp-site-blocks > header.wp-block-template-part { top: calc(-1 * var(--wp--custom--size--topbar)); }
}
html { scroll-padding-top: var(--wp--custom--header-height); } /* in-page links clear the header */
```

The top bar must be exactly that tall. A shadow that appears on scroll needs no JavaScript:
`animation-timeline: scroll(root)` inside `@supports`.

## The mobile menu

Build it as a `navigation-overlay` template part (WP 7.0+), not by restyling core's default:

- Header Navigation: `"overlay":"navigation-overlay","overlayMenu":"mobile","icon":"menu"`.
- `patterns/navigation-overlay.php` (`Block Types: core/template-part/navigation-overlay`): a
  full-height group, a bar with the logo and `core/navigation-overlay-close`, the menu as a
  vertical Navigation with `overlayMenu: "never"`, and the button.

It renders **inside** the header's Navigation block, so header link styles reach it. Limit desktop
link styles to the inline list with `ul.acme-header__nav`. When someone is logged in, the admin bar
covers the top of the menu:
`.admin-bar .acme-overlay { padding-top: var(--wp-admin--admin-bar--height, 0px); }`

**Collapsing before 600px.** Core shows the menu button only below 600px. For a wider breakpoint:

```css
@media (min-width: 600px) and (max-width: 1079px) {
  .acme-header .wp-block-navigation__responsive-container-open:not(.always-shown) { display: flex; }
  .acme-header .wp-block-navigation__responsive-container:not(.hidden-by-default):not(.is-menu-open) { display: none; }
}
```

**Same-page links.** On WP 7.0, tapping an `#anchor` in the open menu left it open with scrolling
locked. Test it on your version. If it still happens, a small script should click the close button,
wait until `html.has-modal-open` is gone (with `requestAnimationFrame`; a fixed timeout is not
enough), and then scroll.

## The footer

A pattern like the header. Decorations are CSS backgrounds (references/css-rules.md).

Phone, address and hours come from the options page, never typed into the pattern: the owner would
change them in one place and the footer would keep the old ones. One plain value can be a binding.
Anything with line breaks or several links is a small PHP-only block, placed once per column with
a setting for which value it shows (references/custom-blocks.md).

Columns of different widths need a grid rule in CSS, because core's grid makes them equal. For the
year in the copyright line, use `wp_date('Y')` in the pattern.

## Things that go wrong

- **`filter`, `backdrop-filter` or `transform` on anything around the Navigation block** traps the
  full-screen menu inside the header bar. Put the blur on a `::before`.
- **Core's layout and menu styles tie with yours.** Add a parent class (`.acme-header .x`) to win.
- **Preset font-size classes are `!important`,** so a smaller size on phones needs it too.
- **Screenshots miss menu bugs.** Open the menu, close it with its button, and tap a link
  (references/verification.md).
