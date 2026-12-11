# Biseau

Biseau (French for “bevel”) is a neutral XCursor theme based on Bibata Modern Classic. The pointer has a stepped diagonal and an even pixel heel, the status badges use chamfered tiles with distinct symbols, and the resize corners are faceted. The rest of Bibata's shapes and animations are rendered in grayscale.

![Biseau cursor samples on dark and light backgrounds](docs/screenshot.png)

## Build and try

Build with Python 3, Pillow and a copy of the original [Bibata Modern Classic v2.0.7 theme](https://github.com/ful1e5/Bibata_Cursor/releases/tag/v2.0.7). By default the script reads the system copy; pass `--source /path/to/Bibata-Modern-Classic` to use an extracted copy instead.

```sh
/usr/bin/python build.py build/Biseau
cp -a build/Biseau ~/.local/share/icons/
```

Select **Biseau** in Noctalia's Cursor panel. Some apps cache their cursor theme and may need to be reopened. The installed Biseau theme has its own cursor files and does not need Bibata at runtime.

XCursor stores raster frames, so it cannot read Noctalia palette roles at runtime. A palette-following variant would need to be rebuilt when the palette changes, and clients would still need to reload their cursor theme.

## License

GPL-3.0-or-later. Biseau modifies Bibata Modern Classic's artwork (2026-12-11). See `LICENSE` for the upstream copyright notice and license.

## Credits

Thanks to these open source projects:

- [Bibata Cursor](https://github.com/ful1e5/Bibata_Cursor) (GPL-3.0-or-later), by Abdulkaiz Khatri: the original cursor artwork, animations, aliases, and hotspots.
