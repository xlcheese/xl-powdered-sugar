# Hover Zoom Launchers – project notes

## Test extension 0.1 (hover-zoom-extension-test@local, separate folder)
- Adds the zoom to Cinnamon's own Panel Launchers applet
  (panel-launchers@cinnamon.org), without replacing it. Built from applet.js
  v1.27: same animation code; ZoomLauncher attaches to Cinnamon's
  PanelAppLauncher (its actor = hover, its icon = measured and hidden while
  zoomed, getAppInfo(), launch()); a ZoomHost per running Panel Launchers
  applet plays the part of our applet; the extension shares one settings set.
- Finds applets with AppletManager.getRunningInstancesForUuid(); watches the
  panels' left/center/right boxes (actor-added/removed) for applets coming and
  going, and each applet's launcher box for rebuilds (list, icon size,
  orientation).
- Cinnamon's tooltip is held back (preventShow) while attached; ours rides on
  the zoomed icon. Restored on disable.
- Cinnamon's launchers have their own click animation (icon to 70% and back,
  3 times, ~1.2 s, in _animateIcon). It plays on the hidden panel icon, so it
  isn't seen while zoomed. Our zoom-out no longer clears the icon's
  animations (only opacity), so it can't leave the icon part-shrunk.
- Internals relied on (could change in Cinnamon updates): applet.myactor,
  applet._launchers, applet.icon_size, launcher.actor/.icon/._tooltip,
  getAppInfo(), launch(), panel._leftBox/_centerBox/_rightBox.
- Extension metadata needs "cinnamon-version" (set to ["5.4"]).
- Tested: works on stock Panel Launchers in the top, left and bottom panels,
  just like the stock applet but with our animations. The extension route
  looks viable; next proof is the window lists.
- 0.2: new setting "Hide the theme's hover highlight" (on by default). The
  theme draws a background behind a hovered launcher (:hover style). On each
  hover change we remove the "hover" style pseudo-class right after St adds
  it: the launcher still tracks hover (our zoom, Cinnamon's tooltip), the theme
  just isn't told. Works with any theme. Put back on detach/disable.
  Tested: works.
- Click animation set (later): Press (default), Pulse, Hop, Ripple, Jello
  (squash and stretch, wide-short then tall-narrow, a few quick wobbles that
  settle), Off; Push for Spin.

## Test extension 0.3 – Grouped Window List
- Restructured: ZoomLauncher now takes an adapter ("item": actor, icon,
  gicon, name, launch, optional attach/detach, zonePress/zoneRelease,
  menuActor, ownTooltip). One host class per Cinnamon applet type
  (PanelLaunchersHost, GroupedWindowListHost) on a shared ZoomHost that
  attaches to new icons and lets go of removed ones (no full rebuild when a
  window opens or closes).
- Grouped Window List (grouped-window-list@cinnamon.org): every AppGroup on
  every workspace (applet.workspaces[i].appGroups). Watches the applet actor
  (workspaces swapped in/out) and each workspace container (apps added and
  removed). Measures and hides group.iconBox (the applet swaps the icon
  inside it). Overlay and click zone kept just below the thumbnail popup
  (group.hoverMenu.actor). Clicks on the zoomed part go to the applet's own
  onAppButtonPress/onAppButtonRelease, so they act exactly like panel clicks.
  Our tooltip off there (it has thumbnails and its own tooltip).
- If an icon's actor is destroyed (last window closed) the zoom lets go at
  once (destroy signal) and the host re-syncs.
- Known: the window-count and notification badges sit on the panel icon and
  are covered by the zoomed icon while zoomed.

## Test extension 0.4 – drag-to-reorder fix
- Bug: with the extension on, dragging a stock launcher to a new spot snapped
  back on release. Cause: Cinnamon's dnd.js picks the drop target with
  get_actor_at_pos(Clutter.PickMode.ALL), which also finds non-reactive and
  fully transparent actors. Our idle zoom copies (opacity 0 but still shown in
  Main.uiGroup) and the click zones were found instead of the launchers box,
  which has the acceptDrop handler.
- Fix: zoom copies are hidden (hide()) when not zooming, shown in
  _setupOverlay. A DND drag monitor stops every zoom, neighbor lift and
  fisheye the moment any drag starts, removing click zones too, and zooming
  stays off while DND.isDragging() (checked every 200 ms to notice the end).
- Same fix covers Grouped Window List reordering.

## Test extension 0.5 – drag hold
- 0.4 report (Spin): the drop only showed once the animation ended, and with
  the pointer still on the panel the dropped icon spun forever.
- Cause: Panel Launchers' acceptDrop moves the same actor in the box
  (_reinsertAtIndex, no rebuild) and drag-end calls actor.sync_hover(). The
  icon got hovered again before the panel had laid it out in its new spot, so
  the zoom started at the old spot with the real icon hidden, and the hover
  area there kept it zoomed.
- Fix: an extension-wide dragHold.
  - Starts on the stock draggable's 'drag-begin' signal (adapter field
    `draggable`: launcher._draggable / appGroup._draggable), which fires before
    the first drag motion. The DND drag monitor stays as a catch-all for
    other drags.
  - Every zoom, neighbor lift, fisheye, tooltip and click zone stops at once.
  - Phases checked every 50 ms: dragging, then settling (300 ms after the drag
    ends), then held until the pointer leaves the icon it was over.
  - On release, any other icon under the pointer zooms as if just entered.
- Hover handler moved to ZoomLauncher._onHover(), tooltip setup to _initTip().

## Test extension 0.6 – vanishing Grouped Window List icons
- Report: hovering over several GWL icons, icons vanished (screenshot showed
  a faint zoomed icon through the panel).
- Cause: _keepUnder put the zoom just below the thumbnail menu. Cinnamon
  stacks a panel's popup menus *below the panels* (popupMenu.js open()), so
  once an icon's thumbnail menu had been opened, its zoom went under the
  panel while the real icon was hidden.
- Fix: the zoom always goes to the top of Main.uiGroup. When the thumbnail
  menu is open (adapter field `menu`: group.hoverMenu, watched through
  'open-state-changed'), the menu is lifted to the top, above the zoom, one
  idle after it opens.

## To do (extension, next revision)
- Bring back "Icon size at rest" (0 = panel default), as in the applet. It was
  left out of the extension schema (with launchers, spacing and size-info)
  because the stock applets size their own icons. Adding it back means
  setting the stock applet's icon size ourselves: Panel Launchers'
  icon_size, Grouped Window List's group iconSize. Restore the stock size
  when the extension is turned off.
  - Uses the user liked: a rest size larger than the panel makes icons poke
    out past the panel even at rest.
- Bring back "Spacing" too: with a large zoom it gives the icons elbow room.

## Test extension 0.7 – Grouped Window List: tooltip and thumbnails
- 0.6 findings: GWL's name tooltip (apps without windows) was under the zoom;
  thumbnails covered the zoom; moving onto the thumbnails ended the zoom.
- Tooltip: our riding tooltip is now used on GWL too, only for apps without
  windows (adapter tipWanted). GWL calls tooltip.show() directly (preventShow
  only blocks the timer path), so attach() shadows show() on that tooltip
  instance with a no-op and detach() deletes it again.
