# The Gutenberg queue: pages that contain core blocks

Read this only when you write or change core blocks (Group, Paragraph, Shortcode…) on a page.
Pages made only of the site's own blocks, and adding one of those blocks to any page, need no
queue (references/novamira.md, "Writing pages").

Core blocks store finished HTML that only the editor's JavaScript can produce. The queue takes
blocks as JSON and saves them through the real editor in a browser tab, so don't write that HTML
by hand.

## Contents
- Writing a page
- Changing a page that already has content
- What the queue refuses
- Finalizing in the browser

## Writing a page

1. Create the page first with execute-php (`wp_insert_post`); the queue targets a real post ID.
2. Add a pending change per page: `{target_id, block_spec: [{name, attributes, innerBlocks}]}`.
   The first call creates a draft batch. Put related pages in one batch.
3. Enable batch finalization.
4. Finalize in the browser (below) and poll the returned `poll_url` until `"finalized"`.
5. Read the page back and check a marker string.

Use preset slugs in attributes (`backgroundColor: "dark"`, `var:preset|spacing|50`) so the owner
gets the normal editor controls. A small inline SVG in a nested `core/html` block is fine.

## Changing a page that already has content

A pending change **replaces the whole page**; there is no insert. To add or edit core blocks, read
the page, change the tree, and queue the whole tree:

1. Save a revision (`wp_save_post_revision()`), so the owner has a one-click undo. It returns null
   when the latest revision already matches, so check with `wp_get_post_revisions()`.
2. `gutenberg-get-content` with a `max_depth` above its default of 4. Deeper blocks are otherwise
   cut off **silently**, and you would write the page back without them.
3. Check the read is complete: no block has `inner_block_count > 0` with empty `innerBlocks`, and
   the total number of blocks, counted at every level, matches what you are about to queue. The
   number of top-level blocks proves nothing.
4. Drop the `core/freeform` nodes that hold only whitespace. They are the blank lines between
   blocks and would come back as Classic blocks.
5. If the read returns `pending_gutenberg_change`, finalize or inspect that batch first. You are
   looking at the live page, not the queued one.

Attributes missing from the read are at their default, not lost.

## What the queue refuses

- A page whose top-level blocks are all `core/html` or Classic. `allow_raw_html` turns that off,
  but the owner can't edit raw HTML, so build blocks instead.
- `gutenberg-write-content` skips the queue but accepts only Novamira's own `novamira/*` blocks.

## Finalizing in the browser

If the user is signed in to WordPress in your browser, open
`wp-admin/admin.php?page=novamira-gutenberg-finalize` and then start polling. The open tab does
the work, usually in under a minute.

If nobody is signed in and the user is fine with you opening a session: create an admin access
link, `curl -X POST` its exchange URL with the headers `X-Novamira-Admin-Access-Token` and
`X-Novamira-Admin-Access-Nonce`, and open the one-time `login_url` it returns.

- **A batch that stays pending** usually needs one reload of the finalize tab. Don't queue it again.
- **Sessions from access links last about 30 minutes.** If wp-admin asks for a login, make a new
  link. Queued work is kept.
- Poll responses can contain control characters that break strict JSON parsers. Search for the
  status text, or use `gutenberg-get-pending-batch`.
- Novamira before 1.11.3 turned `\u0026` into `u0026`. If a page shows a bare `u0026`, fix it with
  `parse_blocks()`, `serialize_blocks()` and `wp_update_post(wp_slash(…))`. `\u0026` with its
  backslash is normal.
