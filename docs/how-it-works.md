# How the offline patches work

Everything here comes from reading the retail executable of disc 2 (title ID `555308CB`, no title update) and from
watching it run in Xenia. Names of objects and fields are ours unless they appear in the game's own strings. Some of
them are deductions.

## Why it does not work as shipped

- The menu has a *Play offline* button that only shows when the UI variable `ProdOnly` is true. The game sets it to 0
  (`li r4,0` at 828EAF9C).
- Offline, every request to a service (`PlayerService`, `MissionService`, ...) goes to a local queue (83470A18) that looks
  a handler up by the CRC32 of the request's full name. 27 handlers are registered, but in the retail build their common
  body (834756C0) was emptied: it always answers 2, an error. The result is *The Crew services are unavailable*.
- With every answer forced to success the game goes on, but the answers are empty, so whatever the server used to
  calculate is missing: the finished mission, rewards, skills, bought cars.

## The patches

| Argument of `parches.py` | Address | What it does |
|---|---|---|
| (always) | 824CEE50 | Accepts the installed data as folders, the way Xenia keeps it |
| (always) | 8274A5A4, 8274A5A8 | Stops the interior camera from shaking (see below) |
| (always) | 825ECF78 | Opening Uplay from the player panel does nothing (see below) |
| `offline` | 828EAF9C | Shows *Play offline* |
| `offline` | 82CC34C8, 82CC34F8 | Offline mode even when a profile exists |
| `exito` | 834756C0 | Local services answer success; `GetOrCreatePlayer` gives a fixed local player ID |
| `compra` | 834756C0, 82A5A6B4 → 826244E0 | Buying cars and kits |
| `mision` | 82633368 | The answer of `ValidateMission` carries the finished mission (otherwise the prologue repeats forever) |
| `recompensas` | 82A56C3C → 826240E0 | Experience, money, levels, upgrade points and skills at the end of a mission |
| `respuestas` | → 82624200 | Data stations, collectibles, landmarks and skills are recorded without wiping experience and money |
| `cargar` | 82CC2FA8 → 82C2E030 | Loads `cache:\The Crew\1.gameSave` with the game's own save reader |

The new routines live in 826240E0-826284BC, a function of 0x43DC bytes that nothing references.

### The shaking interior camera

This one is a bug of the game itself, not of the missing servers. Every moving part of the car sends its position split in
two, whole and fraction, so that the GPU does not round it: 80 km away from the origin, a float moves in steps of 8 mm.
8274A440 stores the two halves the wrong way round, so the part that keeps the precision is rounded, and inside the car the
wheel, the mirrors and the needles shake. The two words swap the registers of the rounding and the subtraction, as the other functions that
do the same (8256E828, 833DF740) already have them. Checked in the PC translation of the game, with the same two
instructions swapped; not yet in Xenia.

### Uplay

The player panel (right stick click) has an Uplay entry. 825ECF78 starts another program of the disc, `uplaybrowser.xex`,
and never expects to come back. Its servers are gone, so the function now returns at once and the game goes on. The same
skip was seen working in the PC build of the Switch port; the patch itself has not been tried in Xenia.

### Rewards

The original formula was on the server. Ours is a deduction from the game's own table (`CITEntityXpMoneySettings`): value
per second for the level (capped at the mission's maximum) × the PvE factor × the medal, plus the mission's gifts. A level
up also gives one upgrade point, like the game's own level-up function (83471C50).

The medal is worked out from the points the mission ends with, with the game's own thresholds (829C8170: mission +0x364
platinum, +0x368 gold, +0x36C silver, +0x370 bronze), and only in the missions that have one (8295CB60). Bronze pays ×1,
silver ×1.05, gold ×1.1 and platinum ×1.15. Until 24 December 2026 the points themselves were taken for the medal, so the
factor was whatever their last two bits said.

Each mission also lists the skills it unlocks (+0x3A0, count in +0x3A4 >> 14). The server sent them back; without them
there is no data station radar, no dealers and no events, and the story stops at *Find the Data Station*.

### Buying

The original purchase logic is still in the executable and nothing calls it: 834717F8 builds the car with its 25 parts
from the data on the disc. The patch calls it for:

- `BuyNewCar` (B11F578E);
- the first car, which does not travel in `BuyNewCar` but inside `ValidateMission`;
- `BuyDress` (F70D87D3), the tuner's kits. It charges the price the shop window shows, or nothing if the story paid it.

If something fails, the default error stays in the answer and nothing is charged.

### Loading the save

The save does not store the class of each kit (street, stock, ...): online it was filled in when the garage arrived. The
patch recalculates it after loading (`tipo_kit`). Without it the game believes you own no street car and sends you back
to the tuner.

## Useful addresses

- Menu and connection state machine: 82CC3040. Offline success: 82CC2FA8. Failure: 82CC2748 (*Unable to load save*).
- `ValidateMission` request: +0x28 player, +0x30 mission, +0x38 points, +0x68 car model, +0x78 `CarBuyParams`. Answer:
  +0x20 mission, +0x28 level (0 = unchanged), +0x2C experience, +0x30 money, +0x34 credits, +0x38 upgrade points,
  +0xC8 car.
- Player: +0x10 experience, +0x20 level, +0x68 money, +0x7C credits, +0x84 tokens, +0x4D0 upgrade points.
- Local request object: request at +0x88, answer at +0x8C.
- Local save writer: 8263B930 → 82A57F20 → 8353EE80.

## Missing

Missions of online type 1 (PvP, 86) use `ValidatePVPMission`, and types 4 and 6 (faction, 41) use
`ValidateFactionMission`. Neither has a local handler; nor do records, scores and sessions. The 132 solo and co-op
missions use `ValidateMission`, which is answered.
