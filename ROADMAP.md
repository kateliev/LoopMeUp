# Project Roadmap — Electronics for Kids

A multi-year build. This plan separates **what** gets made, **where** it gets made, and **in what order**.

## Two environments

- **Web Claude (here):** planning, design, specs, handouts, curriculum, concept-graph authoring, reviewing rendered output. No repo access; produces documents.
- **Claude Code (the repo):** building the drawing tool, the card pipeline, rendering cards, running validations, committing.
- **You:** the decisions only you can make — repo name/host, spec-format fork, sourcing region, card house-style tokens.

## Already done

- `tech-tree.svg` — project-level dependency map (34 cards).
- `lessons-toc.md` — draft lessons index (needs v2: + concept tags).
- `EL2` example card — the format demo (kid-front pictorial + parent-back contents).
- Generator design — elaborated in chat (shared-netlist, sprites-as-glyphs-with-anchors, turtle layout, three renderers).

## Repo

Recommended: **yes.** Proposed layout:

```
<project-name>/
├── README.md                 # whole-project handout (orientation for any session)
├── ROADMAP.md                # this file
├── docs/
│   ├── curriculum-toc.md      # lessons index + concept tags
│   ├── tech-tree.svg          # project tech tree
│   ├── card-spec.md           # card format: front/back anatomy, schematic seed
│   ├── netlist-schema.md      # the shared circuit-description contract
│   └── learning-graph/        # concept DAG: csv + json + viewer (lifted method)
├── tool/                      # the pictorial drawing generator (parallel task)
│   ├── HANDOUT.md             # agent handout to build/refine the tool
│   ├── spec.md                # generator design spec
│   └── parts/                 # sprite library (vector groups + named anchors)
├── cards/                     # per-lesson: netlist spec + rendered kid.svg/schematic.svg + bom
│   └── EL2/ ...
├── kit/                       # aggregated BOM + per-tier buying lists
└── sims/                      # MicroSims (optional, later)
```

## Tracks

- **A — Curriculum & content:** the lessons, concepts, card format. Mostly web Claude.
- **B — Pictorial drawing tool:** the generator (your parallel task). Claude Code.
- **C — Card production:** authoring netlists per lesson + rendering both layers. Claude Code, long tail.
- **D — Infrastructure & rigor:** repo, concept graph, graph validation, BOM. Mixed.

## The shared contract (read first)

One **netlist** (components + 2-ended leads) is the single source of truth. From it:
schematic (Schemdraw), pictorial-clip (this tool), pictorial-breadboard (later), BOM, and a sim could all be derived. **Defining the netlist schema gates both the tool (B) and the cards (C)** — so it comes before either.

## Sequenced deliverables

### Phase 0 — Setup (now, here in web Claude)
0.1 — *(you)* pick repo name + host; create empty repo.
0.2 — **Whole-project handout** → `README.md`: vision, glossary, repo map, the two-environment split, conventions, links to specs. *(This is your item #3.)*
0.3 — **Card format spec** → `docs/card-spec.md`: front/back anatomy, the schematic-seed corner, ID scheme.
0.4 — **Netlist schema** → `docs/netlist-schema.md`: the shared contract. *(Blocks B and C.)*
0.5 — **Drawing-tool handout** → `tool/HANDOUT.md` + `tool/spec.md`: the generator design, schema reference, phase plan, acceptance test (reproduce EL2 from a spec), tech constraints, style tokens. *(Your item #1.)*
0.6 — **Curriculum TOC v2** → `docs/curriculum-toc.md`: current index + a `concepts:` tag per lesson, lifting the learning-graph method from the reference repo. *(Your item #2.)*

### Phase 1 — Foundations (Claude Code, two parallel threads)
1.B — Build the tool to **Phase-1**: 5 sprites + anchors + explicit-coordinate placement; reproduce the EL2 card from a netlist. (Acceptance gate.)
1.D — Stand up the **learning graph**: concept list → DAG (csv/json) → vis-network viewer; run DAG/connectivity/longest-path checks on the project tech tree too.

### Phase 2 — Make it real
2.B — Tool **Phases 2–4**: turtle layout, clip-jaw + droop + labels, theming tokens, layered SVG.
2.C — Author the first strand (EL1–EL7) as netlists; render kid + schematic layers; review here.

### Phase 3 — Kit
3 — Generate **BOM** from the authored card netlists; aggregate into the three tier buying lists; *then* resolve the deferred store-links task (needs your sourcing region).

### Phase 4+ — Scale out
- Author remaining strands by tech-tree order.
- Add the **breadboard renderer** when reaching TI3 / the binary era.
- micro:bit capstone cards; MicroSims as optional companions.

## Dependency cheatsheet

- `netlist-schema` → before tool build **and** card authoring.
- `card-spec` → before the tool handout.
- tool Phase-1 → before any card rendering.
- concept list → before the learning graph.
- authored card netlists → before BOM → before store-links.

## Handouts and what each holds

1. **README (project):** the orientation any fresh Claude Code session reads first — vision, glossary, repo map, conventions, environment split.
2. **tool/HANDOUT:** everything to build/refine the generator — spec, schema, phase plan, acceptance test, constraints, tokens.
3. **card-authoring handout (later):** how to write a lesson netlist — conventions, naming, the turtle idiom, examples.

## Open decisions for you (these gate the handouts)

- **Spec format fork:** is the source-of-truth a **Python DSL** (Schemdraw-style, layout-as-code, expressive) or **declarative data** (YAML/JSON, cleaner for "one truth feeding many renderers," thin builder on top)? Affects the schema, the tool handout, and authoring.
- **Layout strategy:** author-driven **turtle** (predictable, v1-ready) vs **zone-hinted auto-layout** (less typing, harder to keep traceable). Recommendation: turtle first.
- **Repo name + host:** GitHub vs your own server.
- **Card house-style tokens:** your design call (can come after the tool works).
