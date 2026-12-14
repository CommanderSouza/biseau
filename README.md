# Biseau

Biseau is Bibata Modern Classic in grayscale. It keeps the original silhouettes, symbols, sizes, hotspots and animation timing, and desaturates the colored badges, resize corners and spinners.

![Biseau cursor samples on dark and light backgrounds](docs/screenshot.png)

## Install

On Arch Linux and CachyOS, install `biseau-cursor-theme` from the signed Disroot repository
(setup in [Discordo's guide](https://git.disroot.org/souzaricardo/discordo/src/branch/noctalia/docs/arch-packages.md)):

```sh
sudo pacman -S biseau-cursor-theme
```

To build it yourself, `makepkg -D packaging/arch` downloads the original
[Bibata Modern Classic v2.0.7 theme](https://github.com/ful1e5/Bibata_Cursor/releases/tag/v2.0.7)
and converts it with `build.py` (plain Python 3). The script also runs on its own:
`python build.py --source /path/to/Bibata-Modern-Classic build/Biseau`.

Select **Biseau** in Noctalia's Cursor panel. Some apps cache their cursor theme and may need to be reopened. The installed Biseau theme has its own cursor files and does not need Bibata at runtime.

XCursor stores raster frames, so it cannot read Noctalia palette roles at runtime. A palette-following variant would need to be rebuilt when the palette changes, and clients would still need to reload their cursor theme.

## License

GPL-3.0-or-later. Biseau modifies Bibata Modern Classic's artwork (2026-12-11). See `LICENSE` for the upstream copyright notice and license.

## Credits

Thanks to these open source projects:

- [Bibata Cursor](https://github.com/ful1e5/Bibata_Cursor) (GPL-3.0-or-later), by Abdulkaiz Khatri: the original cursor artwork, animations, aliases, and hotspots.
