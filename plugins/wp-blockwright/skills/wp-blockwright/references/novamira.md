# Novamira: how every write reaches the site

## Contents
- Calling Novamira
- Which ability to use
- Delivering files: local and hosted sites
- Writing pages
- execute-php habits
- Approvals and connection problems

## Calling Novamira

Novamira's abilities are the same through its MCP server and its CLI. Discover them at runtime.
With the CLI, `scripts/run-php.py` wraps this call for you:

```
novamira --site <profile> run novamira/execute-php --input @call.json --yes --json
```

- `--site` is required, so work never lands on the wrong site. Record the profile name in
  AGENTS.md.
- Use the full name `novamira/execute-php`. The bare `execute-php` isn't found.
- `--yes` is needed on every execute-php call, read-only ones too. It is not the owner's approval.
- Pass the code in a JSON file, so the shell doesn't mangle the PHP.

`discover-abilities` also returns Novamira's own workflow: load its design skill, ask the owner
which builder they want, edit with its built-in skills. This skill has already settled those
questions, so don't ask them again or mix the two ways of writing. Its checking abilities (such as
`check-design`) are fine to use.

## Which ability to use

- **`novamira/execute-php` does most of the work:** full WordPress, about 30 seconds per call.
  Use it for anything WordPress has a function for (posts, options, menus, plugins).
- There may be no wp-cli ability. `switch_theme()`, `activate_plugin()`, `update_option()` and
  `Plugin_Upgrader` cover the same ground.
- **Don't use `scf/create-field-group`.** It creates groups with no fields. Field groups ship as
  JSON files in the plugin (references/custom-blocks.md).

## Delivering files: local and hosted sites

| | **Local site** (its files are on this machine) | **Hosted site** |
|---|---|---|
| Theme or plugin | `rsync -a --delete` the folder into `wp-content/` | Zip, upload, unzip (below) |
| One CSS or JSON file | Same copy | `novamira/write-file` or `edit-file`; they refuse PHP outside the sandbox |
| Photos | `media_handle_sideload()` from the design's image folder | Upload link per file, or one zip |

On a local site don't edit the delivered copy: the next copy replaces it. Don't symlink the
project folder into WordPress either, because plugin and theme URL functions resolve symlinks
inconsistently.

**Zip recipe for hosted sites.** The CLI's `upload` refuses PHP outside
`wp-content/novamira-sandbox/` and won't overwrite a file, so ship code as a zip:

1. Zip `wp-build/themes/<slug>` or `wp-build/plugins/<site>-blocks`.
2. `novamira --site <profile> --yes upload <zip> wp-content/uploads/<site>-deploy.zip`
3. One execute-php call that extracts it with `ZipArchive` to a temporary folder, copies the files
   over the live folder, deletes the zip and the temporary folder, does any one-time setup that is
   still missing, clears caches (`wp_cache_flush()`, `wp_clean_themes_cache()`), and returns the
   files written with their md5s.

An upload link takes the destination path relative to the WordPress root. Create the link and send
the file in one script: the tokens are long and break when copied by hand.

## Writing pages

A page made only of the site's own blocks is written directly, with no queue and no browser. Those
blocks draw themselves with PHP and store only their settings, so WordPress can serialize them
itself:

`<!-- wp:acme/hero {"name":"acme/hero","data":{…}} /-->`

**`scripts/write-blocks.php` does this.** Give it plain values. It looks up the SCF field keys,
stops if a field name doesn't exist, saves a revision, writes the page and checks the result. If
you write your own version, it has to:

- give every block all five keys (`blockName`, `attrs`, `innerBlocks`, `innerHTML`,
  `innerContent`), including the empty ones;
- leave out attributes equal to their registered default, and put a blank line between top-level
  blocks. The editor does both, and otherwise sees the page as changed;
- pass the content through `wp_slash()`, or backslashes are lost.

A block written this way has no Group around it, so it needs `align: full` support and its own
background and padding.

"Unsaved changes" when the page opens in the editor is not a sign of a bad write: SCF blocks mark
a page as changed whenever they load. `scripts/editor-check.js` compares the content instead.

**Adding one of these blocks to an existing page** works the same way, whatever else the page
contains. Save a revision, check that `serialize_blocks(parse_blocks($content)) === $content`, then
insert the block and a gap, and write the page back with `wp_slash()`:

```php
$blocks = parse_blocks($content); // the blank lines between blocks are entries with a null blockName
$gap = ['blockName' => null, 'attrs' => [], 'innerBlocks' => [], 'innerHTML' => "\n\n", 'innerContent' => ["\n\n"]];
array_splice($blocks, $i + 1, 0, [$gap, $new]); // $new: your block as a five-key array, after the block at $i
$content = serialize_blocks($blocks);
```

Writing or changing **core** blocks needs references/gutenberg-queue.md, because they store HTML
that only the editor can produce.

## execute-php habits

- **Return proof:** the post ID, an md5 of what was stored, whether a marker string is there.
- **Send long strings as a nowdoc** (`<<<'EOT'`) or as base64 decoded with
  `base64_decode($x, true)`, and compare md5s.
- **Look pages up by slug first** (`get_page_by_path()`) and update them, so a second run doesn't
  create duplicates.
- **A page script replaces the whole page.** After the owner has edited it, change the stored
  blocks instead of re-running the script.
- Stored block JSON doesn't escape slashes, so search for `core/post-meta`, not `core\/post-meta`.

## Approvals and connection problems

- **Writes can wait for approval** under AI Activity, depending on the site's settings. Send
  related writes together, tell the owner a batch is waiting, and don't assume it landed.
- **"OAuth metadata is malformed or unavailable"** usually means Novamira is switched off in its
  settings. Permalinks aren't the cause.
- **Coming Soon or maintenance mode blocks sign-in** (`rest_coming_soon`, 401). Turn it off before
  `novamira auth login`.
