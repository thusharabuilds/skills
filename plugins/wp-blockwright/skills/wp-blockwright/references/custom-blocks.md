# Page sections as custom blocks

## Contents
- Choosing the block type
- The site plugin
- Shared CSS
- Escaping
- SCF blocks (block.json, v3, inline editing)
- Links in the editor preview
- PHP-only blocks
- Blocks inside headers, footers and patterns
- SCF field groups
- Putting blocks on a page
- Sections placed in a template
- Placing the owner's form
- Not tested yet

## Choosing the block type

| The section needs | Build |
|---|---|
| Image, link, rich text or rows, or typing straight into the preview | **SCF block** |
| Only text, number, on/off or a dropdown | **PHP-only block** |
| Only options-page values, nothing to type | **PHP-only block** with a setting for which value |
| Ordinary text the owner formats freely | core blocks |

PHP-only blocks have no long text, media, link, rich text, rows or inner blocks, and are edited
only in the side panel. That is why most sections are SCF blocks.

## The site plugin

Blocks live in one plugin per site. In the theme, a theme switch would blank every section. In
FluentSnippets, CSS loads on every page and can miss the editor.

```
acme-blocks/
├── acme-blocks.php          # registrations below
├── AGENTS.md                # what is here, how to deploy
├── assets/common.css        # pieces several blocks share
├── fields/                  # SCF JSON for post types, taxonomies, options page
├── inc/                     # options page, bindings source, helpers
└── blocks/hero/             # one folder per block
    ├── block.json  render.php  style.css
    └── fields/group_acme_hero.json
```

Main file:
```php
/**
 * Plugin Name:       Acme Blocks
 * Description:       Custom page sections for Acme. One folder per block in /blocks.
 * Version:           0.1.0
 * Requires at least: 7.0
 * Requires Plugins:  secure-custom-fields
 * Update URI:        false
 * Text Domain:       acme-blocks
 */
defined('ABSPATH') || exit;
foreach (glob(__DIR__ . '/inc/*.php') as $file) require $file;
add_action('init', function () { // before the blocks: block.json can only name registered handles
  wp_register_style('acme-blocks-common', plugins_url('assets/common.css', __FILE__), [], '0.1.0');
  wp_style_add_data('acme-blocks-common', 'path', __DIR__ . '/assets/common.css'); // lets WP inline it
}, 4);
add_action('init', function () {
  foreach (glob(__DIR__ . '/blocks/*/block.json') as $file) register_block_type(dirname($file));
}, 5);
add_filter('acf/settings/load_json', function ($paths) {
  $paths[] = __DIR__ . '/fields';
  foreach (glob(__DIR__ . '/blocks/*/fields', GLOB_ONLYDIR) as $dir) $paths[] = $dir;
  return $paths;
});
```

- `Update URI: false` stops WordPress.org offering an update from a plugin with the same name.
- On an ACF site use `Requires Plugins: advanced-custom-fields`.
- There is no `save_json` path on purpose: SCF then shows the definitions greyed out, so nobody
  changes the content model from the dashboard.

Bump the plugin and block.json versions with each change, or browsers keep the old CSS. After the
first deploy, `activate_plugin()` and check each block is registered.

## Shared CSS

Pieces that two or more blocks draw (button variants, cards, section heads) go in
`assets/common.css`, listed first in each block's `style`. WordPress loads it only when one of the
blocks is on the page, and in the editor too. Looks a core block could also need belong in
theme.json (references/css-rules.md).

Start it with the scoped box-sizing reset and:

```css
/* Sections sit flush: beats core's block gap between top-level blocks. */
:root .acme-section { margin-block: 0; }
```

Each section has the `acme-section` class and brings its own `padding-block`.

## Escaping

SCF and block attributes arrive unescaped, and a render file runs on every page view, so one raw
field is a site-wide XSS hole. Escape where the value is printed:

- Text: `esc_html()`. Attributes: `esc_attr()`. Links: `esc_url()`. Numbers: `(int)`.
- `wp_kses_post()` only for fields meant to hold rich text.
- Images: pass the attachment ID to `wp_get_attachment_image()`.
- Icons: the owner picks a name from a select field, and the SVG comes from a fixed PHP list.
  Never print SVG from a field.

## SCF blocks (block.json, v3, inline editing)

```json
{
  "$schema": "https://schemas.wp.org/trunk/block.json",
  "apiVersion": 3,
  "name": "acme/hero",
  "title": "Hero",
  "description": "Hero section. Click any text and type. Click the photo or button to change them.",
  "category": "design",
  "icon": "cover-image",
  "version": "0.1.0",
  "textdomain": "acme-blocks",
  "supports": { "anchor": true, "align": ["full"], "html": false },
  "style": ["acme-blocks-common", "file:./style.css"],
  "acf": { "blockVersion": 3, "mode": "preview", "renderTemplate": "render.php" }
}
```

