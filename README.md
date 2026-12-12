<p align="center">
  <img src="xl-powdered-sugar@xlcheese/files/xl-powdered-sugar@xlcheese/icon.png" width="128" alt="xl-Powdered Sugar icon">
</p>

<h1 align="center">xl-Powdered Sugar Animated Icons</h1>

<p align="center">Hover and click animations for the icons in your Cinnamon panel.</p>

xl-Powdered Sugar is an extension for the Cinnamon desktop (Linux Mint). It adds
hover and click animations to the icons of Cinnamon's own **Panel Launchers**,
**Grouped Window List** and **Window List** applets. It doesn't replace them:
you keep your applets, their settings, and every update Cinnamon brings.

<!-- VIDEO: a short overview clip. Drag the .mp4 file onto this line in the GitHub editor. -->

![Screenshot: four panels with animated icons, and the settings window](xl-powdered-sugar@xlcheese/screenshot.png)

## Features

- **Six hover animations:** Smooth, Bouncy, Elastic, Spin, Flip and Fisheye.
- **Five click animations:** Press, Pulse, Hop, Ripple and Jello (or none).
- **Settings for each applet:** pick different animations for Panel Launchers,
  Grouped Window List and Window List.
- **Show Desktop and the menu button** (Cinnamon's Menu or Cinnamenu) can join
  in and animate with the applet next to them.
- **Lift shadow:** as an icon zooms toward you, it casts a soft shadow toward
  the panel that grows with it. Icons at rest keep their usual look.
- **Thumbnails stay visible:** window previews move out past the zoomed icon.
- Works with panels on any side of the screen, on X11 and Wayland.

## Hover Animations

<!-- VIDEO: Smooth, Bouncy, Elastic, Spin and Flip. -->

| Style | What it does |
| --- | --- |
| Smooth | Eases in and out of the zoom |
| Bouncy | Overshoots slightly, then settles |
| Elastic | Springs past the zoom size and wobbles |
| Spin | Spins like a wheel while hovered, the way the pointer swept past it, then settles upright |
| Flip | Turns once like a coin |
| Fisheye | Follows the pointer: the nearest icon grows the most, its neighbors a little less |

### Fisheye

<!-- VIDEO: a slow and a fast sweep with Fisheye. -->

## Click Animations

<!-- VIDEO: Press, Pulse, Hop, Ripple and Jello. -->

| Style | What it does |
| --- | --- |
| Press | Dips in, as if pressed, and springs back |
| Pulse | Swells briefly, then settles |
| Hop | Hops away from the panel and lands with a little bounce |
| Ripple | A fading copy ripples out from the icon |
| Jello | Squashes and stretches, wobbling to rest |

## Window List Thumbnails

<!-- VIDEO: hovering Window List icons with thumbnails showing above the zoom. -->

## Show Desktop and the Menu Button

<!-- VIDEO: the menu button and Show Desktop animating with the applet beside them. -->

Turn these on in the **General** tab. Show Desktop or the menu button then takes
the animations of the Panel Launchers, Grouped Window List or Window List applet
right beside it. Separators between them are fine.

## Settings

Open the settings from **System Settings > Extensions**: select
xl-Powdered Sugar and click the gear button.

- **Panel Launchers, Grouped Window List and Window List tabs:** turn each
  applet's animations on or off, pick its hover and click animations, and set
  the speed, icon size on hover, lift away from the panel, neighbors rising as
  the pointer nears, and extra space between icons. Each hover style remembers
  its own size and lift.
- **General tab:** turn the lift shadow on or off, hide the theme's hover
  highlight behind animated icons,
  join Show Desktop and the menu button, and turn on a debug log.

## Install

### From Cinnamon Spices

*(Coming soon.)* Open **System Settings > Extensions**, go to the **Download**
tab, search for "xl-Powdered Sugar", and install it. Then turn it on in the
**Manage** tab.

### From This Repository

```bash
git clone https://github.com/xlcheese/xl-powdered-sugar.git
cd xl-powdered-sugar
./install.sh
```

Then turn it on in **System Settings > Extensions**. To update, run
`git pull` and `./install.sh` again, then turn the extension off and on.

### Remove

Turn it off in **System Settings > Extensions**, then:

```bash
rm -r ~/.local/share/cinnamon/extensions/xl-powdered-sugar@xlcheese
```

## Compatibility

Tested on Linux Mint 22.3 (Cinnamon 6.6) and on the Linux Mint beta
(Cinnamon 6.8), on both X11 and Wayland. Needs Cinnamon 6.6 or newer.

## Troubleshooting

- **An applet doesn't animate:** make sure its switch is on in the settings,
  then turn the extension off and on.
- **Something looks wrong:** turn on **Log animation timing** in the General
  tab, repeat what you saw, and open the log (Alt+F2, type `lg`, Log tab). Lines
  from this extension start with `xl-Powdered Sugar:`. Please include them in
  your report.

Found a bug or have an idea? Open an
[issue](https://github.com/xlcheese/xl-powdered-sugar/issues).

## Translations

The text is ready for translation. The template is
[`po/xl-powdered-sugar@xlcheese.pot`](xl-powdered-sugar@xlcheese/files/xl-powdered-sugar@xlcheese/po/xl-powdered-sugar@xlcheese.pot).
Copy it to `<language>.po` (for example `de.po`), translate it, and send a pull
request.

## License

GPL-3.0. See [LICENSE](LICENSE).
