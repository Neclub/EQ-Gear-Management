# Favors of Fortune beta spell draft

Captured **2026-10-11** from logged-in EQ Resource beta spell search. This file is a beta snapshot to diff at launch. It is not loaded by EQ Gear Management.

Search: `spellsearch.php?name=&class={class}&level=126&range=greater&expac=fof&source=beta&searchname=true`

Anonymous fetches of that URL return no rows. This snapshot was taken while logged in.

Machine-readable copy: [FoF-Spell-Draft.json](FoF-Spell-Draft.json).

## Result

359 spell rows across 16 classes. 56 are Rk. III, which is the subset Missing Spells will use later. Every class page uses the expansion image `images/fof.jpg`. Spell levels in this snapshot are 126–130. No level above 130.

| Class | Levels present | Rows | Rk. III |
|---|---|---:|---:|
| Bard (`brd`) | 126, 127, 128, 129, 130 | 31 | 6 |
| Beastlord (`bst`) | 126, 127, 128, 129, 130 | 22 | 4 |
| Berserker (`ber`) | 126, 129, 130 | 13 | 2 |
| Cleric (`clr`) | 126, 128, 129, 130 | 22 | 3 |
| Druid (`dru`) | 126, 128, 130 | 16 | 2 |
| Enchanter (`enc`) | 126, 127, 128, 129, 130 | 17 | 4 |
| Magician (`mag`) | 126, 127, 128, 129, 130 | 21 | 5 |
| Monk (`mnk`) | 126, 127, 128, 129 | 22 | 3 |
| Necromancer (`nec`) | 126, 127, 128, 129, 130 | 23 | 3 |
| Paladin (`pal`) | 126, 127, 128, 129 | 31 | 3 |
| Ranger (`rng`) | 126, 127, 128, 129, 130 | 19 | 4 |
| Rogue (`rog`) | 126, 127, 128, 129, 130 | 25 | 5 |
| Shadow Knight (`shd`) | 126, 127, 128, 129 | 34 | 3 |
| Shaman (`shm`) | 126, 127, 128, 129, 130 | 20 | 3 |
| Warrior (`war`) | 126, 127, 128, 130 | 19 | 3 |
| Wizard (`wiz`) | 126, 127, 128, 130 | 24 | 3 |

Do not add `fof.jpg` to `EXPANSION_BY_IMAGE` until these rows are confirmed on `source=live`. The shipping catalog stays on Shattering of Ro.

## Reverify at launch

- Diff [FoF-Spell-Draft.json](FoF-Spell-Draft.json) against the same 16 URLs with `source=live`.
- Confirm the expansion image is still `fof.jpg` and the level block is still 126–130.
- Confirm Rk. III names and ids still match before any production scrape.

## Catalog

### Bard (`brd`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74300 |  | Diametric Psalm |
| 126 | 74291 |  | Requiem for the Lost III |
| 126 | 74294 |  | Requiem for the Lost Effect III Azia |
| 126 | 74292 |  | Requiem for the Lost III Rk. II |
| 126 | 74295 |  | Requiem for the Lost Effect III Beza |
| 126 | 74293 | yes | Requiem for the Lost III Rk. III |
| 126 | 74296 |  | Requiem for the Lost Effect III Caza |
| 126 | 74322 |  | Troubadour's Demeanor |
| 126 | 74325 |  | Troubadour's Demeanor Effect |
| 126 | 74323 |  | Troubadour's Demeanor Rk. II |
| 126 | 74326 |  | Troubadour's Demeanor Effect II |
| 126 | 74324 | yes | Troubadour's Demeanor Rk. III |
| 126 | 74327 |  | Troubadour's Demeanor Effect III |
| 127 | 74288 |  | Dirge of the Dryads IX |
| 127 | 74289 |  | Dirge of the Dryads IX Rk. II |
| 127 | 74290 | yes | Dirge of the Dryads IX Rk. III |
| 128 | 74297 |  | Cutting Disdain X |
| 128 | 74298 |  | Cutting Disdain X Rk. II |
| 128 | 74299 | yes | Cutting Disdain X Rk. III |
| 129 | 74313 |  | Amalithea's Demand |
| 129 | 74314 |  | Amalithea's Demand Rk. II |
| 129 | 74315 | yes | Amalithea's Demand Rk. III |
| 129 | 74294 |  | Requiem for the Lost Effect III Azia |
| 129 | 74295 |  | Requiem for the Lost Effect III Beza |
| 129 | 74296 |  | Requiem for the Lost Effect III Caza |
| 130 | 74316 |  | Pact of Sticks and Stones |
| 130 | 74319 |  | Fulmination of Broken Bones VI Azia |
| 130 | 74317 |  | Pact of Sticks and Stones Rk. II |
| 130 | 74320 |  | Fulmination of Broken Bones VI Beza |
| 130 | 74318 | yes | Pact of Sticks and Stones Rk. III |
| 130 | 74321 |  | Fulmination of Broken Bones VI Caza |

