/**
 * Editor check: paste into the browser's JavaScript tool in the block editor or Site Editor.
 *
 * Reads only. Wait until the canvas has loaded. Everything under `problems` should be empty.
 * To run it again later, call editorCheck().
 *
 * `differsFromStored` compares what the editor would save with what is stored. "Unsaved changes"
 * can't be used for that: SCF blocks mark a page as changed whenever they load.
 */
window.editorCheck = async () => {
  const { select } = wp.data;
  const blocks = [];
  const walk = (list) => list.forEach((b) => { blocks.push(b); walk(select('core/block-editor').getBlocks(b.clientId)); });
  walk(select('core/block-editor').getBlocks());
  if (!blocks.length) return 'No blocks yet: wait for the editor to load, then run this again.';

  const label = (b) => (b.attributes?.metadata?.name ? `${b.name} (${b.attributes.metadata.name})` : b.name);

  // SCF data without its field keys: the block shows text, but its fields are empty in the side panel.
  const missingKeys = blocks.filter((b) => b.attributes?.data && typeof b.attributes.data === 'object').flatMap((b) => {
    const data = b.attributes.data;
    const lost = Object.keys(data).filter((k) => !k.startsWith('_') && !k.startsWith('field_') && !(('_' + k) in data));
    return lost.length ? [`${label(b)}: ${lost.join(', ')}`] : [];
  });

  const editor = select('core/editor');
  const type = editor.getCurrentPostType();
  const id = editor.getCurrentPostId();
  let differsFromStored = [];
  try {
    const base = select('core').getPostType(type)?.rest_base || type;
    const space = select('core').getPostType(type)?.rest_namespace || 'wp/v2';
    const stored = (await wp.apiFetch({ path: `/${space}/${base}/${id}?context=edit` })).content.raw.trim();
    const now = editor.getEditedPostContent().trim();
    if (stored !== now) {
      let i = 0;
      while (i < stored.length && stored[i] === now[i]) i++;
      differsFromStored = { at: i, stored: stored.slice(Math.max(0, i - 40), i + 80), editor: now.slice(Math.max(0, i - 40), i + 80) };
    }
  } catch (e) {
    differsFromStored = 'not checked: ' + (e.message || e);
  }

  return JSON.stringify({
    editing: `${type} ${id}`,
    blocks: blocks.length,
    problems: {
      invalid: blocks.filter((b) => b.isValid === false).map(label),
      unknown: blocks.filter((b) => b.name === 'core/missing').map((b) => b.attributes.originalName),
      missingKeys, differsFromStored,
    },
    topLevel: select('core/block-editor').getBlocks().map((b) => ({ block: label(b), clientId: b.clientId })),
  }, null, 1);
};
await editorCheck();
