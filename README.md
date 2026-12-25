# The Crew (Xbox 360) offline

Patches that make **The Crew (2014, Xbox 360)** playable without Ubisoft's servers, which closed in 2024. The game
already carries part of an offline mode in its code; these patches turn it on and rebuild the answers that used to come
from the server.

*[Español más abajo](#español)*

**This repository has no game files.** You need your own copy of the game (both discs). Unofficial fan project, not
affiliated with Ubisoft or Microsoft.

## What works

Tested on Xenia Canary (Windows), by a person and with an automatic driver:

- The menu shows *Play offline* and the game starts a new career: prologue, map, missions, free roam.
- Missions finish and pay: experience, money, levels, upgrade points and the skills each mission unlocks.
- The first car at the dealer and the first kit at the tuner are really delivered and charged.
- Data stations are recorded.
- The career is saved to `cache:\The Crew\1.gameSave` and loads again when you reopen the game.

Not tested in the game: cars bought after the first one, kits paid with money, landmarks, collectibles and the missions
after *Meet Zoe*. Not done: PvP and faction missions (they need other players) and the experience of driving skills.
There is a single save slot.

Two patches are always on: the interior camera no longer shakes (a bug of the original game), and the Uplay entry of the player panel
does nothing instead of leaving the game. Both were seen working in PC translations of the game, not in Xenia.

## Use it on Xenia

Your game must be this version: title ID `555308CB`, no title update. The patch file is tied to the module hash
`687909AFEA2A0C75`; with another version it does not apply.

1. In Xenia, install the 5 data packages of the discs (`Content\0000000000000000\555308CB\00000002\`, 3 on disc 1 and 2
   on disc 2). `python herramientas/instala.py` does it too (see [Tools](#tools)).
2. Copy [`xenia/patches/555308CB - The Crew.patch.toml`](xenia/patches) to Xenia's `patches` folder.
3. In `xenia-canary.config.toml`: `apply_patches = true`, `mount_cache = true` and `readback_resolve = "fast"` (with
   `"none"`, pieces of the car disappear: the game reads an image back to decide what it draws).
4. Open **disc 2** and choose *Play offline*. The first load takes a minute or two.
5. Once the game has saved (after the first mission), replace the patch file with the one in
   [`xenia/patches-continue`](xenia/patches-continue). It is the same file with the last patch, the one that loads the
   save, turned on. Without it, every start is a new career. What it does when there is no save yet is untested.

Do not mix `render_target_path_d3d12 = "rtv"` with `readback_resolve = "fast"`: the game stops with *Disc Read Error*.

## Use it on a real Xbox 360

**We have not tried this. If you do, please open an issue with the result.** It needs a console that runs unsigned code
(RGH or JTAG); a stock console will refuse it.

```
python herramientas/xex_parcheado.py default.xex juego.bin "xenia/patches/555308CB - The Crew.patch.toml" salida.xex
```

writes disc 2's executable, decrypted, uncompressed and with the enabled patches applied. What may matter there:

- The hashes and the signature inside the XEX are not rebuilt. You may have to pass the result through XexTool.
- The first patch (824CEE50) exists because Xenia keeps the installed packages as folders. On a console they stay as
  packages, so set its `is_enabled` to `false` first.
- The other patches only touch the game's own code; nothing in them depends on Xenia.
- Work on a copy and keep the console away from Xbox Live.

## Tools

Python 3.11 or newer, run from the root of the repository. Put your discs in `juego/` as `The Crew (Disc 1).iso` and
`The Crew (Disc 2).iso`.

| File in `herramientas/` | What it does |
|---|---|
| `parches.py` | Writes the patch file. All the routines are assembled here, with notes on what each one does |
| `xiso.py`, `stfs.py` | List and extract the discs and the packages inside them |
| `instala.py` | Installs the 5 packages for Xenia, or for the [PC version](https://github.com/nicogcf2007/thecrew-recomp) |
| `xex.py` | Information, integrity check and memory image of a XEX (needs `pycryptodome`). For an encrypted one, give the retail key in `XEX2_RETAIL_KEY`; it is not included |
| `xex_parcheado.py` | Applies the patch file to the executable |
| `prueba_*.py`, `sonda.py` | Run the patches in a small PowerPC interpreter and check the results (`prueba_recompensas.py` uses `unicorn`). They need `herramientas/tabla_xp.bin`, which `prueba_recompensas.py` reads the first time from your own game running in Xenia |
| `jugar.ps1` | Builds the right patch file (with or without a save), backs the save up and opens Xenia from `xenia/` |

`python herramientas/xex.py bloque default.xex juego` writes `juego.bin`, the memory image the other tools use. SHA-256 of
the files these patches were made for:

```
default.xex (disc 2)  928fdc60628b2b0a58133f691772279755c0b6278be557bc64224aff2fa7ecf1
juego.bin             8fb5936d24b898653078010fb37a0b1544ec356e1a6adf84fbbb1f35c37c329d
```

[docs/how-it-works.md](docs/how-it-works.md) explains why the game failed offline and what each patch changes, with
addresses. The code comments are in Spanish.

## Related

- [thecrew-recomp](https://github.com/nicogcf2007/thecrew-recomp): the same game recompiled for PC, without an emulator.
- [thecrew-nx](https://github.com/nicogcf2007/thecrew-nx): the port to Nintendo Switch.

## License

MIT, see [LICENSE](LICENSE). The Crew is a trademark of Ubisoft Entertainment.

---

## Español

Parches para jugar **The Crew (2014, Xbox 360)** sin los servidores de Ubisoft, que cerraron en 2024. **Aquí no hay
ningún archivo del juego**: hace falta tu propia copia (los dos discos).

**Funciona (probado en Xenia Canary):** partida nueva, conducción libre, misiones con sus recompensas, primer coche,
primer kit del taller, estaciones de datos, y guardar y continuar.

**Sin probar en el juego:** coches comprados después del primero, kits pagados con dinero, lugares, coleccionables y las
misiones posteriores a *Meet Zoe*. **Sin hacer:** misiones contra otros jugadores y de facción.

**Siempre activos:** la vista interior ya no tiembla (fallo del juego original) y abrir Uplay desde el panel del jugador no hace nada, en vez
de sacarte del juego. Vistos en versiones convertidas a PC, no en Xenia.

**En Xenia:**
1. Instala los 5 paquetes de datos de los discos.
2. Copia `xenia/patches/555308CB - The Crew.patch.toml` a la carpeta `patches` de Xenia.
3. En la configuración: `apply_patches = true`, `mount_cache = true` y `readback_resolve = "fast"`.
4. Abre el **disco 2** y elige *Play offline*.
5. Cuando el juego haya guardado (tras la primera misión), cambia el archivo por el de `xenia/patches-continue`, que
   además carga la partida.

**En una Xbox 360 real no lo hemos probado.** Hace falta una consola modificada (RGH o JTAG). Arriba está cómo sacar el
ejecutable con los parches y qué puede fallar; si lo pruebas, cuéntalo en un *issue*.