### Beastlord (`bst`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74585 |  | Diametric Fury |
| 127 | 74494 |  | Auspice of Shadows VII |
| 127 | 74495 |  | Auspice of Shadows VII Rk. II |
| 127 | 74496 | yes | Auspice of Shadows VII Rk. III |
| 128 | 74592 |  | Venomous Pact |
| 128 | 74595 |  | Venomous Fulmination VI Azia |
| 128 | 74593 |  | Venomous Pact Rk. II |
| 128 | 74596 |  | Venomous Fulmination VI Beza |
| 128 | 74594 | yes | Venomous Pact Rk. III |
| 128 | 74597 |  | Venomous Fulmination VI Caza |
| 129 | 74607 |  | Apostetrios' Demeanor |
| 129 | 74610 |  | Apostetrios' Demeanor Effect |
| 129 | 74608 |  | Apostetrios' Demeanor Rk. II |
| 129 | 74611 |  | Apostetrios' Demeanor Effect II |
| 129 | 74609 | yes | Apostetrios' Demeanor Rk. III |
| 129 | 74612 |  | Apostetrios' Demeanor Effect III |
| 130 | 74598 |  | Al`ele's Vindication VI |
| 130 | 74601 |  | Al`ele's Vindication Effect VI Azia |
| 130 | 74599 |  | Al`ele's Vindication VI Rk. II |
| 130 | 74602 |  | Al`ele's Vindication Effect VI Beza |
| 130 | 74600 | yes | Al`ele's Vindication VI Rk. III |
| 130 | 74603 |  | Al`ele's Vindication Effect VI Caza |

### Berserker (`ber`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74616 |  | Diametric Rage |
| 129 | 74613 |  | Arcblade VII |
| 129 | 74614 |  | Arcblade VII Rk. II |
| 129 | 74615 | yes | Arcblade VII Rk. III |
| 130 | 74629 |  | Obliterator's Pact |
| 130 | 74632 |  | Obliterator's Pact Trigger VI Azia |
| 130 | 74635 |  | Obliterator's Pact Selection VI Azia |
| 130 | 74630 |  | Obliterator's Pact Rk. II |
| 130 | 74633 |  | Obliterator's Pact Trigger VI Beza |
| 130 | 74636 |  | Obliterator's Pact Selection VI Beza |
| 130 | 74631 | yes | Obliterator's Pact Rk. III |
| 130 | 74634 |  | Obliterator's Pact Trigger VI Caza |
| 130 | 74637 |  | Obliterator's Pact Selection VI Caza |

