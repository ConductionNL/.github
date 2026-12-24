---
name: reusing-the-files-app-outside-the-files-page
description: "What of Nextcloud's Files app can be reused on another app's page (actions, New menu, Viewer) and what cannot (the list, the NC 34 sidebar, inline rename), and the versioned @nextcloud/files scope that silently empties the menu when two majors are on the page"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed8de7fd-8775-4fc4-a96a-4bed77928131
  modified: 2026-09-13T06:05:13.458Z
  hub: hub_ui-layer-traps
  visibility: public
---

Learned 2026-09-13 building CnFilesBrowser (nextcloud-vue #1137) for dossiq's case page.

**Reusable on any page, once the host asks for it server-side.** Dispatch
`OCA\Files\Event\LoadAdditionalScriptsEvent` and call
`Util::addScript('files', 'init')` from the page controller: the Files app and
its plugins then register their file actions (download, delete, favourite,
move and copy, tags, lock, reminders, sharing status) and their New menu entries
(new folder, templates, **create file request**) into the registry
`@nextcloud/files` reads. `OCA\Viewer\Event\LoadViewer` puts `OCA.Viewer.open`
on the page. Verified: 33 actions, four New entries, the Viewer over the page.

**Not reusable.** The Files list itself (column filters, selection bar), its
inline rename (turns the list's own name cell into an input; the action runs
and nothing happens), folder navigation through the list, and on Nextcloud 34
the details sidebar: `LoadSidebar` loads six scripts but the sidebar is a
Pinia store bound to the Files router and node list (`OCA.Files._sidebar`,
no `OCA.Files.Sidebar.open`). Offer Show in Files (`/f/{fileid}`) instead.

🔴 **The registry is versioned, and a wrong major reads a dead global.**
`@nextcloud/files` 4.x keeps everything under `window._nc_files_scope.v4_0`;
3.x read `window._nc_fileactions`, which the server's plugins never write. A
3.x copy sees an empty registry while the page holds thirty actions, and so
does a 4.x consumer that still resolves a nested 3.x copy under
`node_modules/@conduction/nextcloud-vue/node_modules` (npm keeps the old
satisfied version there after an `npm install --no-save` at the root). The
symptom is a menu with only your own entries and no error anywhere.

**Two more traps met on the way.** The `View` constructor throws from
`data()` unless `icon` is an SVG string, taking the whole tab down. The DAV
client's `putFileContents` refuses a browser `File` ("Cannot calculate data
length"); an axios PUT to the DAV url with `If-None-Match: *` uploads with
progress.

**Nextcloud DI.** A nullable constructor parameter with a default is handed
its default, not the service; and a registrar that builds a controller by
hand (`registerService` with a factory) silently drops any dependency you add
to the constructor until the factory passes it too.

**Two things learned on the demo round (2026-09-13).** `NcBreadcrumbs` folds
the middle crumbs behind an ellipsis whenever the trail is wider than its
box, so a uuid folder name (352px) at a 620px toolbar hides the register crumb
even though every crumb is in the DOM; check `.vue-crumb--hidden` before
calling a crumb missing. And an overlay built from one branch of a stacked PR
set lacks every sibling PR's fix (the tabs height fix in #1134 was gone from
the #1137 overlay): for a demo overlay, build a throwaway local merge of the
open branches, copy `dist/` and `src/`, and delete the branch.

Related: [[hub_ui-layer-traps]], [[patterns]].
