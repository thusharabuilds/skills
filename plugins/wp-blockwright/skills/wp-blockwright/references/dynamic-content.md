# Posts, custom fields, archives and single pages

Only for sites with a blog or custom post types. Do the content first, then the archive, then the
single template.

## Contents
- Creating posts from source content
- Custom fields and Block Bindings
- Blog list
- Single post
- Custom post types and taxonomies
- Site-wide values: options page and bindings

## Creating posts from source content

- **Convert to block markup locally.** Each paragraph, heading, list and list item needs its block
  comment and classes (`wp-block-heading`, `wp-block-list`). Figures become `core/image` blocks
  with the attachment ID, the `wp-image-N` class and the caption. Leave out editorial comments.
- **Send it as a nowdoc and compare md5s.** One lost character breaks block validation.
- **Find posts by slug first** (`get_page_by_path($slug, OBJECT, 'post')`) and update them.
- Set featured images with alt text (`_wp_attachment_image_alt`), and real categories.
- Check that each post returns 200 with no `<!-- wp:` in the output, which is the sign of broken
  markup.

## Custom fields and Block Bindings

Core blocks can show a custom field through Block Bindings, with no custom block:

1. **Register the meta in PHP that runs on every request** (a PHP file in the site plugin, e.g. `inc/meta.php`):

```php
add_action('init', function () {
  register_post_meta('post', 'acme_author', [
    'type' => 'string', 'label' => 'Author byline', 'single' => true,
    'show_in_rest' => true, 'default' => '',
    'sanitize_callback' => 'sanitize_text_field',
  ]);
});
```

   Without `show_in_rest` the binding renders nothing. `label` is the name shown in the editor.
2. Populate with `update_post_meta()` via execute-php.
3. Bind a plain core block:

```json
{ "name": "core/paragraph", "attributes": {
    "className": "acme-single__author",
    "metadata": { "bindings": { "content": {
      "source": "core/post-meta", "args": { "key": "acme_author" } } } } } }
```

   Leave the bound content empty so a broken binding is *visible* during verification instead
   of masked by fallback text.

Bindable (grows each release): image `id/url/title/alt/caption`, heading/paragraph `content`,
button `url/text/linkTarget/rel`, post-date `datetime`; in WP 7.2 also list items and icons. Meta
must be `single: true` and not start with an underscore. Repeaters can't be bound.

SCF's own source (`acf/field`) returns raw values (`310000`, not "Rs. 310,000"), and nothing at all
unless the field has "Allow access to value in editor UI" switched on. For formatted or combined
values, register your own source (last section).

**Byline pattern**: author credentials ("Jane Doe, CPA") belong to the *article* — store them in
post meta and bind, don't invent WP user accounts per byline.

## Blog list

Templates are files in the child theme, like the header (references/site-frame.md): one line that
delegates to a hidden pattern holding the blocks.

- **Which file:** WordPress uses `home.html` for the posts page if it exists, else `index.html`.
  Ipsum ships `templates/index.html` → `patterns/hidden-index.php` (plus archive, search and
  sidebar variants), and the child-theme generator has already copied them in your tokens — so
  usually you **restyle that pattern** rather than build from zero. Add `home.html` → a new
  `patterns/hidden-home.php` only if the blog page must differ from the fallback index.
- Mark generated files you hand-edit as hand-built in the generator (its `HAND_BUILT` set), or the
  next run overwrites them.
- Via execute-php: create the Blog page + `update_option('page_for_posts', $id)` (with
  `show_on_front = page`), and add a Blog link to the Main menu `wp_navigation` post.
- An owner's edit in the Site Editor is saved in the database and wins over your file: check before
  re-deploying (references/site-frame.md).

The whole page is native blocks — `core/query` + post blocks + a few rules in the child theme's
`style.css`. The owner edits columns, per-page, excerpt length and ordering in the side panels.

Query Loop settings:

- `core/query` with `query.inherit: true` — the posts page uses the main query, so WP owns
  pagination/per-page and `core/query-pagination` works. Pagination renders NOTHING while all
  posts fit on one page — that's correct, not a bug.