### Cleric (`clr`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74053 |  | Diametric Blessing |
| 128 | 74047 |  | Anticipated Interposition VII |
| 128 | 74050 |  | Anticipated Healing VII Azia |
| 128 | 74048 |  | Anticipated Interposition VII Rk. II |
| 128 | 74051 |  | Anticipated Healing VII Beza |
| 128 | 74049 | yes | Anticipated Interposition VII Rk. III |
| 128 | 74052 |  | Anticipated Healing VII Caza |
| 129 | 74066 |  | Divine Response VI |
| 129 | 74069 |  | Responsive Light VI Azia |
| 129 | 74067 |  | Divine Response VI Rk. II |
| 129 | 74070 |  | Responsive Light VI Beza |
| 129 | 74068 | yes | Divine Response VI Rk. III |
| 129 | 74071 |  | Responsive Light VI Caza |
| 130 | 74038 |  | Erud's Retort X |
| 130 | 74041 |  | Erud's Channeled Mark X Azia |
| 130 | 74044 |  | Erud's Retort Effect X Azia |
| 130 | 74039 |  | Erud's Retort X Rk. II |
| 130 | 74042 |  | Erud's Channeled Mark X Beza |
| 130 | 74045 |  | Erud's Retort Effect X Beza |
| 130 | 74040 | yes | Erud's Retort X Rk. III |
| 130 | 74043 |  | Erud's Channeled Mark X Caza |
| 130 | 74046 |  | Erud's Retort Effect X Caza |

### Druid (`dru`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74211 |  | Diametric Winds |
| 128 | 74205 |  | Mysterious Ways VII |
| 128 | 74208 |  | Mending Mystery VII Azia |
| 128 | 74206 |  | Mysterious Ways VII Rk. II |
| 128 | 74209 |  | Mending Mystery VII Beza |
| 128 | 74207 | yes | Mysterious Ways VII Rk. III |
| 128 | 74210 |  | Mending Mystery VII Caza |
| 130 | 74198 |  | Arboreal Absolution III |
| 130 | 74201 |  | Arboreal Infusion III Azia |
| 130 | 74204 |  | Arboreal Absolution III Illusion |
| 130 | 74199 |  | Arboreal Absolution III Rk. II |
| 130 | 74202 |  | Arboreal Infusion III Beza |
| 130 | 74204 |  | Arboreal Absolution III Illusion |
| 130 | 74200 | yes | Arboreal Absolution III Rk. III |
| 130 | 74203 |  | Arboreal Infusion III Caza |
| 130 | 74204 |  | Arboreal Absolution III Illusion |

### Enchanter (`enc`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74544 |  | Diametric Reinforcement |
| 127 | 74566 |  | Enticer's Auspice VI |
| 127 | 74567 |  | Enticer's Auspice VI Rk. II |
| 127 | 74568 | yes | Enticer's Auspice VI Rk. III |
| 128 | 74560 |  | Chromatic Pact |
| 128 | 74563 |  | Chromatic Fulmination VI Azia |
| 128 | 74561 |  | Chromatic Pact Rk. II |
| 128 | 74564 |  | Chromatic Fulmination VI Beza |
| 128 | 74562 | yes | Chromatic Pact Rk. III |
| 128 | 74565 |  | Chromatic Fulmination VI Caza |
| 129 | 74569 |  | Enticer's Demand VI |
| 129 | 74570 |  | Enticer's Demand VI Rk. II |
| 129 | 74571 | yes | Enticer's Demand VI Rk. III |
| 130 | 74557 |  | Gravity Flux VI |
| 130 | 74558 |  | Gravity Flux VI Rk. II |
| 130 | 74559 | yes | Gravity Flux VI Rk. III |
| 130 | 74572 |  | Illusion: Oakstead Citizen |