`"blockVersion": 3` matters: older versions don't show their edit button in WP 7.0's editor.

`render.php` receives `$block`, `$content`, `$is_preview` and `$post_id`. Wrap the output with
`get_block_wrapper_attributes()` and set `id` from `$block['anchor']`.

**Inline editing (SCF 6.9+)** lets the owner type in the preview. Put these helpers in `inc/`:

```php
// Editor only: SCF prints these attributes everywhere, so visitors would get editable markup.
function acme_edit_text($field, $is_preview) { // Text and Textarea: type in place
  return $is_preview && function_exists('acf_inline_text_editing_attrs') ? acf_inline_text_editing_attrs($field) : '';
}
function acme_edit_bar($fields, $is_preview) { // Image, Link, WYSIWYG, Repeater: small pop-up editor
  return $is_preview && function_exists('acf_inline_toolbar_editing_attrs') ? acf_inline_toolbar_editing_attrs((array) $fields) : '';
}
```

Use them on the element that shows the value:
`<h1 class="acme-hero__title" <?php echo acme_edit_text('heading', $is_preview); ?>>`

- In the preview, show a placeholder for an empty text, link or image, so there is something to
  click.
- A repeater is edited as a whole, not row by row.
- Use SCF's own field types: a button is a Link field, a list is a Repeater. Don't split them into
  Text fields to make them typeable.
- SCF's preview drops boolean HTML attributes, so panels hidden with `hidden` all show in the
  editor. Add a class with `display: none` beside it, and have the script change both.
- Buttons get the class `wp-element-button`, so they take the theme's button look.
- Scripts (`viewScript`) only add to what already works: without JavaScript, every tab panel or
  slide is still readable.

## Links in the editor preview

The editor canvas is an iframe. A click on a real link in a block preview loads that link inside
it. Sites like `wa.me` refuse to be framed, and the editor then crashes with a cross-origin
`SecurityError`. Write normal links in `render.php`, and remove `href` in the preview once for all
blocks, in `inc/`:

```php
add_action('acf/blocks/pre_block_template_render', function ($block, $content, $is_preview) {
  $GLOBALS['acme_preview_buffers'][] = $is_preview && str_starts_with((string) ($block['name'] ?? ''), 'acme/');
  if (end($GLOBALS['acme_preview_buffers'])) ob_start();
}, 10, 3);
add_action('acf/blocks/post_block_template_render', function () {
  if (!array_pop($GLOBALS['acme_preview_buffers'])) return;
  $tags = new WP_HTML_Tag_Processor((string) ob_get_clean());
  while ($tags->next_tag('a')) $tags->remove_attribute('href');
  echo $tags->get_updated_html();
});
```

Visitors still get the links. Don't use `pointer-events: none`: it blocks inline editing as well.

## PHP-only blocks

A folder with a `block.json` registers through the same loop as the SCF blocks:

```json
{
  "apiVersion": 3,
  "name": "acme/contact-details",
  "title": "Contact details",
  "description": "Shows contact details from Site settings. Change them there and every page updates.",
  "category": "theme",
  "attributes": {
    "item": { "type": "string", "enum": ["contact", "hours", "address"], "default": "contact", "label": "Details to show" }
  },
  "supports": { "autoRegister": true, "anchor": true, "html": false, "align": ["wide", "full"] },
  "style": ["acme-blocks-common", "file:./style.css"],
  "render": "file:./render.php"
}
```

- Give every attribute a `label`, or the panel shows its raw name. A dropdown shows the `enum`
  values as they are, so choose readable ones.
- **Keep real page content out of defaults.** A value equal to its default isn't saved in the
  page, so changing the default in code later rewrites every page that relied on it.
- Keep `supports` to what is above. The block's look comes from tokens and Global Styles, not from
  colour and spacing controls on each block.
- Heading blocks need a `level` attribute.

## Blocks inside headers, footers and patterns

Since WP 7.0, template parts and patterns open in content-only mode. A block with no content
attribute is then missing from List View and can't be selected.

- Attributes the owner should edit there: `"role": "content"`.
- A block with nothing to type: `"supports": { "contentRole": true }`.
- A setting the owner shouldn't change there (which value a footer column shows): no role.
- A block in a constrained group needs `"align": ["wide"]` support to reach the wide width.

## SCF field groups