- Thumbnails: while zoomed, the open menu is moved out past the zoom with
  translation (by the zoom's reach beyond the panel, zoneRect) and kept on
  top. Translation is cleared when the menu closes.
- The zoom (and Spin) is kept while the pointer is on the open thumbnail menu
  (plus MENU_GAP 8 px around it). Moving from the icon onto its zoom calls
  hoverMenu.onMenuEnter(null), so GWL doesn't close the thumbnails; leaving
  the zoom calls onMenuLeave(null) (adapter zoomEnter/zoomLeave).

## Test extension 0.8 – tooltip styling, thumbnails left open
- Tooltip had no background or padding on Mint-Y: Cinnamon's panel tooltips
  are St.Label({name: "Tooltip"}) and themes style #Tooltip. Ours now has
  that name too (plus the "tooltip" class).
- "Show tooltips" switch removed: our tooltip always stands in for
  Cinnamon's, following each applet's own behavior (Panel Launchers: always;
  GWL: apps without windows). Cinnamon has no option to turn these off.
- Thumbnails stuck open when moving straight on to the next icon: the next
  icon's zoomIn calls zoomOut on the others, which stopped the poll before
  it could call onMenuLeave. zoomOut now calls _zoomLeft() itself.

## Applet v1.28 / test extension 0.9
- Spin is the default style out of the box (both schemas): zoom-style spin,
  zoom 100 %, lift 0 (Spin's own sizes).
- Slow moves from the thumbnails back to the icon closed the thumbnails (only
  when the zoom reaches past the panel, i.e. the menu is pushed out). The
  pointer sat in the 8 px gap, counted as "on the menu", while GWL's own
  menu leave closed it after 50 ms. Now only the menu itself counts as the
  menu; the gap counts as the zoom, so onMenuEnter is sent at once.
- GWL badges (window count, notifications) ride on the zoomed icon:
  Clutter.Clone of each visible badge inside the overlay (above the spinner,
  so they don't turn), scaled 1/startScale and placed from its screen
  position, so it lines up at rest and grows with the zoom. The original is
  set to opacity 0 meanwhile (a clone draws its source whatever the
  source's opacity) and restored in _finishOut/destroy. Adapter field
  `badges`.

## Test extension 0.10 – sharp badges, hover bridge, Fisheye thumbnails
- Badge copy was blurry when zoomed (a Clutter.Clone scaled up). Now our own
  copy is built at full zoom size from the badge's theme classes (St.Widget
  + St.Label, same style classes, font size and border radius times the zoom
  ratio, padding 0), so it is drawn sharp at full zoom and scaled down at
  rest. Falls back to the Clone if the theme can't be read.
- Slow moves from the thumbnails back to the icon still closed them: the
  gap between the pushed menu and the zoom was wider than the 8 px margin
  (the menu's own offset from the panel), so the zoom ended there. Now, while
  the menu is open, the bounding box of the zoom and the menu (the "bridge")
  keeps the zoom; only the menu itself counts as the menu.
- Fisheye: moving from a zoomed icon to its thumbnails closed them at the
  panel edge (no zoomEnter in Fisheye). The fisheye tick now: finds the icon
  whose menu is open (owner); the bridge keeps the effect going; on the
  menu or in the gap the owner is held at full zoom; off the panel icons it
  sends zoomEnter to the owner (or the focused icon), and zoomLeave when the
  target changes or the fisheye stops.

## Test extension 0.11 – the random hole
- Still a random hole between thumbnails and icon (both normal styles and
  Fisheye), found only after many trips. Cause: a race. Leaving the menu
  makes GWL close it 50 ms later (setTimeout) unless onMenuEnter comes
  first; our pointer check runs every 40 ms (Fisheye 16 ms), and with timer
  jitter it sometimes came after the close.
- Fix: we listen to the menu actor's own leave-event (connected after GWL's
  handler) and, if the pointer is on the zoom or in the gap, send
  onMenuEnter at once, and again in a high-priority idle in case we ran
  before GWL. Fisheye: the same on the icon's hover-false.
- Fisheye: thumbnails -> back to icon -> next icon left the old thumbnails
  open. The open menu's owner was always the target, even on the panel, so
  the old icon kept being told the pointer was still on it. Target logic is
  now one method (_fisheyeMenuSync): a hovered panel icon wins; the owner
  only while on its menu or in the gap off the panel; otherwise the focused
  icon. Changing target lets the old one go (zoomLeave).

## Test extension 0.12 – per-applet pages, icon size at rest, spacing
- Settings pages: "Panel Launchers", "Grouped Window List", "General".
  Each applet page: on/off switch, Hover animation (style picker), speed,
  Fisheye reach, zoom, lift, neighbor lift, icon size at rest, extra
  spacing. Keys carry the applet's prefix (pl-, gwl-); hosts read them with
  _get(key). General: hide-theme-hover, debug log (and the hidden
  artwork/grow/shrink overrides, shared).
- Off: no host for that applet; it is left exactly as Cinnamon draws it.
- style_picker.py works per page: prefix taken from its key
  ("pl-zoom-style" -> pl-zoom-percent, pl-lift, pl-style-sizes). Tested with
  a fake handler: pages don't affect each other.
- Old (unprefixed) extension settings are not carried over: both pages start
  at the defaults (Spin).
- Icon size at rest (0 = the applet's own):
  - Panel Launchers: sets applet.icon_size and calls _reload(). Its
    launchers shrink an icon that doesn't fit (_updateIconSize); that method
    is patched once on the launcher class to skip shrinking while our size is
    set (applet._hzlRestSize), so icons can poke out. on_panel_height_changed
    and on_panel_icon_size_changed are wrapped on the applet instance so our
    size comes back after a panel change. All undone when off.
  - Grouped Window List: setActorAttributes and setMargin wrapped on each
    app icon (instance properties, deleted again to restore). The app list
    is a ScrollView that clips to the panel: clipping is turned off while the
    rest size is larger than the panel, so icons can poke out. (If the list
    has more apps than fit and scrolls, icons outside the visible part might
    show; to watch.)
- Spacing (extra, 0 = theme's own): Panel Launchers: box style spacing =
  theme spacing + extra. Grouped Window List: margin after each icon =
  applet's spacing + extra (in its own setMargin).

## Name, repo, icon
- Name: xl-Powdered Sugar (display name may be "xl-Powdered Sugar Animated
  Icons"). Planned UUID: xl-powdered-sugar@xlcheese.
- Repo: https://github.com/xlcheese/xl-powdered-sugar (GPL-3.0). Layout for
  now: extension/ (test files, still hover-zoom-extension-test@local),
  art/ (icon drawings), NOTES.md.
- Icon: D5 (art/D5-cinnamon-thin-swirl-tan.svg): tilted cinnamon tile with a
  thin cream swirl and sugar dusting, upright tan tile behind. icon.png
  (256 px) in the extension folder: Cinnamon's settings window uses
  icon.svg/icon.png from the xlet folder (else metadata "icon", else the
  default gear). Spices: files/UUID/icon.png, square; screenshot.png
  required; README.md optional and shown on the site.

## Release Checklist (each new Cinnamon version, and before a Spices update)
The extension reads Cinnamon's own applets from the inside (_launchers,
workspaces/appGroups or appLists/appList, _windows, manager_container,
WindowPreview), so a Cinnamon update can change them. On each supported
version, X11 and Wayland where possible, with the extension on:

1. Panel Launchers: add, remove and drag to reorder a launcher; hover and
   click animate; the new launcher animates without a toggle.
2. Grouped Window List: open and close windows; switch workspaces; hover
   thumbnails stay open on the zoom and close when the pointer leaves;
   window-count number rides on the zoom; app launch animation follows.
3. Window List: open and close windows; a title change updates our tooltip;
   thumbnails open past the zoom, follow, and close (icon -> title -> up
   onto the thumbnail must close it, see 1.0.3).
4. Fisheye on each applet: slow and fast sweeps, no row jump, thumbnails.
5. Show Desktop and the menu button joined, also with a separator between.
6. Lift shadow shows with Hop or a zoom above 100%.
7. Turn the extension off while an icon is zoomed or spinning, then on:
   icons, spacing, badges and tooltips come back as Cinnamon draws them.
8. Settings window: style pickers draw, values save, zero shows "0".
9. GitHub Actions "Checks" is green (syntax, JSON, translations, .pot,
   validate-spice).

## 1.0.4 – Spin direction from the edge of a Window List button
- User: Window List, sweep left into the right edge of a button, top half:
  the icon spun whichever way it last spun. Panel Launchers, Grouped Window
  List and the top and left edges of a Window List button were fine.
- Cause: _readSpinDir only chose a direction when the pointer's path ran
  clearly round the icon, |cross| > 0.2 * rlen * vlen, i.e. relative to how
  far from the icon the pointer came in. On a wide Window List button the
  pointer enters far to the side, heading almost at the icon, so the test
  failed and the last direction was kept.
- Fix: measure how far the line of travel passes from the icon's center
  (miss = cross / |v|) against the icon's size: |miss| > 0.1 * size picks the
  side (same threshold as before for an icon entered at its own edge, so
  Panel Launchers and Grouped Window List behave as before). Entered farther
  than one icon size away, a mostly sideways sweep (|vx| > 2|vy|) counts as
  straight sideways, and mostly up-down as straight up-down, so a pixel of
  wobble can't flip the side. The debug line logs the miss distance.
- Checked by hand: right edge, top half, moving left -> counter-clockwise
  (also with 1px drift up or down); bottom half -> clockwise; straight at
  the center -> last direction.
- User confirmed on the panel: the direction is right from the Window List
  button edges.
- Not in the Spices pull request yet (it holds 1.0.3).

## 1.0.3 – thumbnail stuck open; badge opacity; automatic checks
- User (video): Window List, hover the icon until the thumbnail opens, move
  right onto the title, then up onto the thumbnail: it stayed open after
  the zoom ended, until another icon was hovered. Not seen before; the
  0.39–0.42 fixes covered placement and Fisheye.
- Why it can stick: the applet closes the thumbnail on the button's leave;
  our hide wrapper keeps it while zoomed and the pointer is on the zoom
  (hoverRect includes the whole button + 2 px, so leaving the title upward
  passes through it). The applet then thinks it's closed and never closes
  it again; our own close at zoomOut evidently didn't run in this path (the
  exact path wasn't pinned down from the code).
- Fix: after keeping a thumbnail, a 100 ms guard (_guardPreview) watches it:
  once the pointer is neither on the zoom (while zoomed) nor on the button,
  it closes it; back on the button it hands over to the applet. Button
  test by position (_pointerOnButton), also in _closePreview, instead of
  has_pointer. User confirmed: the thumbnail no longer sticks.
- Badges (from an outside review): one already hidden (opacity 0) is left
  alone, and the original opacity is restored exactly (was `op || 255`).
- .github/workflows/checks.yml: node --check, py_compile, JSON, ASCII
  metadata + uuid, msgfmt -c on .po (template syntax only), .pot up to date
  (strings only), and Linux Mint's validate-spice fetched from their repo.

## Spices status
- PR linuxmint/cinnamon-spices-extensions#1268 holds 1.0.1 (opened 2026-12-13).
  Its validate check fails at startup (repo's pull_request_target policy),
  not our files.
- 2026-12-26: 1.0.3 pushed to the same PR branch (commit 359a5b8), so the
  PR now holds 1.0.3 (6.2 support, thumbnail and badge fixes). Still
  waiting for a first review. Ping politely mid-January if quiet.
- Updating the PR: git pull here, cp -r the Spices folder into
  ~/cinnamon-spices-extensions, validate-spice, commit, push. Copy only the
  Spices folder (a hand-copied NOTES.md once slipped into a commit).

## 1.0.2 – Grouped Window List on Cinnamon 6.0 and 6.2
- User tested a 6.2.10 machine: Cinnamon refused the extension (metadata
  listed 6.6 first; the check takes any listed version <= current). With 6.2
  added, PL and WL worked but GWL did nothing.
- Cause: GWL's button lists moved in Cinnamon 6.4. 6.0/6.2: applet.appLists[],
  each AppList with .appList (groups) and .actor; 6.4+: applet.workspaces[],
  each with .appGroups and .container. Our ready() waited for a.workspaces.
  New gwlLists(a) reads both; ready accepts either. Number badge is
  group.badge on 6.0/6.2 (windowsBadge later).
- cinnamon-version ["6.2","6.6","6.8"]. User confirmed GWL works on 6.2.10.
  6.0 has the same layout as 6.2 (checked source 6.0.4) but is untested.

## Translations – first pass (de, es, fr, it, nl, pl, pt_BR, ru)
- po/{de,es,fr,it,nl,pl,pt_BR,ru}.po, 80/80 strings each, built from the .pot by
  scratchpad tr/make_po.py and make_po2.py (nl, pl, ru; pl/ru "icons" unit
  is "szt."/"шт." since the number is 1–3). Applet names, Menu, Show Desktop, Behavior,
  General, Troubleshooting and Looking Glass taken from Cinnamon's own
  translations (linuxmint/cinnamon-translations) so they match the user's
  panel. Header says "First pass, not yet reviewed by a native speaker."
- msgfmt -c OK; validate-spice OK. When the .pot changes, run msgmerge -U
  on each .po.

## 1.0.1 – Grouped Window List measures its picture
- User (recording videos): Fisheye on GWL, every icon jumped up 1 px when
  hovering; joined Show Desktop/Menu didn't. GWL's iconBox is a
  Cinnamon.Slicer like WL's: with "Scale to panel size exactly" it paints
  its child a pixel off (the 0.30 WL fix). GWL had no measure(), so the
  copies sat on the box. Fisheye shows all copies at once, so the whole row
  moved; other styles hide it in the zoom.
- groupItem: measure: () => group.iconBox.get_child(), and followButton:
  true (_followPos keeps following the button: GWL's own launch animation
  scales the box).

## 1.0 – release candidate for Spices
- cinnamon-version ["6.6", "6.8"] (user: Mint 22.3 = 6.6.9, beta = 6.8.6).
  Cinnamon treats the list as minimums (versionCheck: current >= any
  listed), so 6.6 means 6.6 and newer. Lower it if an older Mint passes
  (21.3 = Cinnamon 6.0).
- Spices validate-spice (from linuxmint/cinnamon-spices-extensions) run on
  a copy: "No errors found". .pot also passes xgettext and msgfmt -c.
- Internal marker properties _hzl/_hzlWrapped renamed _xlps/_xlpsWrapped.
- Decision: Spin default stays 100 % with no lift, so the lift shadow does
  not show with default settings (only on Hop). User likes the calm spin in
  place.
- tools/make-pot.py writes the full standard header (translators' tools).

## 0.47 – lift shadow (first release feature)
- CONFIRMED on Mint 22.3 (X11) and the Mint beta (Wayland).
- 0.46 CONFIRMED a little better (Fisheye switch at 20 %).
- General > Panel Icons: "Cast a soft shadow as icons zoom" (lift-shadow,
  default on). Presets hard-coded (user: one switch, no sliders):
  SHADOW_DIST 11 px, darkness 25 % light panel / 80 % dark panel.
- Per ZoomLauncher: a shadow box in the overlay below the clicker, size of
  the copy, rotation bound to the spinner (Spin/Flip turn it). Two layers:
  sharp and blurred black shape, from the icon at 32 px (Gtk lookup, cached
  by gicon string) with 10 px padding, 3-pass box blur r=3; drawn scaled up
  with the copy. Window pictures (and failures): a rounded-square shape.
- _updateShadow on notify of overlay scale/translation and clicker
  scale/translation: height H from the zoom share (or lift at 100 %) plus
  hop; opacity dark*min(1,H/.25)*(1-.35H); sharp->blur mix by H; offset
  toward the panel 11 px*H + 0.7*lift - 0.2*hop; scale 1+.06H times the
  click scale.
- Darkness from the panel actor's theme background color (alpha over a
  gray 40 desktop), cube root of luminance between gray 57 and gray 228.

## Lift shadow design notes (built in 0.47)
- No shadow at rest (stock look). While an icon zooms, it casts a shadow of
  its own silhouette that grows with the zoom: fades in from 0, falls toward
  the panel (style A, light from straight above), stays nearer the panel
  than the icon (follows growth, ~70 % of lift), softer and a bit lighter
  higher up. Also masks the slow-Fisheye edge shimmer.
- Mockup: claude.ai artifact "Lift shadow mockup" (user's). User picked A:
  distance 11 px, softness 16 px; darkness 25 % on a light panel, 80 % on a
  dark panel, in between by the panel's perceived lightness (cube root of
  relative luminance) read from the panel's theme background color.
- Plan: one extra layer per zoom copy: the icon tinted black (any picture,
  window pictures too), blurred small and drawn larger; per frame only
  position, scale and opacity change. Flip narrows it, Hop shrinks it in
  the air.

## 0.46 – Fisheye switches drawings at 20 % again
- 0.45 CONFIRMED smooth.
- The "obvious switch" behind 0.42 was really the flash (fixed in 0.43).
  User compared with Plank Reloaded, which switches higher up: back to
  FISHEYE_ART_UP 0.2 / DOWN 0.1; the icon grows faster there, hiding it.
- Plank Reloaded (zquestz/plank-reloaded) notes: draws each icon every frame
  at a whole-pixel size from its surface cache (theme lookup per size), so
  its drawing switch is a hard switch where the theme's best size changes,
  no fade. Zoom curve 1 - x^2 over one zoomed icon width; the whole dock
  zoom eases in (EASE_OUT_CUBIC) on enter. Neighbors are pushed apart along
  the dock so zoomed icons don't overlap (macOS style) - ours overlap.
  Possible later idea: spread Fisheye zooms apart.

## 0.45 – 0.44 undone
- User: 0.44 a step back: growth grainy (1 px steps) when moving slowly,
  some border wiggle left. extension.js back to 0.43. The slight edge
  shimmer of a slowly scaled sharp border is accepted (sub-pixel resampling,
  inherent to smooth scaling).

## 0.44 – Fisheye and neighbor lift on whole pixels
- 0.43: flash gone (CONFIRMED).
- Slow Fisheye: icon borders wiggled (gear tile worst, GIMP some). Each
  frame scaled the copy to an in-between size and position, so sharp edges
  landed between pixels. _setGrowth(f), used by fisheyeSet and nudgeSet:
  whole-pixel size (round(big*s)/big), and a small extra translation so the
  left/top edge moves by whole pixels from its rest position (same pixel
  grid as the panel icon).

## 0.43 – Fisheye drawing switch without a flash
- 0.42: Fisheye thumbnails CONFIRMED perfect.
- Fisheye's drawing switch flashed light: since 0.36 both drawings faded at
  once (big in, small out), so mid-fade both were half see-through and the
  panel showed through. Now like hover zoom: big fades in over the solid
  small one, small removed when the fade ends (_feArtLater timer); going
  back, small made solid underneath, big fades out.

## 0.42 – Fisheye: thumbnail of the hovered button, earlier drawing switch
- 0.41: Fisheye thumbnails sit past the zoom and stay open over the zoom.
- Video: moving slowly from icon to icon the thumbnail dropped to the panel
  edge while the pointer was on the far end of a button. WL buttons are wide
  (icon + title); there the nearest icon center, the Fisheye focus, is the
  next button's icon, so the open thumbnail's icon didn't count as zoomed.
  _previewZoomed in Fisheye: the button under the pointer, else the focus.
- Fisheye switched to the large drawing at 20 % of the zoom
  (FISHEYE_ART_UP 0.2): a visible fade mid-grow. Now 0.02 / 0.01, at the
  start like the other styles.

## 0.41 – Fisheye thumbnails too
- 0.39/0.40: thumbnails right for the other styles; number boxes show 0.
  Final screenshot window taken (new wording).
- Fisheye: thumbnails stayed at the panel and fell away off the panel. The
  thumbnail was never wrapped: _onHover's Fisheye branch returned before
  _watchPreview. Now wrapped there and in _syncPreview (icons reached only
  over the zooms).

## 0.40 – number boxes show 0
- Settings window: spin buttons whose value is 0 (Neighbors rise, Extra
  space by default) showed blank. GTK/xapp SpinButton only writes its text
  when the value changes. style_picker.py show_zero_values(): after the
  window is built (and whenever our picker is mapped) it writes the value
  into any blank Gtk.SpinButton of the window. Text only; no setting written.

## 0.39 – Window List thumbnails stay with the zoom
- 0.38 CONFIRMED: new applets animate right away.
- User: WL thumbnail (WindowPreview, a TooltipBase) (1) sometimes closed and
  reopened at the panel edge while zoomed, (2) moving sideways along the
  panel, the next icon's thumbnail opened at the panel edge, (3) closed when
  the pointer left the panel onto the zoom, and never opened if the pointer
  went up before it had.
- Causes: TooltipBase hides on the button's leave-event, on its allocation
  changing (idle _hide) and 500 ms after motion without has_pointer; we only
  pushed it out in our show() wrapper, when the next icon wasn't zoomed yet.
- Now: pv.hide is wrapped too: while this icon is zoomed (Fisheye: in focus)
  and the pointer is past the panel inside our hover area, a hide from a
  leave/enter/motion or no event is ignored; clicks and keys still close it
  (and we don't reopen). The follow timer (_syncPreview) keeps it pushed
  out, opens it after 350 ms on the zoom if it hadn't opened, and in Fisheye
  closes the old one when focus moves on. zoomOut/fisheyeEnd close a kept
  thumbnail through pv._hide (so the applet's tooltip erode runs).
- Screenshot: user stitched 4 panels (settings window in the middle).

## 0.38 – newly added applets get the animations
- User: a newly added applet stayed plain until its switch was turned off and
  on. _scan ran once, at idle after the panel box's actor-added, often before
  the new applet was ready (t.ready false or not yet listed), and nothing
  scanned again.
- Now _queueScan scans at idle and again at 0.5 s, 1.5 s and 4 s
  (SCAN_RETRY_MS). Also scans on global.settings changed::enabled-applets
  (covers new panels and applets moved between zones).
- setJoined re-syncs when a joined applet (Show Desktop, Menu) finishes
  building its icon after it was first seen (_joinedReady count).

## 0.37 – wording pass, translations ready
- 0.36 CONFIRMED: Fisheye sharp on the beta (X11 and Wayland).
- Wording reviewed by the user (WORDING.md): "Animate the icons of the ...
  applet", "Icon size on hover", "Only the icons animate", hover highlight
  tooltip "animation", Flip "Turns once like a coin", Fisheye "the nearest
  icon grows the most, its neighbors a little less", new description.
  Debug tooltip: lines start with 'xl-Powdered Sugar:'.
- Gettext, domain = UUID, ~/.local/share/locale: extension.js _() for the
  fallback names; style_picker.py _() for button labels and tooltips. Schema
  and metadata text are translated by Cinnamon itself.
- tools/make-pot.py (repo) writes po/xl-powdered-sugar@xlcheese.pot (78
  strings). install.sh compiles any po/*.po with msgfmt.

## 0.36 – Fisheye: small drawing fades out under the large one
- 0.35 didn't fix the blur (Wayland and X11 both, so not Wayland).
- Real cause: in Fisheye the large drawing faded in on top, but the small one
  stayed fully visible underneath, stretched to zoom size; it showed around
  the large drawing's edges (blurry halo). Hover zoom hides it after the fade;
  Fisheye didn't. Now both cross-fade both ways.
- Why it surfaced now: until 0.32 the pixel comparison called similar-looking
  drawings "instant" (no small drawing at all). Since 0.33 different files
  always "fade", so far more icons have a small drawing (the VM's
  Theme-Roller icons: places/32 vs places/128).
- The 0.35 refresh in fisheyeBegin/nudgeBegin stays (correct anyway).

## 0.35 – Fisheye and neighbor lift pick up a changed picture
- Beta VM (Wayland): Window List with Fisheye grew a blurry, scaled-up small
  picture; our own window didn't show its zoom drawing. Normal zoom and the
  other applets were fine. WL applet code is identical in 6.8.6 (diffed), so
  the cause is Wayland/6.8 core or the VM.
- Found: zoomIn refreshes the drawings when the applet changed the picture
  after we attached (_refreshIcon), but fisheyeBegin and nudgeBegin didn't.
  Now they do. On Wayland a window's picture/app match can arrive late.
- Decision: our animations stay on even when Cinnamon's effects are off.
  Grow and Flip use Clutter easing, which Cinnamon skips when it turns
  animations off (seen on the VM without 3D). If that also happens on real
  hardware with Effects off, move grow/Flip to our own timer like Spin.
  Test: 22.3 desktop, Effects off, hover.

## 0.34 – joins reach across separators
- 0.33 tested on the Mint beta (Cinnamon 6.8.6) in a VM: works.
  Without 3D in the VM (llvmpipe) Cinnamon turns animations off: eased parts
  (grow, Flip) jump to the end, timer-driven Spin still runs. With 3D on, all
  fine (click animations, Flip, Show Desktop join).
- Mint's new default panel has a separator@cinnamon.org between the menu and
  the window list, which ended the join. Separator and spacer applets now
  count as part of the chain (PASS_OVER).
- metadata cinnamon-version: 5.4, 6.8.
- CONFIRMED on the beta (Wayland): menu joins across the separator. On
  Wayland there is no Ctrl+Alt+Esc; turning the extension off and on in
  System Settings loaded the new code.
- Open question: follow Cinnamon's Effects off switch (turn all our
  animations off then)? Now half and half: Clutter-eased parts obey it,
  timer-driven ones don't.

## 0.33 – Spices clean-up, stage 1 (final ID xl-powdered-sugar@xlcheese)
- New UUID xl-powdered-sugar@xlcheese: a new entry in Extensions with fresh
  settings. Turn off and remove hover-zoom-extension-test@local.
- Dead sizing code removed (~300 lines): PL launcher prototype patch and
  _edgeAlign, GWL setActorAttributes wrap (only setMargin is wrapped now, for
  Spacing), WL icon size, ZoomHost restSize/_panelThicknessPx, joined items'
  sizeIcon/roomFor.
- No more synchronous file reads at setup: the artwork check compared the two
  theme drawings pixel by pixel (GdkPixbuf). Now by file name only: same file
  -> instant, different files -> cross-fade.
- Geometry debug lines (_debugGeom) removed; the "icon at" line stays.
- Log prefix "xl-Powdered Sugar: " (LOG, logError()).
- Repo in Spices layout: xl-powdered-sugar@xlcheese/{info.json,
  files/xl-powdered-sugar@xlcheese/...}; install.sh at the repo root works
  from the repo or from a flat folder, and prints the installed version.
- Stage 2 next: translations (gettext, po/), README.md, screenshot.png,
  cinnamon-version list.

## Test extension 0.32 – icon size at rest removed (Panel settings decide)
- 0.31: Show Desktop/Menu still dropped below the panel once Launchers' rest
  size poked out of the panel, even with their join switches off: oversized
  icons make the panel zone box taller than the panel, and every applet in
  that zone is re-centered in it. Inherent to oversized rest icons.
- Decision (user + me): drop the rest-size feature. The panel's own icon size
  (Panel settings) is used for every icon; zoom and lift still go past the
  panel on hover. More consistent, less reaching into the applets, easier
  for Spices review.
- Done: pl-/gwl-/wl-icon-scale removed from the schema and APPLET_KEYS;
  ZoomHost.restSize returns 0. Spacing stays.
- Clean-up round: remove the now-dead sizing code (PL launcher prototype
  patch and _edgeAlign, GWL setActorAttributes size part, WL icon size,
  joined items' sizeIcon/roomFor), keeping what Spacing needs.

## Test extension 0.31 – joined icons fit their button
- 0.30 CONFIRMED: no WL drop (also other themes), Menu/Show Desktop no hop.
  User found the trigger: panel icon size "Scale to panel size exactly"
  (icon bigger than the button's content); "optimally" or fixed sizes don't.
- New: host rest size above 100 % (Launchers poke out of the panel): Show
  Desktop and Menu didn't grow, and dropped below the panel edge. They were
  capped at the panel thickness, which doesn't fit inside the applet box
  (padding). Now capped at the room inside the button: applet actor content
  box less icon box / icon padding and borders (oneIconItem roomFor()).

## Test extension 0.30 – measure what is drawn (Slicer offset, pending relayout)
- 0.29 logs settled both:
  - WL: icon 43 px, but the button's content (and the Cinnamon.Slicer box)
    is 40 px tall. cinnamon-slicer.c paints its child translated by
    (int)(0.5 + align * (box - child)) = -1 px and clips it to the box. That
    paint offset is not in get_transformed_position: the real icon is drawn
    1 px higher than reported; our copy was 1 px low.
  - Menu: on hover, St recolors the symbolic icon -> a new picture actor, not
    yet allocated at our setup (reads at the St.Icon's origin, 5 px high);
    it is centered 200 ms later. Also: while a relayout is pending,
    get_transformed_size returns preferred sizes (button 160x45 vs 81x42).
- Fix: ZoomLauncher._picRect(): from allocation boxes (valid while a relayout
  is pending); an St.Icon's picture by its allocation, or centered at its
  preferred size when not laid out yet; plus the Slicer paint offset (any
  Slicer ancestor up to the button). Used for placement, Fisheye centers,
  Spin direction, rest size of joined items, and follow (items with
  measure() follow the picture again; others the button).
- Note: in WL the real icon is clipped to the 40 px box (top 1 px, bottom
  2 px); the copy shows the whole icon. Possible later: cap WL rest size at
  the button's content height.

## Test extension 0.29 – Menu by its drawn size; WL geometry logging
- 0.28: WL still 1px down (zoom starts as soon as the pointer touches the
  button, which is wanted). Menu no longer zooms at 100 %, but looks lifted
  again (Spin at 100 %, and other styles at lift 0).
- Menu: the St.Icon's icon_size can differ from the size the picture is
  drawn at (theme). Joined items now take their rest size from the measured
  picture; zoom = that x percentage; drawings resized to match at setup
  (_fitDrawings, joined items only).
- WL drop: still unexplained. Debug log now prints, at setup and 200 ms
  later, button / icon box / picture positions as laid out and as painted
  (get_paint_box), hover state and pseudo classes, and where the copy is.

## Test extension 0.28 – copy stays at the rest spot; Menu zooms by its own size
- User: extension off -> WL icons don't move on hover. With it on, even with
  the WL theme-hover switch on, they drop 1px. Screen recording (Spin, zoom
  100 %): the copy is identical to the icon but 1px lower than the icon at
  rest, for the whole zoom; snaps back when the zoom ends. 0.26 log: copy
  placed exactly on the icon -> the real icon moves 1px down inside its
  button while hovered (cause unknown), and since 0.25 the copy followed the
  icon itself.
- Fix: follow the button again (_followed = actor); measure the picture at
  hover time (before the button re-lays out).
- Menu: no extra lift any more, but at zoom 100 % it grew, and at larger
  zooms it ended bigger than the others, with a jump. Its symbolic icon is
  smaller than the host's icons, yet zoomed to the host's zoom size. Now each
  icon has its own rest/zoom size (_restSize/_zoomSize; item.ownSize for
  joined applets): zoom = own size x the host's zoom percentage.

## Test extension 0.27 – half-pixel centering
- 0.26 debug log (WL, Spin, zoom 100 %): icon 43x43 at whole pixels, copy at
  exactly the same pixel. So the single-zoom 1px drop is not our placement:
  most likely the theme's hover style moving the icon (WL keeps the theme
  hover by default; Mint-Y yes, Mint-X no) and the copy following it. Test:
  turn on "Hide the theme's hover highlight in Window List".
- Fisheye 1px right: odd icon (43) centered under an even zoom size gives a
  half-pixel position; Math.round pushed it right. Now the copy stays on whole
  pixels and its pivot is moved to the icon's exact center instead, so it
  starts exactly over the icon (top/bottom: x; left/right panels: y).

## Test extension 0.26 – measure the drawn picture
- 0.25 tested (0.24 had been skipped by mistake): WL still ~1px down (Mint-Y,
  Cinnamon theme; not Mint-X, whose button has no bottom border); in Fisheye
  the whole WL row moves 1px down and right at once -> our placement, not the
  theme's hover. Menu icon still lifted; in Fisheye it drops. Some 3rd-party
  themes: WL icons don't animate at all.
- Cause (likely): the St.Icon widget gets more room than its picture (theme
  padding; Menu stretches it to the panel). Measuring the widget made the
  copy too big / off by half pixels, and when the widget was wider than the
  zoom size, _setupOverlay refused (no animation).
- Fix: for items with measure(), an St.Icon is measured by its picture (its
  first child, the texture). Placement and follow use that.

## Test extension 0.25 – Menu lift, WL shift (second try)
- 0.24 tested: chains work (Menu/Show Desktop/Launchers, either order).
- Menu icon looked lifted (more with more lift): its icon box is larger than
  the icon. One-icon items now measure by _applet_icon (item.measure).
- WL icons still shift ~1px down while zoomed, in every style. Likely the
  theme's hover style (WL keeps it by default) moving the icon inside its
  button, while the copy followed the button. Items with measure() now
  follow the icon itself (_followed). Check: with the extension off, does a
  WL icon move when hovered? Debug log now prints icon/copy positions.

## Test extension 0.24 – joined chain, WL 1px, window pictures
- 0.23 tested: menu button works like Show Desktop.
- Chain: Menu | Show Desktop | Launchers: both join the Launchers. A joining
  applet reaches a host through other joining applets (switch on) in the
  same zone box; any other shown applet ends the search. Left/above first.
- Window List, Spin: the copy sat 1px lower than the panel icon. The WL icon
  box (Slicer) can be taller than its icon; the copy was bottom-aligned to
  the box. WL item now has measure() = the icon itself; every placement
  measurement goes through ZoomLauncher._measured().
- Our own settings window (xl icon set from a file) zoomed as a gear: the
  panel shows the window's own picture (not an St.Icon, so no gicon) and we
  fell back to the app's icon. WL/GWL items: hasWindowIcon()/windowIcon(size)
  -> app.create_icon_texture_for_window(zoomSize, window), a sharp copy that
  follows the window's icon. _buildDrawings/_makeDrawing make the drawings;
  _refreshIcon (at hover, idle) rebuilds them when the kind changes.

## Test extension 0.23 – menu button joins its neighbor; new name shown
- 0.22 confirmed: Show Desktop animates with PL, GWL and WL.
- metadata.json: name "xl-Powdered Sugar Animated Icons", new description
  (UUID still the test one until the clean-up).
- Join code generalized: JOINABLE list (uuid, switch key, item maker).
  Show Desktop: join-show-desktop. Menu button: join-menu, for
  menu@cinnamon.org and Cinnamenu@json (both TextIconApplets: icon only, the
  label stays). oneIconItem() is the shared item; menuButtonItem adds:
  - blocked(): no zoom/Fisheye while its menu (applet.menu) is open;
  - on open-state-changed(open): Fisheye/neighbor lift stop, zoom out.
- Symbolic icons (menu icons often are): the zoomed copy gets the panel
  icon's theme color (item.iconStyle -> ovBig.style "color: ...").

## Test extension 0.22 – Show Desktop joins its neighbor
- General page, new section "Other Applets": switch join-show-desktop
  (default off).
- Show Desktop (show-desktop@cinnamon.org, an IconApplet) joins the zoomed
  applet (PL, GWL or WL host) whose actor is its nearest shown sibling in the
  same panel zone box; the one before it (left/above) if both sides qualify.
  Re-checked on every scan (panel boxes' actor-added/removed, so moving it in
  edit mode re-joins), and when the switch changes.
- Host: _joined list, setJoined(), _joinedSources() appended in _sync; so it
  is simply one more launcher: same style, click animation, zoom, lift,
  Fisheye (area/pitch from all launchers), neighbor lift, follow.
- Item (showDesktopItem): icon = _applet_icon_box, gicon from _applet_icon
  (ThemedIcon from icon_name if needed); tooltip = our riding one with the
  applet's own tooltip text (theirs quieted); zonePress forwards to
  Applet._onButtonPressEvent (it acts on press: left = show desktop, middle =
  desklets, right = menu); launch (Fisheye zone) = on_applet_clicked.
- Rest size: host's rest size, capped at the panel thickness; restored to
  getPanelIconSize() on detach.
- Future: the same join for the Menu button (TextIconApplet: icon only).

## Later idea: menus (separate step, after the Spices release)
- Cinnamon Menu insides: favorites column fits; app list doesn't (small
  icons next to names). Not planned.
- Cinnamenu (Spices applet) is preferred: its app grid suits the animations.
  Options: an own menu applet from scratch (very large); a Cinnamenu
  adapter (smaller, but depends on Cinnamenu's internals, which change).
  Leaning: a Cinnamenu tab in Powdered Sugar reusing the zoom engine; ask
  Cinnamenu's author about stable hooks first.

## Test extension 0.21 – new Grouped Window List icon dead
- CONFIRMED by user: new icons animate in 0.21.
- 0.20 tested: icons follow when the panel shifts (all three applets).
  Window List: all checks passed.
- Bug: a new window brings a new GWL app icon that doesn't animate until any
  extension setting changes (which rebuilds every zoom). Window List fine.
- Root cause not certain (no Cinnamon here). Two guesses, both covered:
  1. Picture taken too early: GWL sets a new window's icon, then swaps it
     when the window's own icon arrives (notify::icon -> setIcon). The zoom
     kept the first picture. Now each zoom re-reads the icon's current
     picture before it starts (item.liveGicon, ZoomLauncher._refreshIcon).
  2. Icon not picked up: GWL host now also re-checks its icons 300 ms and
     1.5 s after any window is created (global.display window-created).
- Debug log now says why a hover didn't zoom ("no zoom: icon WxH, zoom N")
  and when a picture is updated. If the bug stays: turn on debug logging,
  reproduce, send the "hzl test" lines from ~/.xsession-errors.

## Test extension 0.20 – icons moving under a zoom
- Bug (long-running zooms, easiest with Spin): close or open a window while
  icons are zoomed, the panel's applets shift, and zoomed icons vanished or
  doubled up on another icon's spot until the animations ended. Same in
  Grouped Window List and Window List. Cause: our copies are placed in
  Main.uiGroup at fixed screen positions when set up; the panel icon moved
  (hidden underneath), the copy didn't.
- Fix: while a copy shows (any state but idle), every 32 ms it compares its
  button's screen position with where it was set up (the button, not the
  icon: the applets' click animations scale the icon) and moves the copy,
  its hover and click areas, its click zone and tooltip by the difference.
  Fisheye: the icon's center and the area that keeps Fisheye going are
  updated too (_fisheyeMoved).
- Window List: Fisheye reach default 1 (its buttons are wide).
- Theme hover: one switch per applet on the General page (pl-, gwl-,
  wl-hide-theme-hover; defaults on, on, off), so Window List keeps its
  theme's button hover unless asked. Replaces the single hide-theme-hover.

## Decision: the applet is retired
- Hover Zoom Launchers (applet, last v1.28) is retired. The extension is the
  product: it gives Cinnamon's own Panel Launchers, Grouped Window List and
  Window List the zoom, keeping their own features (drag to reorder, menus,
  pinning). The applet folder stays only as a reference.

## Test extension 0.19 – Window List
- New host WindowListHost for window-list@cinnamon.org (prefix "wl-", own
  settings page "Window List"). Watches applet.manager_container; one zoom
  per AppMenuButton in applet._windows.
- Only the icon zooms (btn._iconBox, a Cinnamon.Slicer); the title label
  stays. Badge: btn.notificationsBadge rides on the zoom.
- Hover setting of the applet (window-hover):
  - "title": our riding tooltip with the live window title (tipText); its
    PanelItemTooltip is quieted (show() shadowed on the instance, checked
    again on each hover because the applet remakes its tooltip when the
    setting changes).
  - "thumbnail" (default): its WindowPreview (a tooltip actor in uiGroup)
    is kept; its show() is wrapped so that, while zoomed, it is lifted
    above the zoom and moved out past it (same push as menus). Undone when
    let go.
  - "nothing": no tooltip.
- Clicks on the zoomed part go to btn._onButtonPress/_onButtonRelease, so
  left click focuses/minimizes, middle closes, right opens its menu as on
  the panel. The right-click menu is treated like GWL's thumbnails (lifted,
  pushed out, the zoom stays while on it).
- Icon size at rest: applet.icon_size + _refreshAllItems(); capped at the
  panel's thickness (Slicer). Spacing: applet.manager (Clutter.BoxLayout)
  spacing + extra. Panel changes handled by the shared wrappers.

## Status after 0.18 (confirmed by user)
- Click animations, click without zoom, no double animations, Spin push,
  settings layout and drawings: all good.
- Still to do:
  1. Window List (window-list@cinnamon.org) adapter: icon zooms, text stays.
  2. Bring the applet (Hover Zoom Launchers) in line with the extension:
     click animations, Title Case headings, Behavior section, rest size %.
     Or decide the extension replaces the applet.
  3. Clean-up round and Spices checklist (UUID, translations, async icon
     loading, no core overrides in applets, etc.).

## Test extension 0.18 – click polish and settings layout
- 0.17: click animations work.
- Click animation with no zoom showing (zoom 100 %, lift 0): our copy is put
  over the panel icon just for the click (state "click"), then handed back
  (_finishOut). Off = no copy, the applet's own animation.
- Double animation (ours, then Cinnamon's peeking through when the zoom
  ended early): the applets' own click animations are turned off on each
  icon unless our click animation is Off. Panel Launchers: _animateIcon
  (3 dips, 1.2 s, on launch). Grouped Window List: animate() (on launching
  a new instance). Instance overrides, deleted when let go.
- Spin push is always on (option removed).
- Settings: section headings in Title Case like Cinnamon's ("Panel Launchers
  Applet", "Hover Animation", "Click Animation", "Behavior", "Panel Icons",
  "Troubleshooting"). "Zoom" renamed "Behavior"; the icon size at rest and
  spacing moved to its end ("Icons at rest" section removed).
- Picker drawings: hover buttons flatter (drawing 76 x 38, was 84 x 56).
  Click drawings: light solid box = where the icon starts, dark dashed line
  = where it goes (Press: dashed smaller; Hop: dashed raised; Jello: dashed
  squashed against the panel line).

## Test extension 0.17 – click animations didn't play
- 0.16: none of our click animations played. Cause: on button press the
  launchers' DND code grabs the pointer for the icon
  (drag_device.grab(actor), dnd.js _grabActor). Events to a grabbed actor
  are delivered only in the bubble phase, so our "captured-event" handler
  never saw the release.
- Fix: listen on the icon's "event" signal. Ours is connected when the zoom
  is set up, before DND connects its own handler at press time, so ours runs
  first and passes the event on.

## Test extension 0.16 – click animations
- Each applet page has a "Click animation" section: a flatter second row of
  buttons (ClickPicker in style_picker.py: Press, Pulse, Hop, Ripple, Jello,
  Off; default Press) and "A click pushes the spinning icon (Spin)"
  (default on). Keys pl-/gwl-click-style, pl-/gwl-spin-push; read at click
  time.
- Plays on our zoomed copy only (states "in" and "fisheye"). When no copy is
  showing, the applet's own click animation plays as before (theirs animates
  the hidden panel icon while ours shows).
- A new layer "clicker" sits between the overlay (zoom) and the spinner
  (Spin/Flip turn), so a click adds to the zoom and the turn. Driven by a
  16 ms GLib timer from a formula of progress p (no Clutter transitions to
  collide with), length scaled by the speed setting:
  - Press 280 ms: dips to 84 % around the center and springs back.
  - Pulse 320 ms: swells to 114 % and back.
  - Hop 560 ms: rises 28 % of the zoomed size away from the panel, lands
    with easeOutBounce.
  - Ripple 520 ms: a Clutter.Clone of the spinner grows 55 % and fades out
    behind the icon; the icon dips 6 %.
  - Jello 650 ms: squash/stretch against the panel (pivot at the panel
    edge), decaying wobble.
- Clicks seen: on the panel icon through "captured-event" (runs before the
  applet's own handlers, which may stop the event), on our click zone, and
  on the Fisheye zone. Left button only.
- Spin push: adds 1x to the spin's current kick (same fade as the flick,
  same caps).

## Status after 0.15 (confirmed by user)
- Per-applet pages, on/off, icon size at rest (%), spacing, edge alignment
  on bottom/right panels, Grouped Window List cap, and rebuild after panel
  changes: all tested good on three panels.
- Next: Window List (window-list@cinnamon.org) adapter, then click
  animations, then the clean-up round and Spices checklist.

## Test extension 0.15 – zoom after a panel icon size change
- 0.14 test: all good, except after changing the panel's icon size the zoom
  still used the old sizes (could even shrink) until a setting was changed.
  Cause: each zoom works out its sizes when it is set up; Grouped Window
  List resizes its icons without recreating them (and a panel change could
  slip past Panel Launchers' rebuild too).
- Fix: both hosts wrap the applet's on_panel_height_changed,
  on_panel_icon_size_changed and on_orientation_changed (instance
  properties, removed when let go): after the applet's own handling, sizes
  are applied again and the zooms rebuilt (one idle later). Backup: each
  zoom remembers the sizes it was built for, and a hover that finds them
  out of date rebuilds instead of zooming wrong.

## Test extension 0.14 – icon size at rest as a percentage
- User's idea: "Icon size at rest" is now a percentage of the applet's own
  (panel) icon size: 100 % default = unchanged; 50–250 %, step 5. Follows
  the panel if its size changes. Keys pl-icon-scale / gwl-icon-scale
  (replace pl-icon-size / gwl-icon-size; old values not carried over).
- restSize (px) = round(base * pct / 100), 0 at 100 %. Base: Panel Launchers
  getPanelIconSize(FULLCOLOR); Grouped Window List getPanelIconSize().
- Grouped Window List still stops at the panel's thickness; Panel Launchers
  can grow past the panel.

## Test extension 0.13 – rest size larger than the panel
- 0.12 test (60 px icons on a 40 px panel, three panels):
  - Panel Launchers top and left: good (pokes out toward the screen).
  - Panel Launchers bottom: icon laid out from the slot's top edge, so it
    overflowed off the bottom of the screen. (Right panels: same, to the
    right.)
  - Grouped Window List, all panels: cut off at the panel edges.
- Panel Launchers fix: on bottom and right panels the icon is moved with
  translation so it overflows toward the screen, keeping the same gap to the
  screen edge as on top/left (ty = min(0, H - iconH - 2 * gapFromPanelTop),
  from layout positions, so the stock click animation doesn't upset it).
  Updated on the icon's notify::allocation; reset when let go.
- Grouped Window List: each icon is drawn in a Cinnamon.Slicer (draws only
  what fits inside itself) in a scrolling St.BoxLayout cut off at the panel.
  Poking out isn't possible without drawing the rest icons ourselves, so the
  rest size is capped at the panel's thickness. The 0.12 scroll view
  unclipping is removed (no effect).
- Idea for later (not done): GWL rest icons drawn by us above the panel,
  hidden from picking with Cinnamon.util_set_hidden_from_pick (what DND uses
  for the drag actor), so drops still work. Big change; only if wanted.

## Status after 0.11 (confirmed by user)
- Panel Launchers and Grouped Window List both work: drag to reorder,
  tooltips, thumbnails (push-out, hover bridge, no stuck or dropped menus),
  Fisheye with thumbnails, sharp riding badges. Nothing wrong found.
- Next, in order (user to pick):
  1. Icon size at rest and spacing back in the extension. (0.12)
  2. Window List (window-list@cinnamon.org) adapter: icon zooms, text stays.
  3. Per-applet settings pages (each applet its own style, or Off). (0.12)
  4. Click animations (Press, Pulse, Hop, Ripple, Jello, Off; Push for Spin),
     "Hover animation" rename, flatter second row of buttons.
  5. Clean-up round and Spices checklist.

## Current state (v1.27)
- Bug in v1.26 (fresh install test): picking a style didn't change the zoom
  and lift fields. The applet set them from its side; the applet and the
  settings window both write the settings file, and the change didn't show.
- Fix: the style picker (settings window) now does it all: on a style click
  it sets zoom-percent and lift from "style-sizes" (fields update at once),
  and when zoom or lift is edited it saves them for the current style. The
  applet only reads. Tested with a stand-in for Cinnamon's settings handler.
- Tested on a fresh install: all defaults fill in when picking each style.
- Testing a fresh install: move ~/.config/cinnamon/spices/hover-zoom-launchers@local
  aside, restart Cinnamon; move it back afterwards.
- Next: click animations (Press default, Pulse, Hop, Ripple, Off; maybe Push
  for Spin), "Animation style" renamed "Hover animation", second flatter row.

## v1.26 – defaults
- Defaults (user's choice): style Smooth, speed Normal, neighbor lift 0,
  icon size 0 (follow the panel), spacing 4, tooltips on.
- Each style remembers its own zoom size and lift (hidden "style-sizes" key,
  starting values below). Picking a style brings its sizes back; changing
  zoom or lift saves them for the current style. Handled in the applet
  (changed::zoom-style / zoom-percent / lift).
              zoom  lift
    smooth    115   2
    bouncy    125   3
    elastic   130   3
    spin      100   0
    flip      105   2
    fisheye   120   7
- Existing installs keep their current values until the style is changed.
- For the extension: one settings page per applet type (Panel Launchers,
  Grouped Window List, Window List), each with its own style (or Off),
  speed and sizes. One extension = one settings set for the desktop, so two
  Window Lists on two panels share a page; per-panel settings possible later.
- Next: test extension on stock Panel Launchers (see "Clones or extension").

## v1.25
- Tooltips on by default, like Cinnamon's own launchers (switch kept).
  Only affects new installs: an existing saved value stays as it was.
- User is choosing the animation defaults.
- Open question: full clones of the three Cinnamon applets, or one Cinnamon
  extension that adds the zoom to the stock applets? See "Clones or extension".

## v1.24
- Spin feel per speed (SPIN_FEEL table in applet.js). User tuned Fastest and
  Slowest by hand (Slowest = lighter, more easily pushed); the middle three
  are evenly spaced between them:
              upMs  weight  damp  friction  flickRef
    fastest   100   7       2.5   2.5       700
    faster     90   5.75    2.25  2.25      650
    normal     80   4.5     2     2         600
    slower     70   3.25    1.75  1.75      550
    slowest    60   2       1.5   1.5       500
  (Previously one set for all: upMs 120, weight 8, damp 3.5, friction 3.5,
  flickRef 800. Normal is now noticeably lighter than that.)
- Simulated spin-down (left at 0.3x, 1x, 3x the set speed): 2-7 s; safety
  limit raised from 8 to 12 s so a light spin never snaps upright.
- Decided against forcing a full turn on quick passes (wrong at slow speeds).
- Tested: feels perfect. SPIN_FEEL values are final.

## v1.23
- Spin flick: pointer speed on entry (travel / time since entering, read when
  the direction is decided) / 800 px/s = kick, clamped 0.5-3x and to at most
  240 rpm. The spin-up target is set speed x kick, the kick fading back to 1
  (time constant 700 ms). No movement within 120 ms -> 0.5x (gentle).
  Constants FLICK_*. Debug log: "spin: ..., pointer N px/s -> kick xK".
- Neighbor lift: default now 0 (off). Testing: lower values suit Fastest,
  higher suit Slowest, so the value is now for Normal and is multiplied by the
  speed factor (Fastest 0.6x ... Slowest 1.6x, max 60 %). Off suits everyday
  use; it's for sweeping across the panel to enjoy the effects. Setting key
  renamed to "neighbor-lift" (old value not carried over).
- US English throughout (neighbor, center, color, behavior).

## v1.22
- Bouncy reverted to Cinnamon's EASE_OUT_BACK (10 % overshoot): the custom
  1.25x curve didn't work correctly in testing. Picker graph reverted too.
- Spin direction tested: works very well.
- Neighbor lift setting: user found it and is tuning it. Decide later whether
  it stays a visible setting or becomes a fixed value.

## v1.21
- v1.20 test: Smooth/Bouncy/Elastic flow much better with the neighbor lift;
  not quite Fisheye, but right for keeping the look.
- Bouncy overshoot 1.25x: Clutter's EASE_OUT_BACK has a fixed 10 % overshoot
  (s = 1.70158). Now our own back curve with s = 1.93868 (12.5 %), set on the
  overlay's transitions with set_progress_func after easing (falls back to the
  built-in curve, with a log warning, if that call isn't supported). Picker
  graph uses the same s. Peak overshoot = 4 s^3 / (27 (s+1)^2).
- Direction-aware Spin: the hover handler records the entry point; the spin
  tick reads the pointer once it has moved 3 px and takes the sign of
  r x v (r = path midpoint from the icon center, v = movement; y down, so
  > 0 = clockwise). Near the center or an unclear path: keep the last
  direction (clockwise at first). No movement within 120 ms: same. The spin
  only starts accelerating once the direction is known (usually 1-2 ticks).
  Re-hovering a spinning icon from the other side reverses it smoothly.
  Debug log: "spin: clockwise (entered x,y from center, moving dx,dy)".
- Possible next step: swipe speed sets how fast it spins up.

## v1.20 – neighbor lift
- v1.19 test: no more hangs (no watchdog lines after installing). Felt a bit
  more like the v1.16 engine. "shrink start" log: in a fast sweep the pointer
  leaves 0-100 ms into a 736 ms Elastic grow, and every entry waits 1-2
  frames for setup before the grow starts -> icons barely move ("skipping").
- New setting "Neighbors rise as the pointer nears" (0-50 % of the zoom,
  default 20, 0 = off). Smooth, Bouncy, Elastic only. An applet tick (16 ms,
  like Fisheye) runs while the pointer is over the launchers or above them:
  idle icons within 1.5 icons of the pointer get a copy set up and rise by
  amount x cosine falloff (75 % of it half an icon away, 25 % one icon away),
  smoothed like Fisheye (60 ms x speed). State "nudge".
- Entering a risen icon skips the setup wait: it grows straight from where it
  is (same path as re-hovering a shrinking icon).
- Known: an icon that just zoomed out shrinks to rest, then rises again to
  its neighbor level (small dip).

## v1.19
- Picked engine 1 (Cinnamon's animations). Engine 2 and the second picker row
  removed. Old "<style>:2" values still read correctly.
- Logs from v1.17/1.18 (Elastic, zoom 240% and 115%): many
  "watchdog: shrink ended while still zoomed (scale 1.000 ...)" - the shrink
  never moved at all, then reported done; up to one per frame in a fast sweep.
  Suspected: re-aiming the grow's animation sometimes doesn't take.
- Fix attempt: the shrink now removes the scale/lift animations and starts
  fresh ones (no completed signal on removal). Grow-from-shrink still re-aims.
- Watchdog also checks 40 ms after the shrink starts: not moved at all ->
  quick shrink right away ("shrink not moving").
- Debug log: "shrink start: ..." says whether the old scale animation was
  playing (elapsed/duration); watchdog lines add ms after shrink start and
  the animation's state. If rescues continue, these show why.

## v1.18 – A/B test of the two animation engines
- The style picker has two rows, labelled 1 and 2 ("better in 1 or 2?").
  Row 1 = Cinnamon's built-in animations plus the watchdog (v1.17).
  Row 2 = the applet's own Clutter.Timeline for grow/shrink (v1.16).
  Row 2 values are stored as "<style>:2" in zoom-style; the applet's
  zoomStyle getter strips the suffix, animEngine says which engine.
  Fisheye is the same in both rows (its slot in row 2 is an empty button).
- v1.17 test: Elastic snappy again; Spin a little laggy (maybe always was);
  no hanging Spin icons; Elastic still hangs sometimes (not bad). Need the
  debug log: are there "watchdog:" lines? If not, the hang isn't a stalled
  shrink (maybe the icon never gets told to shrink).
- After the test: keep the winner, remove the other engine and the second row.

## v1.17
- v1.16 fixed the stuck zooms but felt less responsive when sweeping across
  icons. Reverted to v1.15's animation (Clutter's implicit transitions).
- Added a watchdog for the stuck case instead. While an icon shrinks it checks
  every 50 ms; if the size hasn't moved for 2 checks while still zoomed, or the
  shrink "finishes" / the spin ends while still zoomed, it drops the
  transitions and plays a quick 100 ms shrink from where it is. With Spin, the
  icon then keeps spinning down at panel size. Each rescue writes a
  "watchdog:" line to the debug log (stalled / missing / ended while zoomed).
- Constants: WATCH_MS, WATCH_STILL, RESCUE_MS.

## v1.16 (reverted)
- Bug: zipping the pointer back and forth across many icons left some icons
  hanging zoomed (Spin with zoom: until the spin stopped; Elastic too), then
  they popped back. The grow/shrink used Clutter's implicit property
  animations, which get re-aimed in place on every hover change; under rapid
  re-aiming the shrink could end up not moving, and the "done" signal then
  either popped the icon (most styles, too quick to notice) or waited for the
  spin (visible hang).
- Fix: the overlay's scale and lift now run on one Clutter.Timeline per icon
  that we drive ourselves (frame-synced, same easing curves via the
  timeline's progress mode). Re-aiming stops it and starts a new run from the
  current values; completion is our own callback, checked against the state.
- Other easing (cross-fades, flip turn) still uses Clutter's easing.

## v1.15
- Spin speeds: 20 / 30 / 50 / 80 / 120 rpm (Slowest..Fastest).
- Spin-down is now a small physics model: a wheel with a light weight at the
  bottom. accel = -8 sin(angle) - 3.5 v/(1+|v|/3) - 3.5 tanh(v) (rad, s).
  Fast spins coast ~1 more turn; slower ones fall back gently and settle
  upright, at most one swing past upright, 1-4 s of motion. Constants
  SPIN_WEIGHT / SPIN_DAMP / SPIN_DAMP_FADE / SPIN_FRICTION for tuning.
- Simulations: scratch scripts pendulum*.js (not kept with the applet).

## v1.14
- Spin now turns continuously while hovered: 15 / 20 / 30 / 50 / 80 rpm
  (Slowest..Fastest). Quick spin-up (120 ms time constant). On leave it coasts
  to a stop exactly upright if the next upright is near enough, otherwise it
  brakes and rocks back to upright (keeps the spin-down short at slow speeds).
  Hovering again re-accelerates. Flip is still a single turn.
- Previously spin was one turn per hover: 450 ms at Normal (~133 rpm average).

## v1.13
- Fixed: at 100% zoom some icons didn't spin, depending on size and position.
  The measured icon size carried floating-point error (e.g. 38.00001 px), which
  counted as larger than the 38 px zoom size, so the zoom was skipped. Sizes
  are now rounded to whole pixels.
- Fisheye tested: works well.

## v1.12
- Fisheye style added. While the pointer is over the launchers or their zoomed
  icons, each icon's size follows its distance from the pointer along the
  panel (cosine falloff over reach + 0.5 icons); sizes ease toward their
  targets (60 ms time constant x speed). No spreading: icons grow out of the
  panel in place. Large drawing cross-fades in once an icon passes 20% of the
  zoom (back below 10%). Nearest icon on top, gets the tooltip. Click zone
  above the panel launches the nearest icon. Setting: reach 1-3 icons.
- Fisheye runs a 16 ms update only while active; nothing when idle.

## v1.11
- Tooltip: own St.Label (theme "tooltip" style) that follows the tip of the
  zoomed icon; 400 ms delay; kept on screen.
- Hover fixes: the hover area is the whole zoomed icon (inside and outside the
  panel) plus the panel icon, +2 px; the zoom closes after 2 checks in a row
  outside it; moving onto a neighbor hands over to it; only one icon zoomed.
- Vision: modest zoom sizes, fun but not overbearing, clean Cinnamon look.

## v1.10
- Fixed: style buttons had no effect. Cinnamon's applet side can't bind a
  "custom" setting (bind() refuses non-standard types), so zoom-style is read
  with getValue() and watched with the changed::zoom-style signal.
- Settings back on a single page (custom widgets need the layout mode, which
  always shows a page switcher; with one page it shows a single "Settings").
- Style graphs show grow, a short hold, then the shrink (always smooth), with
  grow time to scale (bouncy x1.4, elastic x2).

## v1.9
- Settings window has two pages: Animation (style buttons, speed, zoom %,
  resulting sizes, lift) and Panel (launchers, icon size, spacing, tooltips,
  troubleshooting).
- Style buttons: custom widget style_picker.py (needs Cinnamon 4.0+), linked
  buttons drawing each style's size-over-time curve; symbols for Spin/Flip.
- The launcher adder GUI is dropped: launchers will come from the Menu
  (right-click > Add to panel, drag and drop) in the Panel Launchers clone.

## v1.8
- Speed: Fastest x0.6, Faster x0.8, Normal x1, Slower x1.25, Slowest x1.6.
- Artwork check: every icon looked good at 32->64 and 48->96. At 48->96
  almost all Mint-Y icons score 15-32 (fade); at 32->64 most score 7-12
  (instant). Cut-off 12 kept.

## Idea: animation style buttons with response-curve graphs
- Possible: Cinnamon's settings window supports custom Python/GTK widgets
  ("type": "custom", "file", "widget") and pages with a switcher at the top,
  when the settings file starts with a "layout" entry.
- Check the user's Cinnamon has it:
  grep -c create_custom_widget /usr/share/cinnamon/cinnamon-settings/xlet-settings.py
- The settings window also watches the settings file, so the "Resulting
  sizes" field may already update while the window is open.

## v1.7
- Added Spin (flat, like a wheel) and renamed the coin-flip turn to Flip.
  ("Trial of Zod" was the suggested name; avoid DC character names if the
  applet is published.)
- Artwork cut-off (12) sits inside the Mint-Y 32 vs 64 cluster (7-12.5): check
  by eye which icons jump or blur, then adjust or compare at lower resolution.

## Panel positions tested
- Bottom, side and top all work well (v1.7).

## Later round: clean-up
- Remove the "Resulting sizes" field from Configure.
- Debug log: off by default, or remove it.
- Add a README.

### Getting ready for Cinnamon Spices
Sources: github.com/linuxmint/cinnamon-spices-applets README.md and the
reviewers' checklist .github/copilot-instructions.md (read Dec 2026).
Spices says AI-assisted code may also get an AI review, and the author
should read that checklist and check the code against it first. Do a full
pass against it.

Already fine: settings through Cinnamon's xlet settings (no GSettings, no
editing Cinnamon's files); plain readable code, no binaries, no minified
files, no network calls; nothing written into the applet's own folder;
settings-schema.json never changed at runtime; timers and launchers
cleaned up in on_applet_removed_from_panel(). Forks of Cinnamon's applets
are allowed: keep the GPL licence, give our own names, credit the originals.

To do:
1. New UUID: hover-zoom-launchers@<github-username> (not @local).
2. Spices layout:
     UUID/info.json        (author = GitHub username)
     UUID/screenshot.png
     UUID/README.md
     UUID/files/UUID/      metadata.json, applet.js, icon.png, settings,
                           style_picker.py, po/ (only the UUID folder
                           inside files/)
   Check with the repo's ./validate-spice UUID; test with ./test-spice UUID.
3. Translations: Gettext boilerplate
     Gettext.bindtextdomain(UUID, GLib.get_home_dir() + "/.local/share/locale");
     function _(text) { return Gettext.dgettext(UUID, text); }
   Whole sentences with %s format tokens. .pot via ./cinnamon-spices-makepot UUID.
   Only .po files, never .mo.
4. Synchronous I/O: the artwork check loads icon images with
   GdkPixbuf.Pixbuf.new_from_file_at_scale (blocks the desktop briefly).
   Reviewers flag sync I/O: make it async or do it once per icon and cache
   the result.
5. Minimum Cinnamon: the checklist lists JS engines mozjs 102 / 115 / 128 /
   140. Cinnamon 4.0 (Mint 19) ran mozjs 52. State "Cinnamon 5.4 / Mint 21 or
   newer" instead; Mint 19 and 20 are out of support.
6. Final check that every signal connected to outside objects (global.stage,
   theme, settings) is disconnected on removal; consider a SignalManager.
7. Use named return values (GLib.SOURCE_REMOVE / CONTINUE,
   Clutter.EVENT_STOP / PROPAGATE).
8. Judgement call: the checklist says an applet's behavior "should be
   contained to its panel actor and menus/popups". The zoomed copy is drawn
   above the panel and a small click zone appears there while zoomed. Explain
   in the pull request: temporary, popup-like, tied to hover, overrides
   nothing in Cinnamon.
9. Same checklist applies later to the three clone applets.

## v1.6
- Zoom size is a percentage of the panel icon (100% and up); the resulting
  sizes are shown in a field in Configure.
- Styles: Smooth, Bouncy, Elastic, Spin. Shrink always uses the smooth curve.
- Speed: Faster / Normal / Slower. Grow time = 110 ms + 3.75 ms per px of
  growth (100-400 ms), x0.7 / x1 / x1.5, x1.4 bouncy, x2 elastic, spin min 450.
- Artwork handled automatically per icon: same drawing (same file, or pixel
  difference under 12) -> instant swap; different -> fixed cross-fade
  (100 ms smooth, 60 ms bouncy/elastic, 100 ms on shrink; spin swaps edge-on).
- Hidden overrides in the settings file: artwork-mode (auto/fade/instant/match),
  grow-ms, shrink-ms (0 = automatic).
- Test data: HoverZoomerLaunchers.ods (best cross-fade ~ constant time,
  ~100 ms for smooth styles, 50-80 ms for fast-start styles).

## Previous state (v1.5)
- Zoom copy lives above the panel; grows/shrinks with Clutter easing.
- Grow starts only after the first frame is drawn (avoids losing the start).
- Pointer above the panel tracked by polling; click zone added only when needed.
- Panel icon artwork: "theme" (small theme icon, cross-fades) or "match"
  (large artwork scaled down, no jump).
- Cross-fade: small and large artwork grow together in one container, so no
  double icon; length = % of grow/shrink time (default 50%).
- Debug timing log: setting "Log animation timing", read with
  `grep hzl ~/.xsession-errors | tail -30`.

## Now: characterize the animation
- Try each easing style with different durations and cross-fade lengths.
- Note best settings -> they become the defaults.
- Known: themes whose small icons differ a lot (e.g. Yaru folders) show more
  change at the end of the shrink than icons like Firefox.
- 100 ms: cross-fade 20–60% fine, 50% best.
- Checks: fast moves across icons, re-hover mid-shrink, hover/click the raised
  part, second monitor, other panel heights, vertical panels.

## Hover behavior (after the animation is settled)
- Collect the other hover behaviors noticed here.

## Fixed in v1.11: hover above the panel sometimes lost (old notes below)
- Seen every so often: moving up onto the raised icon drops the zoom; the next
  hover works.
- The hover area is already full size from the start, so the pointer can't
  outrun it.
- Likely cause: a thin gap between the top of the launcher button and the top
  edge of the panel (applet/panel padding). The pointer is then neither on the
  button nor in the area above the panel, and the zoom closes at once.
- Fix: extend the hover area down to the button so there is no gap, and give a
  short grace period before closing. Reproduce first (debug log can record
  leave events and pointer position).

## Clones or extension (open question, v1.25)
Option A, three forked applets (the original plan): we own the code, the zoom
can be built in properly (e.g. Window List: icons zoom, text stays). But users
must swap applets, and we maintain three large forks that miss Cinnamon's
own fixes. Panel Launchers clash: Cinnamon's "Add to panel" picks one applet
with the panellauncher role.
Option B, one Cinnamon extension that adds the zoom to the stock Panel
Launchers, Grouped Window List and Window List: users keep their applets and
settings and get Cinnamon's updates; one codebase. Extensions are allowed to
change core behavior (applets are not, per the Spices checklist). The zoom
settings would live in the extension's own settings window; we can't add a
page to the stock applets' windows (their files belong to Cinnamon). Risk:
it depends on the stock applets' internals (which actor is the icon, when
icons are made and replaced), which can change between Cinnamon versions.
Suggested next step: a small test extension on stock Panel Launchers only, to
see how cleanly the zoom attaches, before choosing.

## Later: three applets, clones of Cinnamon's, plus the zoom
1. Panel Launchers clone
   - Declare the panel-launcher role so "Add to panel" from the Menu works.
   - Accept drags from the Menu.
   - Right-click menu per launcher (Remove, etc.).
   - One setting like the original: "Allow dragging of launchers".
   - Check the Grouped Window List also claims the panel-launcher role.
2. Grouped Window List clone (start from Cinnamon's source)
3. Window List clone: only the icons zoom, text stays put.
- Source: /usr/share/cinnamon/applets/ (panel-launchers@cinnamon.org,
  grouped-window-list@cinnamon.org, window-list@cinnamon.org) or the
  linuxmint/cinnamon repository on GitHub. GPL licensed.

## Resting icon size
- Cinnamon sets it per panel zone (left / center / right) in Panel settings,
  "Colored icon size" dropdown.
- For a seamless Cinnamon feel, follow that setting by default.
- Optional exact-pixel override (current "Icon size in the panel", 0 = follow
  the panel zone).