### Magician (`mag`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74523 |  | Diametric Companion |
| 126 | 74519 |  | Lightning Strike |
| 127 | 74494 |  | Auspice of Shadows VII |
| 127 | 74495 |  | Auspice of Shadows VII Rk. II |
| 127 | 74496 | yes | Auspice of Shadows VII Rk. III |
| 128 | 74497 |  | Fossilized Kismet Bolt |
| 128 | 74498 |  | Fossilized Kismet Bolt Rk. II |
| 128 | 74499 | yes | Fossilized Kismet Bolt Rk. III |
| 129 | 74491 |  | Flame Arc XI |
| 129 | 74492 |  | Flame Arc XI Rk. II |
| 129 | 74493 | yes | Flame Arc XI Rk. III |
| 130 | 74536 |  | Firebound Pact |
| 130 | 74539 |  | Firebound Fulmination VI Azia |
| 130 | 74537 |  | Firebound Pact Rk. II |
| 130 | 74540 |  | Firebound Fulmination VI Beza |
| 130 | 74538 | yes | Firebound Pact Rk. III |
| 130 | 74541 |  | Firebound Fulmination VI Caza |
| 130 | 74500 |  | Summon Cauldron of Xev |
| 130 | 74501 |  | Summon Cauldron of Xev Rk. II |
| 130 | 74502 | yes | Summon Cauldron of Xev Rk. III |
| 130 | 74542 |  | Summon Orb of Flame XVIII |

### Monk (`mnk`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74242 |  | Diametric Form |
| 127 | 74264 |  | Lifewalker's Pact |
| 127 | 74267 |  | Lifewalker's Pact Trigger VI Azia |
| 127 | 74270 |  | Lifewalker's Pact Selection VI Azia |
| 127 | 74265 |  | Lifewalker's Pact Rk. II |
| 127 | 74268 |  | Lifewalker's Pact Trigger VI Beza |
| 127 | 74271 |  | Lifewalker's Pact Selection VI Beza |
| 127 | 74266 | yes | Lifewalker's Pact Rk. III |
| 127 | 74269 |  | Lifewalker's Pact Trigger VI Caza |
| 127 | 74272 |  | Lifewalker's Pact Selection VI Caza |
| 128 | 74255 |  | Curse of Eighteen Desires |
| 128 | 74258 |  | Curse of Eighteen Desires I |
| 128 | 74256 |  | Curse of Eighteen Desires Rk. II |
| 128 | 74259 |  | Curse of Eighteen Desires II |
| 128 | 74257 | yes | Curse of Eighteen Desires Rk. III |
| 128 | 74260 |  | Curse of Eighteen Desires III |
| 129 | 74282 |  | Lifewalker's Precision Strike |
| 129 | 74285 |  | Lifewalker's Precision Effect |
| 129 | 74283 |  | Lifewalker's Precision Strike Rk. II |
| 129 | 74286 |  | Lifewalker's Precision Effect II |
| 129 | 74284 | yes | Lifewalker's Precision Strike Rk. III |
| 129 | 74287 |  | Lifewalker's Precision Effect III |

### Necromancer (`nec`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74433 |  | Diametric Paroxysm |
| 127 | 74441 |  | Malevolent Pact |
| 127 | 74444 |  | Malevolent Fulmination VI Azia |
| 127 | 74442 |  | Malevolent Pact Rk. II |
| 127 | 74445 |  | Malevolent Fulmination VI Beza |
| 127 | 74443 | yes | Malevolent Pact Rk. III |
| 127 | 74446 |  | Malevolent Fulmination VI Caza |
| 128 | 74421 |  | Remote Sphere of Decay X |
| 128 | 74424 |  | Decay Effect X Azia |
| 128 | 74422 |  | Remote Sphere of Decay X Rk. II |
| 128 | 74425 |  | Decay Effect X Beza |
| 128 | 74423 | yes | Remote Sphere of Decay X Rk. III |
| 128 | 74426 |  | Decay Effect X Caza |
| 129 | 74430 |  | Burning Poison IV Azia |
| 129 | 74431 |  | Burning Poison IV Beza |
| 129 | 74432 |  | Burning Poison IV Caza |
| 129 | 74427 |  | Flesh to Poison IV |
| 129 | 74430 |  | Burning Poison IV Azia |
| 129 | 74428 |  | Flesh to Poison IV Rk. II |
| 129 | 74431 |  | Burning Poison IV Beza |
| 129 | 74429 | yes | Flesh to Poison IV Rk. III |
| 129 | 74432 |  | Burning Poison IV Caza |
| 130 | 74440 |  | Pustim's Grip of Decay |