One JSON file per block in `blocks/<name>/fields/`, with the location rule
`[{ "param": "block", "operator": "==", "value": "acme/hero" }]`. Repeater sub-fields carry
`"parent_repeater": "<repeater key>"`. Use fixed, readable keys (`field_acme_hero_heading`). Pages
store the keys, so they never change once content exists.

Post types, taxonomies and their field groups go in the plugin's root `fields/`. Options pages
can't be JSON in SCF, so register them in PHP (references/dynamic-content.md).

A field that shows text but no image, or a repeater that shows a number, means SCF doesn't know
the field: check with `acf_get_field('<key>')`. If a site can't take plugin files, use
`acf_import_field_group()` and check every sub-field key afterwards, because the import can skip
sub-fields silently.

## Putting blocks on a page

SCF stores block data flattened, with a key beside every value:

```
"heading": "Plan with confidence",  "_heading": "field_acme_hero_heading",
"image": 42,                        "_image": "field_acme_hero_image",
"items": 3,                         "_items": "field_acme_hero_items",
"items_0_label": "CPA",             "_items_0_label": "field_acme_hero_items_label"
```

Don't write this by hand: a wrong key shows up as an empty field. `scripts/write-blocks.php`
builds it from plain values.

- Front page: `show_on_front` = `page` and `page_on_front` = the page ID.
- If a section holds the h1, set `_wp_page_template` to `page-no-title` (in both Ipsum and Twenty
  Twenty-Five), so the title doesn't show twice.
- Every `#anchor` in the menu must exist on the page. Set it with the block's `anchor`.

## Sections placed in a template

When every entry of a post type has the same designed page (a project, a service), put the section
blocks in the theme's template file, not in each entry:

- `templates/single-<type>.html`: header part, a `main` group holding the blocks, footer part. Get
  the block markup from `scripts/write-blocks.php` with `$post_id = 0`.
- **Block fields hold the wording every entry shares** (headings, button text). The owner edits it
  once in the Site Editor.
- **Facts come from the entry being viewed.** In the Site Editor there is no entry, so fall back to
  a sample one:
  ```php
  function acme_current_id($type) {
    $id = (int) get_the_ID();
    if ($id && get_post_type($id) === $type) return $id;
    if (is_singular($type)) return (int) get_queried_object_id();
    return (int) (get_posts(['post_type' => $type, 'numberposts' => 1, 'fields' => 'ids'])[0] ?? 0);
  }
  ```
- **Tokens in shared wording** ("Walk {project} before you decide"): replace them on the front end
  only. In the preview, inline editing would save the replaced words into the template.
- A section with no data for this entry prints nothing for visitors, and says why in the editor.
- Photos picked in a template are stored as attachment IDs, which differ on every site.

Listings built from blocks work the same way in `archive-<type>.html` and
`taxonomy-<taxonomy>-<term>.html`. Don't start the slug of a *custom* template with `single-`,
`archive-`, `page-` or `taxonomy-`: the editor takes the rest for a post type and keeps failing to
find it.

## Placing the owner's form

The owner makes the form in their form plugin and gives you a shortcode or block name. Use it
exactly as given.

**Usual way:** the form is its own block beside yours, so the owner can swap it. These are core
blocks, so the page goes through references/gutenberg-queue.md.

```
{"name": "core/group", "attributes": {"align": "full", "className": "acme-contact"},
 "innerBlocks": [
   {"name": "acme/section-heading", "attributes": {...}},
   {"name": "core/shortcode", "attributes": {"text": "[the-owners-shortcode]"}}
 ]}
```

**When the form has to sit inside a designed block** (one half of two columns), give the block a
`form_shortcode` text field:

```php
$shortcode = trim((string) get_field('form_shortcode'));
if (preg_match('/^\[[a-z0-9_-]+[^\]]*\]$/i', $shortcode)) {
  echo do_shortcode($shortcode); // not escaped: that would print the shortcode as text
}
```

The pattern check limits the field to a single shortcode, so keep it.

Style the form from outside with your own wrapper class and tokens. Don't change the plugin's
markup or classes, because its validation depends on them.

**No shortcode yet?** Finish the rest and put a paragraph in its place: "FORM PLACEHOLDER: replace
with the contact form shortcode." Mention it in your report. Don't draw input fields: a convincing
fake form can go live and lose enquiries.

## Not tested yet

Try these on a staging or local copy before relying on them:

- **Pattern Overrides with custom blocks** (7.0): one synced band with different text per page, via
  `block_bindings_supported_attributes`.
- **Current post ID in PHP-only block previews** (7.1).

Tested on WP 7.2: `wp_register_icon_collection()` and `wp_register_icon()` add your own icons to
the core Icon block. Core fills icons, so outline sets need
`.wp-block-icon svg[stroke] { fill: none; }`.
