# Checking the work

Check each step as you finish it, then every page at the end: a template or shared style can break
a page you finished earlier.

## Contents
- On every page
- Beside the original design
- Behaviour
- In the editor
- Screenshots

## On every page

Run `scripts/page-check.js` in the browser at 390px, 700px and desktop, plus the design's own
breakpoints. It reports sideways overflow and the element causing it, leaked block comments and
editor attributes, dead `#anchor` links, broken images, missing or extra h1s, and the measurements
of each section. Look at a screenshot at each width too.

Also check that the page returns 200, and that it contains what you just wrote.

The usual cause of overflow is a missing box-sizing reset (references/css-rules.md).

## Beside the original design

If the design is a web page, serve it, open it in a second tab and run `page-check.js` in both at
the same width. Compare the numbers. A 24px strip between sections or a headline 14px too big is
easy to see in a table and easy to miss in a screenshot.

## Behaviour

- **Focus:** a mouse click on a link shows no ring, and a real Tab key press does. Calling
  `.focus()` from a script counts as the keyboard, so it can't test the mouse.
- **Mobile menu:** the close button is on top (`document.elementFromPoint`), it closes the menu,
  and tapping a same-page link closes the menu and scrolls.
- **Tabs, filters and sliders:** work by keyboard, and the content is readable without JavaScript.

## In the editor

Do this for every custom block, and again after changing a field group. The front end can look
right while SCF doesn't know a field, because it falls back to the raw value.

1. Open the page in the block editor and run `scripts/editor-check.js`. It lists invalid blocks,
   blocks whose fields are missing, and whether the editor would save something different from what
   is stored.
2. Select each new block and look at the side panel: rows present, image thumbnails set, dropdowns
   on the right value. The preview should look like the design.
3. For inline editing, click a text and type, then click an image or link and see its pop-up open.
   Click a link in the preview too: nothing should load.
4. Open the header, footer and mobile menu patterns and each template in the Site Editor, and run
   the script there as well.

**Type only on a copy of the page.** Autosave writes a draft's edits into the real post, so test
text ends up in the content. Duplicate the page, test, and delete the copy.

Some browser tools ask the user to approve each click. Prefer reading and measuring, and group the
clicks you need.

## Screenshots

- Lazy-loaded images can be grey boxes in full-page captures. `page-check.js` tells you whether an
  image is really broken.
- Give the screenshot tool an output path, or files land in the project folder.
