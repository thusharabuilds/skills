---
name: wp-blockwright
description: Builds WordPress FSE sites as an AI agent — a child theme (on Ipsum or Twenty Twenty-Five) holding role-named design tokens, header, footer and mobile menu; page sections as owner-editable custom blocks (SCF with inline editing, or WP 7.0 PHP-only) in a small site plugin; and dynamic content via Query Loop + Block Bindings, all deployed through Novamira. Use whenever the user wants to build, port, restyle, or extend a WordPress site with an AI agent — including "build this design on WordPress", converting a static/HTML/Astro site to WordPress, adding a section, page, blog, or custom post type to a WP site, or making sections editable for a site owner.
---

# WP-Blockwright: build WordPress FSE sites as an AI agent

Turns a design (static HTML, mockup or brief) into a WordPress site the owner can edit without
code: design tokens, header, footer and mobile menu in a child theme; page sections as custom
blocks in one small site plugin (`<site>-blocks`); blog and custom post types with native blocks.
Every write reaches the site through Novamira.

The owner has already chosen an editable WordPress site, so don't reopen that question.

## Which job is this?

Look at what is running first: front page, pages, active theme.

- **New site** (empty or throwaway): if there is no design yet, see the next section.
- **Existing site**, or a design that is ready to port: go straight to the safety gate.
- **The request doesn't match the site** (a bakery homepage requested on a dental clinic's site):
  stop and ask which the owner means: replace this site, add a page beside it, or is the wrong
  site connected? "I trust you, just build it" doesn't answer that, and guessing wrong rebrands
  someone's live business.

### New site with no design: suggest static HTML first

A design change in static HTML costs a save and a refresh. The same change in WordPress costs a
deploy, a write and a round of checks. Say so, and let the owner choose. If they prefer to design
in WordPress directly, agree colours, fonts, spacing and section layouts before writing
`theme.json`.

## Before any write: the safety gate

**Write nothing until the owner has confirmed, in this conversation, that there is a fresh backup
of this site, files and database.** `execute-php` runs any PHP on the site with no sandbox, so
this holds for small and additive changes too. If there is no backup, ask them to take one with
their host or backup plugin. Being told to build ("just get it live") is not that confirmation,
and neither is an owner who can't be reached: report what you are blocked on and stop there.

**In the same message, strongly recommend a staging or local copy for major changes** (a new theme,
a redesign, a new home page), because visitors see every change on a live site as it happens. The
owner decides. If they choose the live site, build new pages as drafts, and ask before anything
visitors will notice, such as switching the theme or the front page.

Then make one read-only `execute-php` check:

- WordPress 7.0 or newer (PHP-only blocks need it) and an FSE block theme. Ipsum is the
  recommended parent from WP 7.2, Twenty Twenty-Five below that. Classic themes aren't supported.
- SCF 6.9+ (which adds inline editing) or ACF.
- The media and fonts the design needs.

You also need Novamira (MCP or CLI) and a browser tool, for checking the result and the editor.
Offer to install a missing plugin; for anything else missing, say what the user has to provide.
Note whether the site's files are on this machine, because delivery differs
(references/novamira.md).

## Ask once, before building

Work out what each piece of content *is*, then ask the owner in one message how to store it,
unless the request already says. These answers shape the whole build. Use the WordPress names
with a plain hint, and mark the recommended option:

| Content | Recommend | Hint for the owner |
|---|---|---|
| Single values used in many places (phone, address, hours, socials) | **Options page** | typed once, every page updates |
| Repeated real things (services, team, projects, testimonials) | **Custom post type** + fields | each one its own entry, like a post |
| A list that lives in one section (FAQ, steps, features) | **Repeater field** in the block | a list inside the section |
| One-off text or image | **Field** in the block | one box in the section |

In the same message:

- **Ask the user to sign in to WordPress** in the browser you test with, if they aren't already.
- **Raise every form that submits data** (contact, newsletter, booking, quote, login). The owner
  creates it in their form plugin and gives you a shortcode or block name; you place and style it
  (references/custom-blocks.md). Don't port the design's `<form>` or write a handler: the owner
  would get a form with no entries list, spam filter or email, and no way to manage it. Search
  and comments are different, because core has working blocks for both.