### Paladin (`pal`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74099 |  | Diametric Force |
| 127 | 74093 |  | Penitent Mending VII Azia |
| 127 | 74096 |  | Penitent Reward VII Azia |
| 127 | 74094 |  | Penitent Mending VII Beza |
| 127 | 74097 |  | Penitent Reward VII Beza |
| 127 | 74095 |  | Penitent Mending VII Caza |
| 127 | 74098 |  | Penitent Reward VII Caza |
| 127 | 74096 |  | Penitent Reward VII Azia |
| 127 | 74097 |  | Penitent Reward VII Beza |
| 127 | 74098 |  | Penitent Reward VII Caza |
| 127 | 74090 |  | Reverent Penitence VII |
| 127 | 74093 |  | Penitent Mending VII Azia |
| 127 | 74091 |  | Reverent Penitence VII Rk. II |
| 127 | 74094 |  | Penitent Mending VII Beza |
| 127 | 74092 | yes | Reverent Penitence VII Rk. III |
| 127 | 74095 |  | Penitent Mending VII Caza |
| 128 | 74112 |  | Harmonious Blessing VI |
| 128 | 74115 |  | Harmonious Illumination VI Azia |
| 128 | 74113 |  | Harmonious Blessing VI Rk. II |
| 128 | 74116 |  | Harmonious Illumination VI Beza |
| 128 | 74114 | yes | Harmonious Blessing VI Rk. III |
| 128 | 74117 |  | Harmonious Illumination VI Caza |
| 129 | 74084 |  | Valiant Deflection VII |
| 129 | 74087 |  | Valiant Healing VII Azia |
| 129 | 74085 |  | Valiant Deflection VII Rk. II |
| 129 | 74088 |  | Valiant Healing VII Beza |
| 129 | 74086 | yes | Valiant Deflection VII Rk. III |
| 129 | 74089 |  | Valiant Healing VII Caza |
| 129 | 74087 |  | Valiant Healing VII Azia |
| 129 | 74088 |  | Valiant Healing VII Beza |
| 129 | 74089 |  | Valiant Healing VII Caza |

### Ranger (`rng`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74127 |  | Diametric Fusillade |
| 127 | 74121 |  | Storm of Arrows X |
| 127 | 74122 |  | Storm of Arrows X Rk. II |
| 127 | 74123 | yes | Storm of Arrows X Rk. III |
| 128 | 74134 |  | Grovestalker's Covariance |
| 128 | 74137 |  | Convergence of Flame VI Azia |
| 128 | 74135 |  | Grovestalker's Covariance Rk. II |
| 128 | 74138 |  | Convergence of Flame VI Beza |
| 128 | 74136 | yes | Grovestalker's Covariance Rk. III |
| 128 | 74139 |  | Convergence of Flame VI Caza |
| 129 | 74124 |  | Focused Storm of Arrows X |
| 129 | 74125 |  | Focused Storm of Arrows X Rk. II |
| 129 | 74126 | yes | Focused Storm of Arrows X Rk. III |
| 130 | 74143 |  | Grovestalker's Demeanor |
| 130 | 74146 |  | Grovestalker's Demeanor Effect |
| 130 | 74144 |  | Grovestalker's Demeanor Rk. II |
| 130 | 74147 |  | Grovestalker's Demeanor Effect II |
| 130 | 74145 | yes | Grovestalker's Demeanor Rk. III |
| 130 | 74148 |  | Grovestalker's Demeanor Effect III |

