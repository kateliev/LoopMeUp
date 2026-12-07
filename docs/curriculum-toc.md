# Electronics — Lessons Index

Each entry is one card. **ID** matches the tech tree. The tree shows the *order* (strands interleave — you don't do all of one colour before the next); this index groups by *theme* so it's easy to find things and see each strand whole.

Format: **ID · Name** — what it does. *Idea:* the one new concept (water-words). *Adds:* new parts beyond what's already in the kit.

> The demo card "L2 — Switch & Light" becomes **EL2** under this scheme.
> `(opt)` = optional side-lesson, not on the tree; do it if he's curious or wants more reps.

---

## EL · Electricity — the foundations
- **EL1 · First Light** — battery, bulb, two leads; it lights. *Idea:* a circuit is a complete loop; the water has to get all the way round and back. *Adds:* battery pack, bulb + holder, clip leads.
- **EL2 · Switch & Light** — a switch turns it on and off. *Idea:* the switch is a drawbridge — lift it and the water can't pass. *Adds:* switch.
- **EL3 · One-Way Light (LED)** — swap the bulb for an LED + resistor. *Idea:* LEDs are one-way (polarity); the resistor is a narrow pipe that protects it. *Adds:* LEDs, resistor pack.
- **EL4 · Two in a Row** — two LEDs in series. *Idea:* in a row they share the push, so both are dimmer. *Adds:* —
- **EL5 · Two Side by Side** — two LEDs in parallel. *Idea:* side by side, each gets the full push. *Adds:* —
- **EL6 · What Conducts?** — a tester with a gap; touch coins, water, a finger. *Idea:* conductors vs insulators. *Adds:* —
- **EL7 · The Dimmer** — a knob (potentiometer) fades the light. *Idea:* a pipe you can pinch — more/less resistance. *Adds:* potentiometer.

## MO · Motion & magnetism
- **MO1 · The Spinner** — a motor with a propeller. *Idea:* electricity can make movement. *Adds:* DC motor, prop.
- **MO2 · Forwards & Backwards** `(opt)` — flip the leads. *Idea:* reversing polarity reverses the spin. *Adds:* —
- **MO3 · Electromagnet** — wind enamelled wire on an iron nail. *Idea:* electricity makes magnetism you can switch off. *Adds:* magnet wire, nails.
- **MO4 · The Buzzer You Built** `(opt)` — a contact the magnet pulls open, which lets go, which closes again… *Idea:* a thing that interrupts itself — a mechanical blink, before any chip. *Adds:* springy contact strip.
- **MO5 · Magnet Switch** — a reed switch fires a light when a magnet is near. *Idea:* a magnet can be a no-touch switch. *Adds:* reed switch, magnets.
- **MO6 · Dynamo** — spinning magnets in a hand-wound coil light two LEDs. *Idea:* movement makes electricity. *Adds:* strong magnets, more magnet wire.
- **MO7 · The Motor in Reverse** `(opt)` — one motor spins another, which lights an LED. *Idea:* a motor is also a dynamo. *Adds:* 2nd motor.

## TI · Timing & charge
- **TI1 · The Tank** — a capacitor charges, then fades an LED as it empties. *Idea:* a capacitor is a tiny tank that fills and drains. *Adds:* electrolytic caps.
- **TI2 · The Slow Goodbye** `(opt)` — bigger tank / narrower pipe = slower fade. *Idea:* timing = tank size × pipe width (RC). *Adds:* —
- **TI3 · The Heartbeat (Blinker)** — a 555 makes an LED blink forever. *Idea:* a circuit that switches *itself* on and off. **Breadboard enters here.** *Adds:* 555 timers, breadboard, jumpers.
- **TI4 · Fast & Slow** `(opt)` — a knob changes the blink rate. *Idea:* same circuit, tune the speed. *Adds:* —
- *`(opt)` TI3b · Two-Transistor Blinker — the same blink built from raw transistors, to see the guts. Adds: transistors.*

## SO · Sound
- **SO1 · Click & Tone** `(opt)` — a piezo clicks, then sings. *Idea:* electricity moving air = sound. *Adds:* piezo, small speaker.
- **SO2 · The Siren** — the 555 blink, sped up until you can *hear* it. *Idea:* the blinker and the siren are the **same circuit** at different speeds. *Adds:* —
- **SO3 · Tune Knob** `(opt)` — a knob slides the pitch. *Idea:* control the tone. *Adds:* —
- **SO4 · Two-Tone Warble** — a slow 555 steering a fast one. *Idea:* one circuit controlling another. *Adds:* 2nd 555.

## SE · Sensing
- **SE1 · Night Light** — an LDR + transistor switches an LED on in the dark. *Idea:* a sensor changes its resistance; the transistor acts on it. *Adds:* LDR.
- **SE2 · Hand Theremin** — wave a hand over the LDR to bend the siren's pitch. *Idea:* sensor + sound = an instrument. *Adds:* —
- **SE3 · Touch / Moisture** `(opt)` — two probes; a finger or water bridges them. *Idea:* your body conducts a little; amplify it. *Adds:* —
- **SE4 · Heat Sense** `(opt)` — a thermistor reacts to warmth. *Idea:* temperature changes resistance. *Adds:* thermistor.

## TR · The transistor (the valve)
- **TR1 · Tiny Tap, Big Flow** — a trickle into the base switches a motor or lamp. *Idea:* a tiny push controls a big flow — amplification. *Adds:* transistors, flyback diode.
- **TR2 · The Latch** — two transistors make a thing that *stays on* after one tap. *Idea:* a circuit can **remember**. *Adds:* —
- **TR3 · The Amplifier** — a scratch on a piezo becomes loud in an earphone. *Idea:* a half-open valve copies a small signal. *Adds:* crystal earphone, piezo disc.
- **TR4 · Logic from a Transistor** — NOR with one transistor, then NAND with two. *Idea:* gates are only transistors. *Adds:* —

## RA · Radio
- **RA1 · The Tuned Circuit** — a coil and a capacitor ring like a bell. *Idea:* current can swing. *Adds:* 100 mH choke.
- **RA2 · Radio without a Battery** — a crystal set. *Idea:* the tuned circuit picks one station. *Adds:* variable capacitor, germanium diode, antenna wire.
- **RA3 · Radio with an Amplifier** — RA2 + TR3. *Idea:* two known circuits make a new one. *Adds:* —

## LO · Logic gates
- **LO1 · Hand Logic: AND** — two switches in a row; light only if **both**. *Idea:* AND = both. *Adds:* 2nd switch.
- **LO2 · Hand Logic: OR** — two switches side by side; light if **either**. *Idea:* OR = either. *Adds:* —
- **LO3 · Hand Logic: NOT** — a press that turns the light **off**. *Idea:* NOT = the opposite. *Adds:* —
- **LO4 · The Chip Does It** — a 4000-series gate does the same, with LEDs on every input and output. *Idea:* a chip is just fast, tiny logic. *Adds:* 4081/4001 gates.
- **LO5 · NAND is King** — build AND, OR and NOT all from one NAND chip. *Idea:* one gate can make every other (universality). *Adds:* 4011.
- **LO6 · XOR: Difference** — light when the two inputs **disagree**. *Idea:* XOR = "different." *Adds:* 4070.
- **LO7 · Memory Cell** — cross two NANDs into a 1-bit memory you set and reset. *Idea:* gates can remember a bit (this *is* TR2, in chips). *Adds:* —

## BI · Binary & counting
- **BI1 · Counting on Lights** — four LEDs as 1-2-4-8; flip them to make any number. *Idea:* binary and place value. *Adds:* —
- **BI2 · The Counter** — a 4017 lights one LED at a time as you press a button. *Idea:* a chip that counts presses. *Adds:* 4017.
- **BI3 · Clock + Counter** — feed the 555 blink into the 4017: it counts by itself. *Idea:* a clock drives a counter = automatic sequence. *Adds:* —
- **BI4 · Show the Digits** — a counter drives a 7-segment display. *Idea:* show the count as a real number. *Adds:* 4026/4511 + 7-seg.
- **BI5 · Reaction Game** — a fast clock races a counter; a button stops it; the score shows. *Idea:* a whole little machine from parts he knows. *Adds:* —
- **BI6 · Voting** — two transistors add three bits. *Idea:* resistors can count votes. *Adds:* 2-way switches.
- **BI7 · The Calculator** — two-bit plus two-bit, five transistors, no chips. *Idea:* carry the one. *Adds:* —

## MB · micro:bit (the capstone — same clip leads)
- **MB1 · Hello micro:bit** — clip a button and LED to the pins; light the matrix in MakeCode. *Idea:* a computer you program, on the same clip leads. *Adds:* micro:bit.
- **MB2 · It Reacts** `(opt)` — built-in tilt / light / temperature sensors drive the display. *Idea:* sensing + decisions, in code. *Adds:* —
- **MB3 · Clip the Old Builds** — drive the motor (via transistor), read the LDR, sound the piezo — all from code. *Idea:* code now commands the discrete world he built by hand. *Adds:* alligator-to-male jumper leads.
- **MB4 · Blocks to Python** — remake a favourite in MicroPython. *Idea:* real text code — Dad's world. *Adds:* —
- **MB5 · His Own Project** — open-ended; he designs it. *Idea:* he's the engineer now. *Adds:* —

---

### Kit growth, at a glance
- **Tier 1 (EL–TI1, MO):** battery packs + AAs, clip leads, bulbs + E10 holders, LEDs, resistor pack, switches, motor + prop, magnet wire + nails, magnets, reed switch, potentiometer, multimeter.
- **Tier 2 (TI3 onward):** breadboard + jumpers, 555s, transistors + diodes, piezo + speaker, LDR, caps, 4000-series gates (4001/4011/4070/4081), 4017 counter, 4026/4511 + 7-seg.
- **Tier 3 (MB):** micro:bit (owned) + alligator-to-male jumper leads.