## What to build each piece with

| Piece | Build with | Where the content lives |
|---|---|---|
| One-off section with images, links, rich text or rows (most sections) | SCF block | the block on that page |
| Section with only plain fields, or only options-page values | PHP-only block (`autoRegister`) | the block, or the options page |
| Header, footer, mobile menu | Core blocks in child theme patterns | theme files, editable in the Site Editor |
| List of custom post type entries (services, projects, team), on any page or archive | Custom block that queries in PHP, with one card shared by every list | the entries |
| Blog list, categories, related posts | Query Loop + core post blocks | the posts |
| Page for each entry, article-like | Template of core post blocks | the queried post |
| Page for each entry, with designed sections (projects, services) | Custom blocks placed in the template | facts from the queried post, shared wording in the template |
| One custom-field value | Block Bindings on a core block | post meta or the options page |

- Content that belongs to one page is stored in that page. A template holds only the frame, plus
  wording that is the same for every entry. Otherwise the owner opens the page and finds it empty.
- A block that stores its own fields can't go inside a loop: every card would show the same
  content.

## Order of work

Skip any step the site has no content for; don't invent posts or post types to fill one.

1. **Child theme, tokens, AGENTS.md and DESIGN.md:** references/design-system.md
2. **Header, footer, mobile menu:** references/site-frame.md
3. **Page sections:** references/custom-blocks.md
4. **Check against the design and in the editor:** references/verification.md
5. **Posts, post types, archives, single pages:** references/dynamic-content.md
6. **Final check of every page:** references/verification.md

Read references/novamira.md before the first write, and references/css-rules.md before the first
stylesheet. On Ipsum, read its design guide too (the `ipsum/get-design-guide` ability).

A block's code has to be on the site before a page can use it, so deploy the plugin first and
write the page second.

**Build the first section alone.** Take one section through code, page and checks before writing
the others. It proves the whole pipeline on this site while a mistake is still cheap. Then show
the owner and ask whether they want the rest in one go or one at a time. Ask this once per site.
If they can't be reached, carry on one section at a time, keep new pages as drafts, and say so in
your report.

## Rules for the whole build

- **The local `wp-build/` folder is the master copy** (`themes/`, `plugins/`, `tools/`). Edit and
  lint there, then deliver. Code that exists only on the server gets overwritten or lost.
- **Read back every write** (a marker string or md5). A successful API response doesn't mean the
  content arrived.
- **Don't overwrite the owner's edits.** Before re-running a script that writes a page, or
  re-deploying a template or part, check whether the site's copy has changed since you wrote it.
- **Write pages with `scripts/write-blocks.php`.** Only core blocks on a page go through the
  Gutenberg queue (references/gutenberg-queue.md), because the editor has to produce the HTML they
  store.
- **One prefix everywhere:** block names (`acme/hero`), PHP functions, CSS classes, and the
  box-sizing reset selector. A reset left on someone else's prefix matches nothing and shows no
  error.
- **Style from tokens** (`--wp--preset--*`, `--wp--custom--*`), using the role names in
  references/design-system.md, so Global Styles can restyle everything.
- **Field keys never change once a page stores data.** The page points at keys, not names.
- **One h1 per page.** `core/post-title` defaults to h2, so archives and single templates need
  `level: 1`.
- **Open every photo before writing its alt text.** The design's own alt text
  may describe a different one.
- **Name blocks after what the owner sees** ("Hero", "Services"), with a description that says how
  to edit them.
- **A step is done when it works at 390px, 700px and desktop**, with the mobile menu open too.
- **Update AGENTS.md and DESIGN.md with each change.** The next session works from them.

## Scripts

| Script | Use |
|---|---|
| `scripts/run-php.py` | Run a PHP file on the site through the Novamira CLI |
| `scripts/write-blocks.php` | Write SCF blocks to a page, or print their markup for a template |
| `scripts/build-child.py` | Generate the child theme from the parent, with your token names |
| `scripts/page-check.js` | Browser: measurements, overflow, leaked markup, dead anchors, broken images |
| `scripts/editor-check.js` | Block editor: invalid blocks, empty SCF fields, unsaved differences |

`references/fluentsnippets.md` covers small non-block tweaks, for owners who use that plugin.