### Rogue (`rog`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74355 |  | Diametric Weapons |
| 127 | 74343 |  | Poison Spike Trap V |
| 127 | 74346 |  | Poison Spike Trap Effect V Azia |
| 127 | 74344 |  | Poison Spike Trap V Rk. II |
| 127 | 74347 |  | Poison Spike Trap Effect V Beza |
| 127 | 74345 | yes | Poison Spike Trap V Rk. III |
| 127 | 74348 |  | Poison Spike Trap Effect V Caza |
| 128 | 74368 |  | Poisonous Pact |
| 128 | 74371 |  | Poisonous Pact Effect VI Azia |
| 128 | 74369 |  | Poisonous Pact Rk. II |
| 128 | 74372 |  | Poisonous Pact Effect VI Beza |
| 128 | 74370 | yes | Poisonous Pact Rk. III |
| 128 | 74373 |  | Poisonous Pact Effect VI Caza |
| 129 | 74377 |  | Disassociative Puncture VI |
| 129 | 74378 |  | Disassociative Puncture VI Rk. II |
| 129 | 74379 | yes | Disassociative Puncture VI Rk. III |
| 130 | 74349 |  | Conditioned Reflexes III |
| 130 | 74352 |  | Conditioned Reflexes Trigger III Azia |
| 130 | 74350 |  | Conditioned Reflexes III Rk. II |
| 130 | 74353 |  | Conditioned Reflexes Trigger III Beza |
| 130 | 74351 | yes | Conditioned Reflexes III Rk. III |
| 130 | 74354 |  | Conditioned Reflexes Trigger III Caza |
| 130 | 74380 |  | Twisted Chance Discipline II |
| 130 | 74381 |  | Twisted Chance Discipline II Rk. II |
| 130 | 74382 | yes | Twisted Chance Discipline II Rk. III |

### Shadow Knight (`shd`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74173 |  | Diametric Fang |
| 127 | 74167 |  | Insolent Agitation VII Azia |
| 127 | 74168 |  | Insolent Agitation VII Beza |
| 127 | 74169 |  | Insolent Agitation VII Caza |
| 127 | 74170 |  | Insolent Influence Heal VII Azia |
| 127 | 74171 |  | Insolent Influence Heal VII Beza |
| 127 | 74172 |  | Insolent Influence Heal VII Caza |
| 127 | 74161 |  | Insolent Influence VII |
| 127 | 74164 |  | Insolent Reward VII Azia |
| 127 | 74162 |  | Insolent Influence VII Rk. II |
| 127 | 74165 |  | Insolent Reward VII Beza |
| 127 | 74163 | yes | Insolent Influence VII Rk. III |
| 127 | 74166 |  | Insolent Reward VII Caza |
| 127 | 74164 |  | Insolent Reward VII Azia |
| 127 | 74167 |  | Insolent Agitation VII Azia |
| 127 | 74170 |  | Insolent Influence Heal VII Azia |
| 127 | 74165 |  | Insolent Reward VII Beza |
| 127 | 74168 |  | Insolent Agitation VII Beza |
| 127 | 74171 |  | Insolent Influence Heal VII Beza |
| 127 | 74166 |  | Insolent Reward VII Caza |
| 127 | 74169 |  | Insolent Agitation VII Caza |
| 127 | 74172 |  | Insolent Influence Heal VII Caza |
| 128 | 74180 |  | Harmonious Disruption VI |
| 128 | 74183 |  | Precise Disruption VI Azia |
| 128 | 74181 |  | Harmonious Disruption VI Rk. II |
| 128 | 74184 |  | Precise Disruption VI Beza |
| 128 | 74182 | yes | Harmonious Disruption VI Rk. III |
| 128 | 74185 |  | Precise Disruption VI Caza |
| 129 | 74192 |  | Bloodletting Pact |
| 129 | 74195 |  | Bloodletting Fulmination VI Azia |
| 129 | 74193 |  | Bloodletting Pact Rk. II |
| 129 | 74196 |  | Bloodletting Fulmination VI Beza |
| 129 | 74194 | yes | Bloodletting Pact Rk. III |
| 129 | 74197 |  | Bloodletting Fulmination VI Caza |

