# Encoding & Tile Standard

Chosen by Vassil on 2026-12-07, over the first version with a 500 x 1000 cell (last in commit 38d9a9c).

## Tile
- UPM 1000. Every glyph is one square tile, **1000 x 1000**, line height 1. Nothing hangs out.
- Ascender 780, descender -220. Wires run at y = 280, the middle of the tile.
- Wires pass the tile edge by 5 units, so no gaps show on screen.

## Parts
One rule: **a part is its name in braces**, `{lamp}`. The whole word becomes one tile.
The feature is `rlig`, so it also works where normal ligatures are off.

| Word | Handle | Code | Part |
| --- | --- | --- | --- |
| `{lamp}` | `lamp.h` | E100 | lamp |
| `{resistor}` | `res.h` | E102 | resistor (IEC box) |
| `{potentiometer}` | `pot.h` | E114 | potentiometer, used as a variable resistor |
| `{switch_open}` | `sw.ho` | E104 | switch, open |
| `{switch_closed}` | `sw.hc` | E105 | switch, closed |
| `{clips}` | `gap.h` | E116 | open clips: a gap to fill |
| `{led_right}` | `led.r` | E108 | LED, current to the right |
| `{led_left}` | `led.l` | E109 | LED, current to the left |
| `{motor}` | `motor.h` | E118 | motor |
| `{reed_open}` | `reed.h` | E11A | reed switch, normally open |
| `{cell_plus_left}` | `batt.hp` | E10C | one cell, plus on the left |
| `{cell_plus_right}` | `batt.hm` | E10D | one cell, plus on the right |
| `{battery_plus_left}` | `pack3.hp` | E110 | 3xAA pack, plus on the left |
| `{battery_plus_right}` | `pack3.hm` | E111 | 3xAA pack, plus on the right |

The second set has glyph names equal to the words, codes from E120:

`{lamp_v}` `{motor_v}` `{resistor_v}` `{potentiometer_v}` `{switch_open_v}` `{clips_v}` `{led_down}` `{battery_plus_up}` `{coil}` `{coil_v}` `{button}` `{button_v}` `{capacitor}` `{capacitor_v}` `{electrolytic_plus_left}` `{electrolytic_plus_up}` `{diode_right}` `{diode_up}` `{speaker}` `{speaker_v}` `{piezo}` `{piezo_v}` `{light_sensor}` `{light_sensor_v}` `{heat_sensor}` `{heat_sensor_v}` `{npn}` `{npn_left}` `{inputs}` `{gate_and}` `{gate_nand}` `{gate_or}` `{gate_nor}` `{gate_xor}` `{gate_not}` `{hop}` `{chip_tl}` `{chip_tr}` `{chip_bl}` `{chip_br}` `{chip_h}` `{chip_v}` `{pin_left}` `{pin_right}` `{pin_top}` `{pin_bottom}` `{strip}` `{magnet_up}` `{antenna}` `{ground}` `{capacitor_variable_v}` `{earphone_v}` `{supply_plus}` `{supply_minus}` `{input_switch}` `{switch_two_way}` `{switch_two_way_left}` `{voltmeter}` `{ammeter}` `{ohmmeter}` `{buzzer_plus_left}` `{solar_plus_left}` `{compass}`

- `{strip}` stands right above `{magnet_up}`: the magnet pulls the strip off its screw.

- `{switch_two_way}` has its common terminal on the left and one contact above and one below. `{switch_two_way_left}` is mirrored.
- `{compass}` is a compass under a wire that runs left to right.
- `_v` is the standing version of a part. `{led_down}`, `{diode_up}` say where the current goes.
- `{npn}` has its base on the left, collector on top, emitter below. `{npn_left}` is mirrored.
- Gates take their inputs from an `{inputs}` tile on their left, which joins the wires from above and below.
- `{hop}` is a crossing without a joint.
- Chips are built from tiles: corners `{chip_tl}`..., edges `{chip_h}` `{chip_v}`, and edges with a pin `{pin_left}`...
- `python tool/check_diagrams.py TI3` checks that all wires meet and lists the connections.

- Names: lowercase English words joined with `_`: the part first, then its state or direction.
- Braces, not `<lamp>`: a browser reads that as an HTML tag and drops it.
- Letters (capitals only, one glyph for both cases) and figures show the word while it is typed or misspelled.
- Do not mix other text, such as Cyrillic or `Ω`, into a diagram: browsers can split a word there.

## Wires
Box-drawing characters, or signs from the keyboard:

| Wire | `─` | `│` | `┌` | `┐` | `└` | `┘` | `├` | `┤` | `┬` | `┴` | `┼` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Key | `-` | `\|` | `[` | `]` | `(` | `)` | `>` | `<` | `~` | `^` | `+` |

Tees and `┼` include the dot. A dot always means "joined".

## Writing a diagram
Every wire character is one tile. Every `{word}` is one tile. A space is one empty tile.
This is EL3, 9 tiles wide:

```
┌{switch_open}──{resistor}──{led_right}┐
│       │
│       │
└───{battery_plus_left}───┘
```

## Labels
Labels are normal text (`.diagram span` in `cards/card.css`), not part of the font.
`--r` and `--c` are the row and column of the tile, from 1. The label centres under it:

    <span style="--r:1;--c:5">РЕЗИСТОР<br>220&nbsp;Ω</span>

## Later
- A vertical reed switch and single cell, when a card needs them.