- Grid via `core/post-template` `layout: {type: "grid", minimumColumnWidth: "19rem"}` —
  responsive with zero media queries. Prefer `minimumColumnWidth` over `columnCount` (which
  doesn't collapse on mobile).
- Card = a `core/group` with a className *inside* the post template (the `<li>` stays
  unstyled) → `core/post-featured-image {isLink, aspectRatio: "3/2"}`, a flex meta row
  (`core/post-terms {term: "category"}` + `core/post-date`), `core/post-title {isLink,
  level: 2}`, `core/post-excerpt {moreText, excerptLength}`.
- Archive h1 = plain `core/heading` `level: 1`.
- If the design has no archive page to copy, derive it from the design system — reuse an
  existing card language and the exact tokens.

## Single post

Ipsum: `templates/single.html` → `patterns/hidden-single.php`. Restyle or rebuild it from core
blocks:

- **Text width:** the template's main group gets
  `layout: {type: "constrained", contentSize: "720px", wideSize: "1040px"}` — a per-group
  override of the theme's sizes. Text reads at 720px; the `alignwide` featured image breaks out
  to 1040px.
- Head: `core/post-terms` (category pill), `core/post-title {level: 1}` (default is h2!), a flex
  meta row = bound byline paragraph + `core/post-date` (separator via CSS
  `time::before {content: "· "}`).
- `core/post-featured-image {align: "wide", aspectRatio: "16/9"}`; then `core/post-content` bare
  — no layout attribute; the parent group constrains it.
- Prev/next: a flex group with two `core/post-navigation-link` blocks
  (`{type: "previous"/"next", showTitle: true, arrow: "arrow"}`) — WP renders nothing at the
  ends of the timeline, correct with zero handling.
- Content typography lives in the child theme's `style.css` (or theme.json element styles), targeting the native blocks the posts are made of
  (`h2`, `ul`, `li::marker`, `blockquote`, `figure.wp-block-image`, `.wp-element-caption`,
  `.wp-block-separator`, `.lead`). The separator needs `opacity: 1` to beat core's
  `has-alpha-channel-opacity` rule.

## Custom post types and taxonomies

Define them, with their field groups, as SCF JSON in the site plugin's root `fields/`
(`post_type_acme_service.json`, `taxonomy_acme_service_type.json`, `group_acme_service.json`), not
in the dashboard. The content model then ships with the plugin and can't be changed by accident.
Set `show_in_rest`: bindings, Query Loop and the editor need it. Set the post type's `archives`
label too, because the Breadcrumbs block shows it ("Projects", not "Project archives"). The easiest
way to a valid file is to build it once in SCF on a local site, export the JSON, and delete the
database copy. Flush rewrite rules once after the first deploy, or the new URLs return 404.

**Lists of entries: build one card and use it everywhere.** The home page, the archive and
"related items" usually show the same card. Write it once as a PHP function in the site plugin
(`acme_service_card($post)`), and give each place a small block that chooses the entries
(`get_posts()`) and prints that card. The card is then changed in one place, and pages of these
blocks need no Gutenberg queue.

- The block's own fields hold only its heading, intro and labels. The owner edits entries as
  entries. When there are none, the block prints a short message or nothing, and says why in the
  editor.
- Archives: put the list block in `archive-<type>.html` (references/custom-blocks.md, "Sections
  placed in a template").
- **A custom list has no page numbers.** If it can grow past a page or two, have the archive block
  loop the main query and print `the_posts_pagination()`, with the page size set in
  `pre_get_posts`. The Site Editor has no main query, so use `get_posts()` in the preview.

**Blog posts use Query Loop**, which brings paging and layout controls. If the home page shows
blog posts in a card of its own design, a custom block with a shared card is fine there too.

If the owner wants WordPress's layout controls for a custom post type, Query Loop works for that as
well (`inherit` off, same settings as the blog list), with these limits:

- It can't select a post type that isn't public. It shows blog posts instead.
- A PHP filter on it changes only the front end. The editor preview uses the REST API and needs the
  same filter there (`rest_<type>_query`).
- Card logic core can't express needs a PHP block that reads `$block->context['postId']`
  (`usesContext: ['postId']`), never a block with its own fields.
- "Exclude current post", for related items, needs WP 7.1.

**Which single page to build:**
- **Article-like** (a title, a photo, text, a few facts) → core post blocks and bindings, as in
  "Single post".
- **A designed page with its own sections** (a project, a service) → the site plugin's blocks in the
  template (references/custom-blocks.md, "Sections placed in a template").

## Site-wide values: options page and bindings

Values that repeat across pages (contact email, phone, address, socials) go on ONE SCF
options page, so the owner changes them once.

1. **Register the page** (PHP in the site plugin — must run on every request):

```php
add_action('acf/init', function () {
  if (!function_exists('acf_add_options_page')) return;
  acf_add_options_page([
    'page_title' => 'Site Info', 'menu_slug' => 'site-info', 'position' => 61,
    'capability' => 'manage_options',
  ]);
});
```

   Set `'capability' => 'manage_options'`: these values show on every page of the site, so
   only admins should change them. The default (`edit_posts`) would let any Author-level
   account rewrite the site-wide phone number.

2. **Fields**: a local JSON field group in the plugin's `fields/` (references/custom-blocks.md),
   with the `location` rule targeting `options_page == site-info`. Populate via execute-php:
   `update_field('field_key', $value, 'option')`.
3. **Display in core blocks**: `core/post-meta` reads only post meta, so the same file
   registers a tiny custom bindings source:

```php
add_action('init', function () {
  register_block_bindings_source('acme/site-info', [
    'label' => 'Site info',
    'get_value_callback' => function ($args) {
      if (!function_exists('get_field')) return '';
      return (string) get_field($args['key'] ?? '', 'option');
    },
  ]);
});
```

   Then bind like any other source:
   `"metadata": {"bindings": {"content": {"source": "acme/site-info", "args": {"key": "contact_email"}}}}`.
   Inside a custom block's PHP render callback, skip the binding and read
   `get_field('contact_email', 'option')` directly.
4. Verify: change a value on the options page, reload a front-end page that binds it — the
   new value must appear (and the binding renders empty, visibly, if the key is wrong).

**Where bindings stop.** A binding replaces a block's whole text with one plain value: no line
breaks (a multi-line address, a week of opening hours) and no two links in one paragraph (phone ·
email). Expose ready-made single values from the source (`phone_url`, `address` joined with
commas, a `hours` summary) where one line is enough. Where the design needs lines or several
links — typically the footer's contact columns — use a small custom block that reads the options
page in PHP (references/site-frame.md).
