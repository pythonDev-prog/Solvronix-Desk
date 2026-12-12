# Arabic / RTL support

Solvronix Desk mirrors itself when Frappe renders the session in a right-to-left
language. Direction switching is owned by Frappe: for `ar`, `he`, `fa` and `ps`
it sets `<html dir="rtl" lang="…">` in Desk, login and website pages. The
runtime also recognizes `ur` and supplies `dir="rtl"` if a language pack omits
it. The theme only adds the CSS and runtime fixes needed after that.

English and other LTR languages are untouched: every rule in `rtl.css` is scoped
under `html[dir="rtl"]`, and every runtime helper exits on LTR pages.

## Files

| File | Status | Purpose |
|---|---|---|
| `solvronix_desk/public/css/rtl.css` | **new** | All RTL mirrors: typography, toolbar, sidebar/rail, panels, forms, tables, Theme Studio, Workspace Classic, Smart Home, command palette, notifications, login (centered and split), mobile breakpoints. |
| `solvronix_desk/public/js/rtl.js` | **new** | Direction sync, directional SVG icon mirroring, and an RTL-aware `window.stClampToViewport`. No markup writes. |
| `solvronix_desk/hooks.py` | modified | Loads both files on Desk and on website/login pages, after the existing theme assets. Cache-buster versions bumped. |
| `solvronix_desk/public/js/workspace_layout.js` | modified | `fitMenus()` now measures the RTL edge (content overflows left, tools sit left) instead of assuming LTR. |
| `solvronix_desk/public/css/solvronix_desk.css` | comment only | Points future readers to `rtl.css`; the three baseline RTL dropdown rules stay. |
| `tests/test_rtl.py` | **new** | Guards scoping, asset order, system-font-only typography, runtime helpers and the Workspace RTL branch. |
| `tests/test_workspace_layout.py` | version bump | Tracks the `workspace_layout.js?v=9` cache-buster. |

## What is mirrored

- **Typography** — system Arabic stack only (`Segoe UI`, `Noto Sans Arabic`,
  `Noto Naskh Arabic`, `Geeza Pro`, `Dubai`, `Tahoma`, `Arial`). No bundled or
  downloaded font. Letter-spacing is reset because it breaks Arabic joins; code
  and keyboard hints keep a system monospace stack and LTR direction.
- **Shell** — top toolbar groups, tooltip side, sidebar/icon-rail borders and
  collapsed offsets, mobile drawer/rail/scrim offsets, page-head and form-section
  accent stripes, alerts.
- **Overlays** — All Options slides from the left, notification panel slides from
  the left, child-table slide editor opens on the left, Smart Home library opens
  on the left, Workspace Classic drawer and corner ribbon mirror.
- **Workspace Classic** — status-step chevrons use a mirrored `clip-path`,
  overlap and rounded end; menus anchor from the right; the menu-fitting
  measurement reads the correct RTL edge.
- **Theme Studio** — controls rail moves to the right (grid direction), search
  icon/padding, section toggles, toggles/switches, rename arrow and inspector
  scrollbar side.
- **Login** — split hero/form columns swap sides; field and password-eye icons
  swap sides; the centered card's field padding mirrors.
- **Icons and motion** — chevron/arrow `<use>` icons that point left/right are
  mirrored at runtime; slide/hover `translateX` directions are flipped.
- **Data** — Latin-first values (email, URL, phone, number, password) keep LTR
  direction inside the RTL form.

Charts stay LTR because numeric axes and legends are conventionally read
left-to-right even in Arabic UIs.

## Trying it

1. Set the user or site language to Arabic:

   ```bash
   bench --site erp.local set-config lang ar
   bench --site erp.local clear-cache
   ```

   Or use the theme's language switcher in the top toolbar (it reloads the page).

2. Check, in both Arabic and English:
   - Desk page head, forms, list/table and report grid
   - top toolbar, language menu, user menu, All Options
   - notification panel, command palette (`Ctrl+K`), child-table slide panel
   - sidebar tree and the optional icon rail, desktop and phone widths
   - Workspace Classic top bar, status steps, corner ribbon, app home
   - Theme Studio controls/preview and its contextual inspector
   - `/login` (centered card) and the split-screen login, including the
     password-eye icon
   - Smart Home widget grid and the widget library panel

3. Switch back to English and confirm nothing moved.

No `bench build` is required: these are plain files under `public/`. If the
browser still serves the old asset, clear the site cache and hard-refresh.

## Applying future developer updates

The RTL layer is additive. When the theme is updated:

1. **Keep the two new files.** Do not delete `rtl.css` / `rtl.js` during a theme
   merge, and keep their two `hooks.py` include lines.
2. **Bump the cache-buster** whenever either file changes:
   `rtl.css?v=1` and `rtl.js?v=1` in both `web_include_*` and `app_include_*`.
   Bump `workspace_layout.js` when its RTL branch is touched.
3. **Run the contract tests:**

   ```bash
   cd apps/solvronix_desk/tests
   /home/frappe/frappe-bench/env/bin/python -m unittest test_rtl -v
   /home/frappe/frappe-bench/env/bin/python -m unittest test_workspace_layout -v
   cd .. && node --test tests/workspace_layout.test.js
   ```

4. **Add an override for every new physical rule.** When a theme update adds a
   new panel/component that uses `left`, `right`, `margin-left`,
   `margin-right`, `border-left`, `border-right`, `text-align: left`,
   `translateX(…)` or a directional `clip-path`, add a matching rule in
   `rtl.css` under `html[dir="rtl"]`. Keep LTR declarations where they are.
5. **Prefer logical properties in new code.** New theme CSS can use
   `margin-inline`, `padding-inline`, `border-inline`, `inset-inline` and
   `text-align: start/end`; those need no RTL override. Reserve physical
   properties for designs that intentionally stay visual-left/right.
6. **Check runtime layout maths.** Any new JavaScript that measures
   `getBoundingClientRect()` or writes `style.left` / `style.right` needs an
   RTL branch (see `fitMenus()` and `clampRtl()`), because fixed-position
   dropdowns cannot be mirrored by CSS alone.
7. **Deploy normally** (`bench --site <site> migrate`, then
   `bench --site <site> clear-cache`). No database migration or rebuild is
   needed for these assets.

## Rollback

Remove the two `rtl.css` / `rtl.js` entries from `web_include_*` and
`app_include_*` in `hooks.py`, delete the two new files, and clear the site
cache. The three baseline dropdown RTL rules in `solvronix_desk.css` can stay;
they are harmless on their own.