### Shaman (`shm`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74386 |  | Diametric Roar |
| 127 | 74400 |  | Responsive Spirit V |
| 127 | 74403 |  | Spiritual Restitution V Azia |
| 127 | 74401 |  | Responsive Spirit V Rk. II |
| 127 | 74404 |  | Spiritual Restitution V Beza |
| 127 | 74402 | yes | Responsive Spirit V Rk. III |
| 127 | 74405 |  | Spiritual Restitution V Caza |
| 128 | 74383 |  | Spiritual Surge V |
| 128 | 74384 |  | Spiritual Surge V Rk. II |
| 128 | 74385 | yes | Spiritual Surge V Rk. III |
| 129 | 74399 |  | Pustim's Pandemic |
| 130 | 74406 |  | Chaotic Venom VI |
| 130 | 74409 |  | Tserik's Bite Chance |
| 130 | 74410 |  | Tserik's Spear of Venom Chance |
| 130 | 74407 |  | Chaotic Venom VI Rk. II |
| 130 | 74409 |  | Tserik's Bite Chance |
| 130 | 74410 |  | Tserik's Spear of Venom Chance |
| 130 | 74408 | yes | Chaotic Venom VI Rk. III |
| 130 | 74409 |  | Tserik's Bite Chance |
| 130 | 74410 |  | Tserik's Spear of Venom Chance |

### Warrior (`war`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74004 |  | Diametric Shield |
| 127 | 74017 |  | Enigmatic Expanse |
| 127 | 74020 |  | Enigmatic Expanse Effect |
| 127 | 74018 |  | Enigmatic Expanse Rk. II |
| 127 | 74021 |  | Enigmatic Expanse Effect II |
| 127 | 74019 | yes | Enigmatic Expanse Rk. III |
| 127 | 74022 |  | Enigmatic Expanse Effect III |
| 128 | 74026 |  | Enigmatic Precision |
| 128 | 74029 |  | Enigmatic Precision Effect |
| 128 | 74027 |  | Enigmatic Precision Rk. II |
| 128 | 74030 |  | Enigmatic Precision Effect II |
| 128 | 74028 | yes | Enigmatic Precision Rk. III |
| 128 | 74031 |  | Enigmatic Precision Effect III |
| 130 | 74000 |  | Shield Topple IX |
| 130 | 74003 |  | Bracing Stance IX |
| 130 | 74001 |  | Shield Topple IX Rk. II |
| 130 | 74003 |  | Bracing Stance IX |
| 130 | 74002 | yes | Shield Topple IX Rk. III |
| 130 | 74003 |  | Bracing Stance IX |

### Wizard (`wiz`)

| Level | Spell id | Rk. III | Name |
|---:|---:|---|---|
| 126 | 74460 |  | Diametric Fire |
| 126 | 74519 |  | Lightning Strike |
| 127 | 74467 |  | Frostbound Pact |
| 127 | 74470 |  | Frostbound Fulmination VI Azia |
| 127 | 74468 |  | Frostbound Pact Rk. II |
| 127 | 74471 |  | Frostbound Fulmination VI Beza |
| 127 | 74469 | yes | Frostbound Pact Rk. III |
| 127 | 74472 |  | Frostbound Fulmination VI Caza |
| 128 | 74450 |  | Mana Vortex Effect IX |
| 128 | 74447 |  | Mana Vortex IX |
| 128 | 74450 |  | Mana Vortex Effect IX |
| 128 | 74448 |  | Mana Vortex IX Rk. II |
| 128 | 74450 |  | Mana Vortex Effect IX |
| 128 | 74449 | yes | Mana Vortex IX Rk. III |
| 128 | 74450 |  | Mana Vortex Effect IX |
| 130 | 74451 |  | Bucolic Gambit VII |
| 130 | 74454 |  | Bucolic Refreshment VII Azia |
| 130 | 74457 |  | Bucolic Reflection VII Azia |
| 130 | 74452 |  | Bucolic Gambit VII Rk. II |
| 130 | 74455 |  | Bucolic Refreshment VII Beza |
| 130 | 74458 |  | Bucolic Reflection VII Beza |
| 130 | 74453 | yes | Bucolic Gambit VII Rk. III |
| 130 | 74456 |  | Bucolic Refreshment VII Caza |
| 130 | 74459 |  | Bucolic Reflection VII Caza |
