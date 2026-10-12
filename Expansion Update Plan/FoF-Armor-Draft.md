# Favors of Fortune armor id, name, and stat draft

Captured **2026-10-11** from the logged-in EQ Resource armor matrices. Item stats were added **2026-10-12** from the logged-in item pages. This file is a beta snapshot to diff at launch. It is not loaded by EQ Gear Management.

Sources:

- [Group Armor](https://fof.eqresource.com/grouparmor.php)
- [Raid Armor](https://fof.eqresource.com/raidarmor.php)
- Item pages `https://items.eqresource.com/items.php?id={item_id}` (beta stats are hidden unless logged in)

Names and stats come from those item pages. Machine-readable copy, including the full `stats` object on every item: [FoF-Armor-Draft.json](FoF-Armor-Draft.json).

## Result

560 items. Every name contains its tier phrase. No placeholder names (`//GT1`, `//RT1`) appear on these two pages.

| Proposed code | EQR tier | Phrase | Count | Tradeskill tag | ID range |
|---|---|---|---:|---|---|
| `FOF-G1` | Group Tier 1 | Sworn Devotion | 112 | no | `178001`–`178112` |
| `FOF-G2` | Group Tier 2 | The Unraveling Mind | 112 | no | `178201`–`178312` |
| `FOF-G3` | Group Tier 3 | Mirrored Coins | 112 | yes | `178401`–`178512` |
| `FOF-R1` | Raid Tier 1 | Veiled Whispers | 112 | no | `178601`–`178712` |
| `FOF-R2` | Raid Tier 2 | Gilded Thorns | 112 | yes | `178801`–`178912` |

Proposed codes are candidates for a later `gear_tiers.py` change. They are not implemented.

## Reverify at launch

- Open the same two pages and diff [FoF-Armor-Draft.json](FoF-Armor-Draft.json) on `item_id`, `name`, and `stats`.
- Confirm the Tradeskill tag is still only on Mirrored Coins and Gilded Thorns.
- Confirm `the Unraveling Mind` still does not match Shattering of Ro `Unraveling Order`.
- Recheck the 20 hand items spelled **Guantlets** (Ranger, Rogue, Shaman, Berserker, every tier). That is the EQ Resource spelling in this snapshot.
- Confirm required level is still 130, purity is still 50 on group tiers and 75 on raid tiers, and the aug slots below have not changed.

## Piece words

The tier keyword is the phrase after `of`. The word before that is the slot piece and varies by class.

| Slot | Piece words in this snapshot |
|---|---|
| Wrist | Bracer, Wristguard |
| Hands | Gauntlets, Gloves, Guantlets |
| Feet | Boots, Sandals |
| Head | Cap, Coif, Cowl, Helm |
| Arms | Armwraps, Sleeves, Vambraces |
| Legs | Greaves, Leggings, Pants |
| Chest | Breastplate, Coat, Robe, Tunic |

## Item stats

Every item is required level **130**, Type 21 (Armor Ornamentation), and has a power source. Each page lists AC, HP, endurance, purity, seven attributes (base, plus heroic when the page shows a purple bonus), six resists, and focus effects. Mana is present on 420 of the 560 items. The item page spells the aug family **Energeiac**.

`stats.class` uses the item page wording. That is **Shadow Knight** and **Magician**. The catalog `class` field stays **Shadowknight** and **Mage**, matching the armor matrix.

| Code | Purity | Aug slots | Wrist flags | Other slots |
|---|---:|---|---|---|
| `FOF-G1` | 50 | Type 5, Type 7, Type 13 (Energeiac: Group) | Magic, No Trade | Magic, Lore, No Trade |
| `FOF-G2` | 50 | Type 5, Type 7, Type 13 (Energeiac: Group) | Magic, No Trade, Prestige | Magic, Lore, No Trade, Prestige |
| `FOF-G3` | 50 | Type 5, Type 7, Type 13 (Energeiac: Group) | Magic, No Trade, Prestige | Magic, Lore, No Trade, Prestige |
| `FOF-R1` | 75 | Type 5, Type 8, Type 14 (Energeiac: Raid) | Magic, No Trade, Prestige | Magic, Lore, No Trade, Prestige |
| `FOF-R2` | 75 | Type 5, Type 8, Type 14 (Energeiac: Raid) | Magic, No Trade, Prestige | Magic, Lore, No Trade, Prestige |

AC and HP in this snapshot, lowest to highest across the 16 classes. Wrist is the low end of each tier and chest is the high end.

| Code | Wrist AC | Wrist HP | Chest AC | Chest HP |
|---|---|---|---|---|
| `FOF-G1` | 413–751 | 15776–17437 | 853–1551 | 17077–18875 |
| `FOF-G2` | 422–768 | 16283–17997 | 872–1586 | 17626–19481 |
| `FOF-G3` | 430–782 | 17509–19352 | 889–1615 | 18953–20948 |
| `FOF-R1` | 549–997 | 21711–23996 | 1133–2059 | 23501–25975 |
| `FOF-R2` | 559–1016 | 23342–25799 | 1154–2098 | 25267–27926 |

Every item has HP Regen, Heal Amount, and Spell Damage. Other focus lines depend on class and slot: Attack, Mana Regen, Clairvoyance, End Regen, Kick, Bash, Backstab, Flying Kick, Tiger Claw, and Frenzy.

## Catalog

### FOF-G1 — Sworn Devotion

| Class | Set | Slot | Item id | Name |
|---|---|---|---:|---|
| Warrior | Legionnaire | Wrist | 178001 | Legionnaire Bracer of Sworn Devotion |
| Warrior | Legionnaire | Hands | 178002 | Legionnaire Gauntlets of Sworn Devotion |
| Warrior | Legionnaire | Feet | 178003 | Legionnaire Boots of Sworn Devotion |
| Warrior | Legionnaire | Head | 178004 | Legionnaire Helm of Sworn Devotion |
| Warrior | Legionnaire | Arms | 178005 | Legionnaire Vambraces of Sworn Devotion |
| Warrior | Legionnaire | Legs | 178006 | Legionnaire Greaves of Sworn Devotion |
| Warrior | Legionnaire | Chest | 178007 | Legionnaire Breastplate of Sworn Devotion |
| Cleric | Illuminator | Wrist | 178008 | Illuminator Bracer of Sworn Devotion |
| Cleric | Illuminator | Hands | 178009 | Illuminator Gauntlets of Sworn Devotion |
| Cleric | Illuminator | Feet | 178010 | Illuminator Boots of Sworn Devotion |
| Cleric | Illuminator | Head | 178011 | Illuminator Helm of Sworn Devotion |
| Cleric | Illuminator | Arms | 178012 | Illuminator Vambraces of Sworn Devotion |
| Cleric | Illuminator | Legs | 178013 | Illuminator Greaves of Sworn Devotion |
| Cleric | Illuminator | Chest | 178014 | Illuminator Breastplate of Sworn Devotion |
| Paladin | Exarch | Wrist | 178015 | Exarch Bracer of Sworn Devotion |
| Paladin | Exarch | Hands | 178016 | Exarch Gauntlets of Sworn Devotion |
| Paladin | Exarch | Feet | 178017 | Exarch Boots of Sworn Devotion |
| Paladin | Exarch | Head | 178018 | Exarch Helm of Sworn Devotion |
| Paladin | Exarch | Arms | 178019 | Exarch Vambraces of Sworn Devotion |
| Paladin | Exarch | Legs | 178020 | Exarch Greaves of Sworn Devotion |
| Paladin | Exarch | Chest | 178021 | Exarch Breastplate of Sworn Devotion |
| Ranger | Natureward | Wrist | 178022 | Natureward Wristguard of Sworn Devotion |
| Ranger | Natureward | Hands | 178023 | Natureward Guantlets of Sworn Devotion |
| Ranger | Natureward | Feet | 178024 | Natureward Boots of Sworn Devotion |
| Ranger | Natureward | Head | 178025 | Natureward Coif of Sworn Devotion |
| Ranger | Natureward | Arms | 178026 | Natureward Sleeves of Sworn Devotion |
| Ranger | Natureward | Legs | 178027 | Natureward Leggings of Sworn Devotion |
| Ranger | Natureward | Chest | 178028 | Natureward Coat of Sworn Devotion |
| Shadowknight | Soulrender | Wrist | 178029 | Soulrender Bracer of Sworn Devotion |
| Shadowknight | Soulrender | Hands | 178030 | Soulrender Gauntlets of Sworn Devotion |
| Shadowknight | Soulrender | Feet | 178031 | Soulrender Boots of Sworn Devotion |
| Shadowknight | Soulrender | Head | 178032 | Soulrender Helm of Sworn Devotion |
| Shadowknight | Soulrender | Arms | 178033 | Soulrender Vambraces of Sworn Devotion |
| Shadowknight | Soulrender | Legs | 178034 | Soulrender Greaves of Sworn Devotion |
| Shadowknight | Soulrender | Chest | 178035 | Soulrender Breastplate of Sworn Devotion |
| Druid | Lifewalker | Wrist | 178036 | Lifewalker Wristguard of Sworn Devotion |
| Druid | Lifewalker | Hands | 178037 | Lifewalker Gloves of Sworn Devotion |
| Druid | Lifewalker | Feet | 178038 | Lifewalker Boots of Sworn Devotion |
| Druid | Lifewalker | Head | 178039 | Lifewalker Cowl of Sworn Devotion |
| Druid | Lifewalker | Arms | 178040 | Lifewalker Armwraps of Sworn Devotion |
| Druid | Lifewalker | Legs | 178041 | Lifewalker Leggings of Sworn Devotion |
| Druid | Lifewalker | Chest | 178042 | Lifewalker Tunic of Sworn Devotion |
| Monk | Soulforge | Wrist | 178043 | Soulforge Wristguard of Sworn Devotion |
| Monk | Soulforge | Hands | 178044 | Soulforge Gloves of Sworn Devotion |
| Monk | Soulforge | Feet | 178045 | Soulforge Boots of Sworn Devotion |
| Monk | Soulforge | Head | 178046 | Soulforge Cowl of Sworn Devotion |
| Monk | Soulforge | Arms | 178047 | Soulforge Armwraps of Sworn Devotion |
| Monk | Soulforge | Legs | 178048 | Soulforge Leggings of Sworn Devotion |
| Monk | Soulforge | Chest | 178049 | Soulforge Tunic of Sworn Devotion |
| Bard | Loremaster | Wrist | 178050 | Loremaster Bracer of Sworn Devotion |
| Bard | Loremaster | Hands | 178051 | Loremaster Gauntlets of Sworn Devotion |
| Bard | Loremaster | Feet | 178052 | Loremaster Boots of Sworn Devotion |
| Bard | Loremaster | Head | 178053 | Loremaster Helm of Sworn Devotion |
| Bard | Loremaster | Arms | 178054 | Loremaster Vambraces of Sworn Devotion |
| Bard | Loremaster | Legs | 178055 | Loremaster Greaves of Sworn Devotion |
| Bard | Loremaster | Chest | 178056 | Loremaster Breastplate of Sworn Devotion |
| Rogue | Shadowscale | Wrist | 178057 | Shadowscale Wristguard of Sworn Devotion |
| Rogue | Shadowscale | Hands | 178058 | Shadowscale Guantlets of Sworn Devotion |
| Rogue | Shadowscale | Feet | 178059 | Shadowscale Boots of Sworn Devotion |
| Rogue | Shadowscale | Head | 178060 | Shadowscale Coif of Sworn Devotion |
| Rogue | Shadowscale | Arms | 178061 | Shadowscale Sleeves of Sworn Devotion |
| Rogue | Shadowscale | Legs | 178062 | Shadowscale Leggings of Sworn Devotion |
| Rogue | Shadowscale | Chest | 178063 | Shadowscale Coat of Sworn Devotion |
| Shaman | Spiritwalker | Wrist | 178064 | Spiritwalker Wristguard of Sworn Devotion |
| Shaman | Spiritwalker | Hands | 178065 | Spiritwalker Guantlets of Sworn Devotion |
| Shaman | Spiritwalker | Feet | 178066 | Spiritwalker Boots of Sworn Devotion |
| Shaman | Spiritwalker | Head | 178067 | Spiritwalker Coif of Sworn Devotion |
| Shaman | Spiritwalker | Arms | 178068 | Spiritwalker Sleeves of Sworn Devotion |
| Shaman | Spiritwalker | Legs | 178069 | Spiritwalker Leggings of Sworn Devotion |
| Shaman | Spiritwalker | Chest | 178070 | Spiritwalker Coat of Sworn Devotion |
| Necromancer | Soulslayer | Wrist | 178071 | Soulslayer Wristguard of Sworn Devotion |
| Necromancer | Soulslayer | Hands | 178072 | Soulslayer Gloves of Sworn Devotion |
| Necromancer | Soulslayer | Feet | 178073 | Soulslayer Sandals of Sworn Devotion |
| Necromancer | Soulslayer | Head | 178074 | Soulslayer Cap of Sworn Devotion |
| Necromancer | Soulslayer | Arms | 178075 | Soulslayer Sleeves of Sworn Devotion |
| Necromancer | Soulslayer | Legs | 178076 | Soulslayer Pants of Sworn Devotion |
| Necromancer | Soulslayer | Chest | 178077 | Soulslayer Robe of Sworn Devotion |
| Wizard | Frostfire | Wrist | 178078 | Frostfire Wristguard of Sworn Devotion |
| Wizard | Frostfire | Hands | 178079 | Frostfire Gloves of Sworn Devotion |
| Wizard | Frostfire | Feet | 178080 | Frostfire Sandals of Sworn Devotion |
| Wizard | Frostfire | Head | 178081 | Frostfire Cap of Sworn Devotion |
| Wizard | Frostfire | Arms | 178082 | Frostfire Sleeves of Sworn Devotion |
| Wizard | Frostfire | Legs | 178083 | Frostfire Pants of Sworn Devotion |
| Wizard | Frostfire | Chest | 178084 | Frostfire Robe of Sworn Devotion |
| Mage | Flameweaver | Wrist | 178085 | Flameweaver Wristguard of Sworn Devotion |
| Mage | Flameweaver | Hands | 178086 | Flameweaver Gloves of Sworn Devotion |
| Mage | Flameweaver | Feet | 178087 | Flameweaver Sandals of Sworn Devotion |
| Mage | Flameweaver | Head | 178088 | Flameweaver Cap of Sworn Devotion |
| Mage | Flameweaver | Arms | 178089 | Flameweaver Sleeves of Sworn Devotion |
| Mage | Flameweaver | Legs | 178090 | Flameweaver Pants of Sworn Devotion |
| Mage | Flameweaver | Chest | 178091 | Flameweaver Robe of Sworn Devotion |
| Enchanter | Mindlock | Wrist | 178092 | Mindlock Wristguard of Sworn Devotion |
| Enchanter | Mindlock | Hands | 178093 | Mindlock Gloves of Sworn Devotion |
| Enchanter | Mindlock | Feet | 178094 | Mindlock Sandals of Sworn Devotion |
| Enchanter | Mindlock | Head | 178095 | Mindlock Cap of Sworn Devotion |
| Enchanter | Mindlock | Arms | 178096 | Mindlock Sleeves of Sworn Devotion |
| Enchanter | Mindlock | Legs | 178097 | Mindlock Pants of Sworn Devotion |
| Enchanter | Mindlock | Chest | 178098 | Mindlock Robe of Sworn Devotion |
| Beastlord | Dragonbrood | Wrist | 178099 | Dragonbrood Wristguard of Sworn Devotion |
| Beastlord | Dragonbrood | Hands | 178100 | Dragonbrood Gloves of Sworn Devotion |
| Beastlord | Dragonbrood | Feet | 178101 | Dragonbrood Boots of Sworn Devotion |
| Beastlord | Dragonbrood | Head | 178102 | Dragonbrood Cowl of Sworn Devotion |
| Beastlord | Dragonbrood | Arms | 178103 | Dragonbrood Armwraps of Sworn Devotion |
| Beastlord | Dragonbrood | Legs | 178104 | Dragonbrood Leggings of Sworn Devotion |
| Beastlord | Dragonbrood | Chest | 178105 | Dragonbrood Tunic of Sworn Devotion |
| Berserker | Warmonger | Wrist | 178106 | Warmonger Wristguard of Sworn Devotion |
| Berserker | Warmonger | Hands | 178107 | Warmonger Guantlets of Sworn Devotion |
| Berserker | Warmonger | Feet | 178108 | Warmonger Boots of Sworn Devotion |
| Berserker | Warmonger | Head | 178109 | Warmonger Coif of Sworn Devotion |
| Berserker | Warmonger | Arms | 178110 | Warmonger Sleeves of Sworn Devotion |
| Berserker | Warmonger | Legs | 178111 | Warmonger Leggings of Sworn Devotion |
| Berserker | Warmonger | Chest | 178112 | Warmonger Coat of Sworn Devotion |

### FOF-G2 — The Unraveling Mind

| Class | Set | Slot | Item id | Name |
|---|---|---|---:|---|
| Warrior | Legionnaire | Wrist | 178201 | Legionnaire Bracer of the Unraveling Mind |
| Warrior | Legionnaire | Hands | 178202 | Legionnaire Gauntlets of the Unraveling Mind |
| Warrior | Legionnaire | Feet | 178203 | Legionnaire Boots of the Unraveling Mind |
| Warrior | Legionnaire | Head | 178204 | Legionnaire Helm of the Unraveling Mind |
| Warrior | Legionnaire | Arms | 178205 | Legionnaire Vambraces of the Unraveling Mind |
| Warrior | Legionnaire | Legs | 178206 | Legionnaire Greaves of the Unraveling Mind |
| Warrior | Legionnaire | Chest | 178207 | Legionnaire Breastplate of the Unraveling Mind |
| Cleric | Illuminator | Wrist | 178208 | Illuminator Bracer of the Unraveling Mind |
| Cleric | Illuminator | Hands | 178209 | Illuminator Gauntlets of the Unraveling Mind |
| Cleric | Illuminator | Feet | 178210 | Illuminator Boots of the Unraveling Mind |
| Cleric | Illuminator | Head | 178211 | Illuminator Helm of the Unraveling Mind |
| Cleric | Illuminator | Arms | 178212 | Illuminator Vambraces of the Unraveling Mind |
| Cleric | Illuminator | Legs | 178213 | Illuminator Greaves of the Unraveling Mind |
| Cleric | Illuminator | Chest | 178214 | Illuminator Breastplate of the Unraveling Mind |
| Paladin | Exarch | Wrist | 178215 | Exarch Bracer of the Unraveling Mind |
| Paladin | Exarch | Hands | 178216 | Exarch Gauntlets of the Unraveling Mind |
| Paladin | Exarch | Feet | 178217 | Exarch Boots of the Unraveling Mind |
| Paladin | Exarch | Head | 178218 | Exarch Helm of the Unraveling Mind |
| Paladin | Exarch | Arms | 178219 | Exarch Vambraces of the Unraveling Mind |
| Paladin | Exarch | Legs | 178220 | Exarch Greaves of the Unraveling Mind |
| Paladin | Exarch | Chest | 178221 | Exarch Breastplate of the Unraveling Mind |
| Ranger | Natureward | Wrist | 178222 | Natureward Wristguard of the Unraveling Mind |
| Ranger | Natureward | Hands | 178223 | Natureward Guantlets of the Unraveling Mind |
| Ranger | Natureward | Feet | 178224 | Natureward Boots of the Unraveling Mind |
| Ranger | Natureward | Head | 178225 | Natureward Coif of the Unraveling Mind |
| Ranger | Natureward | Arms | 178226 | Natureward Sleeves of the Unraveling Mind |
| Ranger | Natureward | Legs | 178227 | Natureward Leggings of the Unraveling Mind |
| Ranger | Natureward | Chest | 178228 | Natureward Coat of the Unraveling Mind |
| Shadowknight | Soulrender | Wrist | 178229 | Soulrender Bracer of the Unraveling Mind |
| Shadowknight | Soulrender | Hands | 178230 | Soulrender Gauntlets of the Unraveling Mind |
| Shadowknight | Soulrender | Feet | 178231 | Soulrender Boots of the Unraveling Mind |
| Shadowknight | Soulrender | Head | 178232 | Soulrender Helm of the Unraveling Mind |
| Shadowknight | Soulrender | Arms | 178233 | Soulrender Vambraces of the Unraveling Mind |
| Shadowknight | Soulrender | Legs | 178234 | Soulrender Greaves of the Unraveling Mind |
| Shadowknight | Soulrender | Chest | 178235 | Soulrender Breastplate of the Unraveling Mind |
| Druid | Lifewalker | Wrist | 178236 | Lifewalker Wristguard of the Unraveling Mind |
| Druid | Lifewalker | Hands | 178237 | Lifewalker Gloves of the Unraveling Mind |
| Druid | Lifewalker | Feet | 178238 | Lifewalker Boots of the Unraveling Mind |
| Druid | Lifewalker | Head | 178239 | Lifewalker Cowl of the Unraveling Mind |
| Druid | Lifewalker | Arms | 178240 | Lifewalker Armwraps of the Unraveling Mind |
| Druid | Lifewalker | Legs | 178241 | Lifewalker Leggings of the Unraveling Mind |
| Druid | Lifewalker | Chest | 178242 | Lifewalker Tunic of the Unraveling Mind |
| Monk | Soulforge | Wrist | 178243 | Soulforge Wristguard of the Unraveling Mind |
| Monk | Soulforge | Hands | 178244 | Soulforge Gloves of the Unraveling Mind |
| Monk | Soulforge | Feet | 178245 | Soulforge Boots of the Unraveling Mind |
| Monk | Soulforge | Head | 178246 | Soulforge Cowl of the Unraveling Mind |
| Monk | Soulforge | Arms | 178247 | Soulforge Armwraps of the Unraveling Mind |
| Monk | Soulforge | Legs | 178248 | Soulforge Leggings of the Unraveling Mind |
| Monk | Soulforge | Chest | 178249 | Soulforge Tunic of the Unraveling Mind |
| Bard | Loremaster | Wrist | 178250 | Loremaster Bracer of the Unraveling Mind |
| Bard | Loremaster | Hands | 178251 | Loremaster Gauntlets of the Unraveling Mind |
| Bard | Loremaster | Feet | 178252 | Loremaster Boots of the Unraveling Mind |
| Bard | Loremaster | Head | 178253 | Loremaster Helm of the Unraveling Mind |
| Bard | Loremaster | Arms | 178254 | Loremaster Vambraces of the Unraveling Mind |
| Bard | Loremaster | Legs | 178255 | Loremaster Greaves of the Unraveling Mind |
| Bard | Loremaster | Chest | 178256 | Loremaster Breastplate of the Unraveling Mind |
| Rogue | Shadowscale | Wrist | 178257 | Shadowscale Wristguard of the Unraveling Mind |
| Rogue | Shadowscale | Hands | 178258 | Shadowscale Guantlets of the Unraveling Mind |
| Rogue | Shadowscale | Feet | 178259 | Shadowscale Boots of the Unraveling Mind |
| Rogue | Shadowscale | Head | 178260 | Shadowscale Coif of the Unraveling Mind |
| Rogue | Shadowscale | Arms | 178261 | Shadowscale Sleeves of the Unraveling Mind |
| Rogue | Shadowscale | Legs | 178262 | Shadowscale Leggings of the Unraveling Mind |
| Rogue | Shadowscale | Chest | 178263 | Shadowscale Coat of the Unraveling Mind |
| Shaman | Spiritwalker | Wrist | 178264 | Spiritwalker Wristguard of the Unraveling Mind |
| Shaman | Spiritwalker | Hands | 178265 | Spiritwalker Guantlets of the Unraveling Mind |
| Shaman | Spiritwalker | Feet | 178266 | Spiritwalker Boots of the Unraveling Mind |
| Shaman | Spiritwalker | Head | 178267 | Spiritwalker Coif of the Unraveling Mind |
| Shaman | Spiritwalker | Arms | 178268 | Spiritwalker Sleeves of the Unraveling Mind |
| Shaman | Spiritwalker | Legs | 178269 | Spiritwalker Leggings of the Unraveling Mind |
| Shaman | Spiritwalker | Chest | 178270 | Spiritwalker Coat of the Unraveling Mind |
| Necromancer | Soulslayer | Wrist | 178271 | Soulslayer Wristguard of the Unraveling Mind |
| Necromancer | Soulslayer | Hands | 178272 | Soulslayer Gloves of the Unraveling Mind |
| Necromancer | Soulslayer | Feet | 178273 | Soulslayer Sandals of the Unraveling Mind |
| Necromancer | Soulslayer | Head | 178274 | Soulslayer Cap of the Unraveling Mind |
| Necromancer | Soulslayer | Arms | 178275 | Soulslayer Sleeves of the Unraveling Mind |
| Necromancer | Soulslayer | Legs | 178276 | Soulslayer Pants of the Unraveling Mind |
| Necromancer | Soulslayer | Chest | 178277 | Soulslayer Robe of the Unraveling Mind |
| Wizard | Frostfire | Wrist | 178278 | Frostfire Wristguard of the Unraveling Mind |
| Wizard | Frostfire | Hands | 178279 | Frostfire Gloves of the Unraveling Mind |
| Wizard | Frostfire | Feet | 178280 | Frostfire Sandals of the Unraveling Mind |
| Wizard | Frostfire | Head | 178281 | Frostfire Cap of the Unraveling Mind |
| Wizard | Frostfire | Arms | 178282 | Frostfire Sleeves of the Unraveling Mind |
| Wizard | Frostfire | Legs | 178283 | Frostfire Pants of the Unraveling Mind |
| Wizard | Frostfire | Chest | 178284 | Frostfire Robe of the Unraveling Mind |
| Mage | Flameweaver | Wrist | 178285 | Flameweaver Wristguard of the Unraveling Mind |
| Mage | Flameweaver | Hands | 178286 | Flameweaver Gloves of the Unraveling Mind |
| Mage | Flameweaver | Feet | 178287 | Flameweaver Sandals of the Unraveling Mind |
| Mage | Flameweaver | Head | 178288 | Flameweaver Cap of the Unraveling Mind |
| Mage | Flameweaver | Arms | 178289 | Flameweaver Sleeves of the Unraveling Mind |
| Mage | Flameweaver | Legs | 178290 | Flameweaver Pants of the Unraveling Mind |
| Mage | Flameweaver | Chest | 178291 | Flameweaver Robe of the Unraveling Mind |
| Enchanter | Mindlock | Wrist | 178292 | Mindlock Wristguard of the Unraveling Mind |
| Enchanter | Mindlock | Hands | 178293 | Mindlock Gloves of the Unraveling Mind |
| Enchanter | Mindlock | Feet | 178294 | Mindlock Sandals of the Unraveling Mind |
| Enchanter | Mindlock | Head | 178295 | Mindlock Cap of the Unraveling Mind |
| Enchanter | Mindlock | Arms | 178296 | Mindlock Sleeves of the Unraveling Mind |
| Enchanter | Mindlock | Legs | 178297 | Mindlock Pants of the Unraveling Mind |
| Enchanter | Mindlock | Chest | 178298 | Mindlock Robe of the Unraveling Mind |
| Beastlord | Dragonbrood | Wrist | 178299 | Dragonbrood Wristguard of the Unraveling Mind |
| Beastlord | Dragonbrood | Hands | 178300 | Dragonbrood Gloves of the Unraveling Mind |
| Beastlord | Dragonbrood | Feet | 178301 | Dragonbrood Boots of the Unraveling Mind |
| Beastlord | Dragonbrood | Head | 178302 | Dragonbrood Cowl of the Unraveling Mind |
| Beastlord | Dragonbrood | Arms | 178303 | Dragonbrood Armwraps of the Unraveling Mind |
| Beastlord | Dragonbrood | Legs | 178304 | Dragonbrood Leggings of the Unraveling Mind |
| Beastlord | Dragonbrood | Chest | 178305 | Dragonbrood Tunic of the Unraveling Mind |
| Berserker | Warmonger | Wrist | 178306 | Warmonger Wristguard of the Unraveling Mind |
| Berserker | Warmonger | Hands | 178307 | Warmonger Guantlets of the Unraveling Mind |
| Berserker | Warmonger | Feet | 178308 | Warmonger Boots of the Unraveling Mind |
| Berserker | Warmonger | Head | 178309 | Warmonger Coif of the Unraveling Mind |
| Berserker | Warmonger | Arms | 178310 | Warmonger Sleeves of the Unraveling Mind |
| Berserker | Warmonger | Legs | 178311 | Warmonger Leggings of the Unraveling Mind |
| Berserker | Warmonger | Chest | 178312 | Warmonger Coat of the Unraveling Mind |

### FOF-G3 — Mirrored Coins Tradeskill

| Class | Set | Slot | Item id | Name |
|---|---|---|---:|---|
| Warrior | Legionnaire | Wrist | 178401 | Legionnaire Bracer of Mirrored Coins |
| Warrior | Legionnaire | Hands | 178402 | Legionnaire Gauntlets of Mirrored Coins |
| Warrior | Legionnaire | Feet | 178403 | Legionnaire Boots of Mirrored Coins |
| Warrior | Legionnaire | Head | 178404 | Legionnaire Helm of Mirrored Coins |
| Warrior | Legionnaire | Arms | 178405 | Legionnaire Vambraces of Mirrored Coins |
| Warrior | Legionnaire | Legs | 178406 | Legionnaire Greaves of Mirrored Coins |
| Warrior | Legionnaire | Chest | 178407 | Legionnaire Breastplate of Mirrored Coins |
| Cleric | Illuminator | Wrist | 178408 | Illuminator Bracer of Mirrored Coins |
| Cleric | Illuminator | Hands | 178409 | Illuminator Gauntlets of Mirrored Coins |
| Cleric | Illuminator | Feet | 178410 | Illuminator Boots of Mirrored Coins |
| Cleric | Illuminator | Head | 178411 | Illuminator Helm of Mirrored Coins |
| Cleric | Illuminator | Arms | 178412 | Illuminator Vambraces of Mirrored Coins |
| Cleric | Illuminator | Legs | 178413 | Illuminator Greaves of Mirrored Coins |
| Cleric | Illuminator | Chest | 178414 | Illuminator Breastplate of Mirrored Coins |
| Paladin | Exarch | Wrist | 178415 | Exarch Bracer of Mirrored Coins |
| Paladin | Exarch | Hands | 178416 | Exarch Gauntlets of Mirrored Coins |
| Paladin | Exarch | Feet | 178417 | Exarch Boots of Mirrored Coins |
| Paladin | Exarch | Head | 178418 | Exarch Helm of Mirrored Coins |
| Paladin | Exarch | Arms | 178419 | Exarch Vambraces of Mirrored Coins |
| Paladin | Exarch | Legs | 178420 | Exarch Greaves of Mirrored Coins |
| Paladin | Exarch | Chest | 178421 | Exarch Breastplate of Mirrored Coins |
| Ranger | Natureward | Wrist | 178422 | Natureward Wristguard of Mirrored Coins |
| Ranger | Natureward | Hands | 178423 | Natureward Guantlets of Mirrored Coins |
| Ranger | Natureward | Feet | 178424 | Natureward Boots of Mirrored Coins |
| Ranger | Natureward | Head | 178425 | Natureward Coif of Mirrored Coins |
| Ranger | Natureward | Arms | 178426 | Natureward Sleeves of Mirrored Coins |
| Ranger | Natureward | Legs | 178427 | Natureward Leggings of Mirrored Coins |
| Ranger | Natureward | Chest | 178428 | Natureward Coat of Mirrored Coins |
| Shadowknight | Soulrender | Wrist | 178429 | Soulrender Bracer of Mirrored Coins |
| Shadowknight | Soulrender | Hands | 178430 | Soulrender Gauntlets of Mirrored Coins |
| Shadowknight | Soulrender | Feet | 178431 | Soulrender Boots of Mirrored Coins |
| Shadowknight | Soulrender | Head | 178432 | Soulrender Helm of Mirrored Coins |
| Shadowknight | Soulrender | Arms | 178433 | Soulrender Vambraces of Mirrored Coins |
| Shadowknight | Soulrender | Legs | 178434 | Soulrender Greaves of Mirrored Coins |
| Shadowknight | Soulrender | Chest | 178435 | Soulrender Breastplate of Mirrored Coins |
| Druid | Lifewalker | Wrist | 178436 | Lifewalker Wristguard of Mirrored Coins |
| Druid | Lifewalker | Hands | 178437 | Lifewalker Gloves of Mirrored Coins |
| Druid | Lifewalker | Feet | 178438 | Lifewalker Boots of Mirrored Coins |
| Druid | Lifewalker | Head | 178439 | Lifewalker Cowl of Mirrored Coins |
| Druid | Lifewalker | Arms | 178440 | Lifewalker Armwraps of Mirrored Coins |
| Druid | Lifewalker | Legs | 178441 | Lifewalker Leggings of Mirrored Coins |
| Druid | Lifewalker | Chest | 178442 | Lifewalker Tunic of Mirrored Coins |
| Monk | Soulforge | Wrist | 178443 | Soulforge Wristguard of Mirrored Coins |
| Monk | Soulforge | Hands | 178444 | Soulforge Gloves of Mirrored Coins |
| Monk | Soulforge | Feet | 178445 | Soulforge Boots of Mirrored Coins |
| Monk | Soulforge | Head | 178446 | Soulforge Cowl of Mirrored Coins |
| Monk | Soulforge | Arms | 178447 | Soulforge Armwraps of Mirrored Coins |
| Monk | Soulforge | Legs | 178448 | Soulforge Leggings of Mirrored Coins |
| Monk | Soulforge | Chest | 178449 | Soulforge Tunic of Mirrored Coins |
| Bard | Loremaster | Wrist | 178450 | Loremaster Bracer of Mirrored Coins |
| Bard | Loremaster | Hands | 178451 | Loremaster Gauntlets of Mirrored Coins |
| Bard | Loremaster | Feet | 178452 | Loremaster Boots of Mirrored Coins |
| Bard | Loremaster | Head | 178453 | Loremaster Helm of Mirrored Coins |
| Bard | Loremaster | Arms | 178454 | Loremaster Vambraces of Mirrored Coins |
| Bard | Loremaster | Legs | 178455 | Loremaster Greaves of Mirrored Coins |
| Bard | Loremaster | Chest | 178456 | Loremaster Breastplate of Mirrored Coins |
| Rogue | Shadowscale | Wrist | 178457 | Shadowscale Wristguard of Mirrored Coins |
| Rogue | Shadowscale | Hands | 178458 | Shadowscale Guantlets of Mirrored Coins |
| Rogue | Shadowscale | Feet | 178459 | Shadowscale Boots of Mirrored Coins |
| Rogue | Shadowscale | Head | 178460 | Shadowscale Coif of Mirrored Coins |
| Rogue | Shadowscale | Arms | 178461 | Shadowscale Sleeves of Mirrored Coins |
| Rogue | Shadowscale | Legs | 178462 | Shadowscale Leggings of Mirrored Coins |
| Rogue | Shadowscale | Chest | 178463 | Shadowscale Coat of Mirrored Coins |
| Shaman | Spiritwalker | Wrist | 178464 | Spiritwalker Wristguard of Mirrored Coins |
| Shaman | Spiritwalker | Hands | 178465 | Spiritwalker Guantlets of Mirrored Coins |
| Shaman | Spiritwalker | Feet | 178466 | Spiritwalker Boots of Mirrored Coins |
| Shaman | Spiritwalker | Head | 178467 | Spiritwalker Coif of Mirrored Coins |
| Shaman | Spiritwalker | Arms | 178468 | Spiritwalker Sleeves of Mirrored Coins |
| Shaman | Spiritwalker | Legs | 178469 | Spiritwalker Leggings of Mirrored Coins |
| Shaman | Spiritwalker | Chest | 178470 | Spiritwalker Coat of Mirrored Coins |
| Necromancer | Soulslayer | Wrist | 178471 | Soulslayer Wristguard of Mirrored Coins |
| Necromancer | Soulslayer | Hands | 178472 | Soulslayer Gloves of Mirrored Coins |
| Necromancer | Soulslayer | Feet | 178473 | Soulslayer Sandals of Mirrored Coins |
| Necromancer | Soulslayer | Head | 178474 | Soulslayer Cap of Mirrored Coins |
| Necromancer | Soulslayer | Arms | 178475 | Soulslayer Sleeves of Mirrored Coins |
| Necromancer | Soulslayer | Legs | 178476 | Soulslayer Pants of Mirrored Coins |
| Necromancer | Soulslayer | Chest | 178477 | Soulslayer Robe of Mirrored Coins |
| Wizard | Frostfire | Wrist | 178478 | Frostfire Wristguard of Mirrored Coins |
| Wizard | Frostfire | Hands | 178479 | Frostfire Gloves of Mirrored Coins |
| Wizard | Frostfire | Feet | 178480 | Frostfire Sandals of Mirrored Coins |
| Wizard | Frostfire | Head | 178481 | Frostfire Cap of Mirrored Coins |
| Wizard | Frostfire | Arms | 178482 | Frostfire Sleeves of Mirrored Coins |
| Wizard | Frostfire | Legs | 178483 | Frostfire Pants of Mirrored Coins |
| Wizard | Frostfire | Chest | 178484 | Frostfire Robe of Mirrored Coins |
| Mage | Flameweaver | Wrist | 178485 | Flameweaver Wristguard of Mirrored Coins |
| Mage | Flameweaver | Hands | 178486 | Flameweaver Gloves of Mirrored Coins |
| Mage | Flameweaver | Feet | 178487 | Flameweaver Sandals of Mirrored Coins |
| Mage | Flameweaver | Head | 178488 | Flameweaver Cap of Mirrored Coins |
| Mage | Flameweaver | Arms | 178489 | Flameweaver Sleeves of Mirrored Coins |
| Mage | Flameweaver | Legs | 178490 | Flameweaver Pants of Mirrored Coins |
| Mage | Flameweaver | Chest | 178491 | Flameweaver Robe of Mirrored Coins |
| Enchanter | Mindlock | Wrist | 178492 | Mindlock Wristguard of Mirrored Coins |
| Enchanter | Mindlock | Hands | 178493 | Mindlock Gloves of Mirrored Coins |
| Enchanter | Mindlock | Feet | 178494 | Mindlock Sandals of Mirrored Coins |
| Enchanter | Mindlock | Head | 178495 | Mindlock Cap of Mirrored Coins |
| Enchanter | Mindlock | Arms | 178496 | Mindlock Sleeves of Mirrored Coins |
| Enchanter | Mindlock | Legs | 178497 | Mindlock Pants of Mirrored Coins |
| Enchanter | Mindlock | Chest | 178498 | Mindlock Robe of Mirrored Coins |
| Beastlord | Dragonbrood | Wrist | 178499 | Dragonbrood Wristguard of Mirrored Coins |
| Beastlord | Dragonbrood | Hands | 178500 | Dragonbrood Gloves of Mirrored Coins |
| Beastlord | Dragonbrood | Feet | 178501 | Dragonbrood Boots of Mirrored Coins |
| Beastlord | Dragonbrood | Head | 178502 | Dragonbrood Cowl of Mirrored Coins |
| Beastlord | Dragonbrood | Arms | 178503 | Dragonbrood Armwraps of Mirrored Coins |
| Beastlord | Dragonbrood | Legs | 178504 | Dragonbrood Leggings of Mirrored Coins |
| Beastlord | Dragonbrood | Chest | 178505 | Dragonbrood Tunic of Mirrored Coins |
| Berserker | Warmonger | Wrist | 178506 | Warmonger Wristguard of Mirrored Coins |
| Berserker | Warmonger | Hands | 178507 | Warmonger Guantlets of Mirrored Coins |
| Berserker | Warmonger | Feet | 178508 | Warmonger Boots of Mirrored Coins |
| Berserker | Warmonger | Head | 178509 | Warmonger Coif of Mirrored Coins |
| Berserker | Warmonger | Arms | 178510 | Warmonger Sleeves of Mirrored Coins |
| Berserker | Warmonger | Legs | 178511 | Warmonger Leggings of Mirrored Coins |
| Berserker | Warmonger | Chest | 178512 | Warmonger Coat of Mirrored Coins |

### FOF-R1 — Veiled Whispers

| Class | Set | Slot | Item id | Name |
|---|---|---|---:|---|
| Warrior | Legionnaire | Wrist | 178601 | Legionnaire Bracer of Veiled Whispers |
| Warrior | Legionnaire | Hands | 178602 | Legionnaire Gauntlets of Veiled Whispers |
| Warrior | Legionnaire | Feet | 178603 | Legionnaire Boots of Veiled Whispers |
| Warrior | Legionnaire | Head | 178604 | Legionnaire Helm of Veiled Whispers |
| Warrior | Legionnaire | Arms | 178605 | Legionnaire Vambraces of Veiled Whispers |
| Warrior | Legionnaire | Legs | 178606 | Legionnaire Greaves of Veiled Whispers |
| Warrior | Legionnaire | Chest | 178607 | Legionnaire Breastplate of Veiled Whispers |
| Cleric | Illuminator | Wrist | 178608 | Illuminator Bracer of Veiled Whispers |
| Cleric | Illuminator | Hands | 178609 | Illuminator Gauntlets of Veiled Whispers |
| Cleric | Illuminator | Feet | 178610 | Illuminator Boots of Veiled Whispers |
| Cleric | Illuminator | Head | 178611 | Illuminator Helm of Veiled Whispers |
| Cleric | Illuminator | Arms | 178612 | Illuminator Vambraces of Veiled Whispers |
| Cleric | Illuminator | Legs | 178613 | Illuminator Greaves of Veiled Whispers |
| Cleric | Illuminator | Chest | 178614 | Illuminator Breastplate of Veiled Whispers |
| Paladin | Exarch | Wrist | 178615 | Exarch Bracer of Veiled Whispers |
| Paladin | Exarch | Hands | 178616 | Exarch Gauntlets of Veiled Whispers |
| Paladin | Exarch | Feet | 178617 | Exarch Boots of Veiled Whispers |
| Paladin | Exarch | Head | 178618 | Exarch Helm of Veiled Whispers |
| Paladin | Exarch | Arms | 178619 | Exarch Vambraces of Veiled Whispers |
| Paladin | Exarch | Legs | 178620 | Exarch Greaves of Veiled Whispers |
| Paladin | Exarch | Chest | 178621 | Exarch Breastplate of Veiled Whispers |
| Ranger | Natureward | Wrist | 178622 | Natureward Wristguard of Veiled Whispers |
| Ranger | Natureward | Hands | 178623 | Natureward Guantlets of Veiled Whispers |
| Ranger | Natureward | Feet | 178624 | Natureward Boots of Veiled Whispers |
| Ranger | Natureward | Head | 178625 | Natureward Coif of Veiled Whispers |
| Ranger | Natureward | Arms | 178626 | Natureward Sleeves of Veiled Whispers |
| Ranger | Natureward | Legs | 178627 | Natureward Leggings of Veiled Whispers |
| Ranger | Natureward | Chest | 178628 | Natureward Coat of Veiled Whispers |
| Shadowknight | Soulrender | Wrist | 178629 | Soulrender Bracer of Veiled Whispers |
| Shadowknight | Soulrender | Hands | 178630 | Soulrender Gauntlets of Veiled Whispers |
| Shadowknight | Soulrender | Feet | 178631 | Soulrender Boots of Veiled Whispers |
| Shadowknight | Soulrender | Head | 178632 | Soulrender Helm of Veiled Whispers |
| Shadowknight | Soulrender | Arms | 178633 | Soulrender Vambraces of Veiled Whispers |
| Shadowknight | Soulrender | Legs | 178634 | Soulrender Greaves of Veiled Whispers |
| Shadowknight | Soulrender | Chest | 178635 | Soulrender Breastplate of Veiled Whispers |
| Druid | Lifewalker | Wrist | 178636 | Lifewalker Wristguard of Veiled Whispers |
| Druid | Lifewalker | Hands | 178637 | Lifewalker Gloves of Veiled Whispers |
| Druid | Lifewalker | Feet | 178638 | Lifewalker Boots of Veiled Whispers |
| Druid | Lifewalker | Head | 178639 | Lifewalker Cowl of Veiled Whispers |
| Druid | Lifewalker | Arms | 178640 | Lifewalker Armwraps of Veiled Whispers |
| Druid | Lifewalker | Legs | 178641 | Lifewalker Leggings of Veiled Whispers |
| Druid | Lifewalker | Chest | 178642 | Lifewalker Tunic of Veiled Whispers |
| Monk | Soulforge | Wrist | 178643 | Soulforge Wristguard of Veiled Whispers |
| Monk | Soulforge | Hands | 178644 | Soulforge Gloves of Veiled Whispers |
| Monk | Soulforge | Feet | 178645 | Soulforge Boots of Veiled Whispers |
| Monk | Soulforge | Head | 178646 | Soulforge Cowl of Veiled Whispers |
| Monk | Soulforge | Arms | 178647 | Soulforge Armwraps of Veiled Whispers |
| Monk | Soulforge | Legs | 178648 | Soulforge Leggings of Veiled Whispers |
| Monk | Soulforge | Chest | 178649 | Soulforge Tunic of Veiled Whispers |
| Bard | Loremaster | Wrist | 178650 | Loremaster Bracer of Veiled Whispers |
| Bard | Loremaster | Hands | 178651 | Loremaster Gauntlets of Veiled Whispers |
| Bard | Loremaster | Feet | 178652 | Loremaster Boots of Veiled Whispers |
| Bard | Loremaster | Head | 178653 | Loremaster Helm of Veiled Whispers |
| Bard | Loremaster | Arms | 178654 | Loremaster Vambraces of Veiled Whispers |
| Bard | Loremaster | Legs | 178655 | Loremaster Greaves of Veiled Whispers |
| Bard | Loremaster | Chest | 178656 | Loremaster Breastplate of Veiled Whispers |
| Rogue | Shadowscale | Wrist | 178657 | Shadowscale Wristguard of Veiled Whispers |
| Rogue | Shadowscale | Hands | 178658 | Shadowscale Guantlets of Veiled Whispers |
| Rogue | Shadowscale | Feet | 178659 | Shadowscale Boots of Veiled Whispers |
| Rogue | Shadowscale | Head | 178660 | Shadowscale Coif of Veiled Whispers |
| Rogue | Shadowscale | Arms | 178661 | Shadowscale Sleeves of Veiled Whispers |
| Rogue | Shadowscale | Legs | 178662 | Shadowscale Leggings of Veiled Whispers |
| Rogue | Shadowscale | Chest | 178663 | Shadowscale Coat of Veiled Whispers |
| Shaman | Spiritwalker | Wrist | 178664 | Spiritwalker Wristguard of Veiled Whispers |
| Shaman | Spiritwalker | Hands | 178665 | Spiritwalker Guantlets of Veiled Whispers |
| Shaman | Spiritwalker | Feet | 178666 | Spiritwalker Boots of Veiled Whispers |
| Shaman | Spiritwalker | Head | 178667 | Spiritwalker Coif of Veiled Whispers |
| Shaman | Spiritwalker | Arms | 178668 | Spiritwalker Sleeves of Veiled Whispers |
| Shaman | Spiritwalker | Legs | 178669 | Spiritwalker Leggings of Veiled Whispers |
| Shaman | Spiritwalker | Chest | 178670 | Spiritwalker Coat of Veiled Whispers |
| Necromancer | Soulslayer | Wrist | 178671 | Soulslayer Wristguard of Veiled Whispers |
| Necromancer | Soulslayer | Hands | 178672 | Soulslayer Gloves of Veiled Whispers |
| Necromancer | Soulslayer | Feet | 178673 | Soulslayer Sandals of Veiled Whispers |
| Necromancer | Soulslayer | Head | 178674 | Soulslayer Cap of Veiled Whispers |
| Necromancer | Soulslayer | Arms | 178675 | Soulslayer Sleeves of Veiled Whispers |
| Necromancer | Soulslayer | Legs | 178676 | Soulslayer Pants of Veiled Whispers |
| Necromancer | Soulslayer | Chest | 178677 | Soulslayer Robe of Veiled Whispers |
| Wizard | Frostfire | Wrist | 178678 | Frostfire Wristguard of Veiled Whispers |
| Wizard | Frostfire | Hands | 178679 | Frostfire Gloves of Veiled Whispers |
| Wizard | Frostfire | Feet | 178680 | Frostfire Sandals of Veiled Whispers |
| Wizard | Frostfire | Head | 178681 | Frostfire Cap of Veiled Whispers |
| Wizard | Frostfire | Arms | 178682 | Frostfire Sleeves of Veiled Whispers |
| Wizard | Frostfire | Legs | 178683 | Frostfire Pants of Veiled Whispers |
| Wizard | Frostfire | Chest | 178684 | Frostfire Robe of Veiled Whispers |
| Mage | Flameweaver | Wrist | 178685 | Flameweaver Wristguard of Veiled Whispers |
| Mage | Flameweaver | Hands | 178686 | Flameweaver Gloves of Veiled Whispers |
| Mage | Flameweaver | Feet | 178687 | Flameweaver Sandals of Veiled Whispers |
| Mage | Flameweaver | Head | 178688 | Flameweaver Cap of Veiled Whispers |
| Mage | Flameweaver | Arms | 178689 | Flameweaver Sleeves of Veiled Whispers |
| Mage | Flameweaver | Legs | 178690 | Flameweaver Pants of Veiled Whispers |
| Mage | Flameweaver | Chest | 178691 | Flameweaver Robe of Veiled Whispers |
| Enchanter | Mindlock | Wrist | 178692 | Mindlock Wristguard of Veiled Whispers |
| Enchanter | Mindlock | Hands | 178693 | Mindlock Gloves of Veiled Whispers |
| Enchanter | Mindlock | Feet | 178694 | Mindlock Sandals of Veiled Whispers |
| Enchanter | Mindlock | Head | 178695 | Mindlock Cap of Veiled Whispers |
| Enchanter | Mindlock | Arms | 178696 | Mindlock Sleeves of Veiled Whispers |
| Enchanter | Mindlock | Legs | 178697 | Mindlock Pants of Veiled Whispers |
| Enchanter | Mindlock | Chest | 178698 | Mindlock Robe of Veiled Whispers |
| Beastlord | Dragonbrood | Wrist | 178699 | Dragonbrood Wristguard of Veiled Whispers |
| Beastlord | Dragonbrood | Hands | 178700 | Dragonbrood Gloves of Veiled Whispers |
| Beastlord | Dragonbrood | Feet | 178701 | Dragonbrood Boots of Veiled Whispers |
| Beastlord | Dragonbrood | Head | 178702 | Dragonbrood Cowl of Veiled Whispers |
| Beastlord | Dragonbrood | Arms | 178703 | Dragonbrood Armwraps of Veiled Whispers |
| Beastlord | Dragonbrood | Legs | 178704 | Dragonbrood Leggings of Veiled Whispers |
| Beastlord | Dragonbrood | Chest | 178705 | Dragonbrood Tunic of Veiled Whispers |
| Berserker | Warmonger | Wrist | 178706 | Warmonger Wristguard of Veiled Whispers |
| Berserker | Warmonger | Hands | 178707 | Warmonger Guantlets of Veiled Whispers |
| Berserker | Warmonger | Feet | 178708 | Warmonger Boots of Veiled Whispers |
| Berserker | Warmonger | Head | 178709 | Warmonger Coif of Veiled Whispers |
| Berserker | Warmonger | Arms | 178710 | Warmonger Sleeves of Veiled Whispers |
| Berserker | Warmonger | Legs | 178711 | Warmonger Leggings of Veiled Whispers |
| Berserker | Warmonger | Chest | 178712 | Warmonger Coat of Veiled Whispers |

### FOF-R2 — Gilded Thorns Tradeskill

| Class | Set | Slot | Item id | Name |
|---|---|---|---:|---|
| Warrior | Legionnaire | Wrist | 178801 | Legionnaire Bracer of Gilded Thorns |
| Warrior | Legionnaire | Hands | 178802 | Legionnaire Gauntlets of Gilded Thorns |
| Warrior | Legionnaire | Feet | 178803 | Legionnaire Boots of Gilded Thorns |
| Warrior | Legionnaire | Head | 178804 | Legionnaire Helm of Gilded Thorns |
| Warrior | Legionnaire | Arms | 178805 | Legionnaire Vambraces of Gilded Thorns |
| Warrior | Legionnaire | Legs | 178806 | Legionnaire Greaves of Gilded Thorns |
| Warrior | Legionnaire | Chest | 178807 | Legionnaire Breastplate of Gilded Thorns |
| Cleric | Illuminator | Wrist | 178808 | Illuminator Bracer of Gilded Thorns |
| Cleric | Illuminator | Hands | 178809 | Illuminator Gauntlets of Gilded Thorns |
| Cleric | Illuminator | Feet | 178810 | Illuminator Boots of Gilded Thorns |
| Cleric | Illuminator | Head | 178811 | Illuminator Helm of Gilded Thorns |
| Cleric | Illuminator | Arms | 178812 | Illuminator Vambraces of Gilded Thorns |
| Cleric | Illuminator | Legs | 178813 | Illuminator Greaves of Gilded Thorns |
| Cleric | Illuminator | Chest | 178814 | Illuminator Breastplate of Gilded Thorns |
| Paladin | Exarch | Wrist | 178815 | Exarch Bracer of Gilded Thorns |
| Paladin | Exarch | Hands | 178816 | Exarch Gauntlets of Gilded Thorns |
| Paladin | Exarch | Feet | 178817 | Exarch Boots of Gilded Thorns |
| Paladin | Exarch | Head | 178818 | Exarch Helm of Gilded Thorns |
| Paladin | Exarch | Arms | 178819 | Exarch Vambraces of Gilded Thorns |
| Paladin | Exarch | Legs | 178820 | Exarch Greaves of Gilded Thorns |
| Paladin | Exarch | Chest | 178821 | Exarch Breastplate of Gilded Thorns |
| Ranger | Natureward | Wrist | 178822 | Natureward Wristguard of Gilded Thorns |
| Ranger | Natureward | Hands | 178823 | Natureward Guantlets of Gilded Thorns |
| Ranger | Natureward | Feet | 178824 | Natureward Boots of Gilded Thorns |
| Ranger | Natureward | Head | 178825 | Natureward Coif of Gilded Thorns |
| Ranger | Natureward | Arms | 178826 | Natureward Sleeves of Gilded Thorns |
| Ranger | Natureward | Legs | 178827 | Natureward Leggings of Gilded Thorns |
| Ranger | Natureward | Chest | 178828 | Natureward Coat of Gilded Thorns |
| Shadowknight | Soulrender | Wrist | 178829 | Soulrender Bracer of Gilded Thorns |
| Shadowknight | Soulrender | Hands | 178830 | Soulrender Gauntlets of Gilded Thorns |
| Shadowknight | Soulrender | Feet | 178831 | Soulrender Boots of Gilded Thorns |
| Shadowknight | Soulrender | Head | 178832 | Soulrender Helm of Gilded Thorns |
| Shadowknight | Soulrender | Arms | 178833 | Soulrender Vambraces of Gilded Thorns |
| Shadowknight | Soulrender | Legs | 178834 | Soulrender Greaves of Gilded Thorns |
| Shadowknight | Soulrender | Chest | 178835 | Soulrender Breastplate of Gilded Thorns |
| Druid | Lifewalker | Wrist | 178836 | Lifewalker Wristguard of Gilded Thorns |
| Druid | Lifewalker | Hands | 178837 | Lifewalker Gloves of Gilded Thorns |
| Druid | Lifewalker | Feet | 178838 | Lifewalker Boots of Gilded Thorns |
| Druid | Lifewalker | Head | 178839 | Lifewalker Cowl of Gilded Thorns |
| Druid | Lifewalker | Arms | 178840 | Lifewalker Armwraps of Gilded Thorns |
| Druid | Lifewalker | Legs | 178841 | Lifewalker Leggings of Gilded Thorns |
| Druid | Lifewalker | Chest | 178842 | Lifewalker Tunic of Gilded Thorns |
| Monk | Soulforge | Wrist | 178843 | Soulforge Wristguard of Gilded Thorns |
| Monk | Soulforge | Hands | 178844 | Soulforge Gloves of Gilded Thorns |
| Monk | Soulforge | Feet | 178845 | Soulforge Boots of Gilded Thorns |
| Monk | Soulforge | Head | 178846 | Soulforge Cowl of Gilded Thorns |
| Monk | Soulforge | Arms | 178847 | Soulforge Armwraps of Gilded Thorns |
| Monk | Soulforge | Legs | 178848 | Soulforge Leggings of Gilded Thorns |
| Monk | Soulforge | Chest | 178849 | Soulforge Tunic of Gilded Thorns |
| Bard | Loremaster | Wrist | 178850 | Loremaster Bracer of Gilded Thorns |
| Bard | Loremaster | Hands | 178851 | Loremaster Gauntlets of Gilded Thorns |
| Bard | Loremaster | Feet | 178852 | Loremaster Boots of Gilded Thorns |
| Bard | Loremaster | Head | 178853 | Loremaster Helm of Gilded Thorns |
| Bard | Loremaster | Arms | 178854 | Loremaster Vambraces of Gilded Thorns |
| Bard | Loremaster | Legs | 178855 | Loremaster Greaves of Gilded Thorns |
| Bard | Loremaster | Chest | 178856 | Loremaster Breastplate of Gilded Thorns |
| Rogue | Shadowscale | Wrist | 178857 | Shadowscale Wristguard of Gilded Thorns |
| Rogue | Shadowscale | Hands | 178858 | Shadowscale Guantlets of Gilded Thorns |
| Rogue | Shadowscale | Feet | 178859 | Shadowscale Boots of Gilded Thorns |
| Rogue | Shadowscale | Head | 178860 | Shadowscale Coif of Gilded Thorns |
| Rogue | Shadowscale | Arms | 178861 | Shadowscale Sleeves of Gilded Thorns |
| Rogue | Shadowscale | Legs | 178862 | Shadowscale Leggings of Gilded Thorns |
| Rogue | Shadowscale | Chest | 178863 | Shadowscale Coat of Gilded Thorns |
| Shaman | Spiritwalker | Wrist | 178864 | Spiritwalker Wristguard of Gilded Thorns |
| Shaman | Spiritwalker | Hands | 178865 | Spiritwalker Guantlets of Gilded Thorns |
| Shaman | Spiritwalker | Feet | 178866 | Spiritwalker Boots of Gilded Thorns |
| Shaman | Spiritwalker | Head | 178867 | Spiritwalker Coif of Gilded Thorns |
| Shaman | Spiritwalker | Arms | 178868 | Spiritwalker Sleeves of Gilded Thorns |
| Shaman | Spiritwalker | Legs | 178869 | Spiritwalker Leggings of Gilded Thorns |
| Shaman | Spiritwalker | Chest | 178870 | Spiritwalker Coat of Gilded Thorns |
| Necromancer | Soulslayer | Wrist | 178871 | Soulslayer Wristguard of Gilded Thorns |
| Necromancer | Soulslayer | Hands | 178872 | Soulslayer Gloves of Gilded Thorns |
| Necromancer | Soulslayer | Feet | 178873 | Soulslayer Sandals of Gilded Thorns |
| Necromancer | Soulslayer | Head | 178874 | Soulslayer Cap of Gilded Thorns |
| Necromancer | Soulslayer | Arms | 178875 | Soulslayer Sleeves of Gilded Thorns |
| Necromancer | Soulslayer | Legs | 178876 | Soulslayer Pants of Gilded Thorns |
| Necromancer | Soulslayer | Chest | 178877 | Soulslayer Robe of Gilded Thorns |
| Wizard | Frostfire | Wrist | 178878 | Frostfire Wristguard of Gilded Thorns |
| Wizard | Frostfire | Hands | 178879 | Frostfire Gloves of Gilded Thorns |
| Wizard | Frostfire | Feet | 178880 | Frostfire Sandals of Gilded Thorns |
| Wizard | Frostfire | Head | 178881 | Frostfire Cap of Gilded Thorns |
| Wizard | Frostfire | Arms | 178882 | Frostfire Sleeves of Gilded Thorns |
| Wizard | Frostfire | Legs | 178883 | Frostfire Pants of Gilded Thorns |
| Wizard | Frostfire | Chest | 178884 | Frostfire Robe of Gilded Thorns |
| Mage | Flameweaver | Wrist | 178885 | Flameweaver Wristguard of Gilded Thorns |
| Mage | Flameweaver | Hands | 178886 | Flameweaver Gloves of Gilded Thorns |
| Mage | Flameweaver | Feet | 178887 | Flameweaver Sandals of Gilded Thorns |
| Mage | Flameweaver | Head | 178888 | Flameweaver Cap of Gilded Thorns |
| Mage | Flameweaver | Arms | 178889 | Flameweaver Sleeves of Gilded Thorns |
| Mage | Flameweaver | Legs | 178890 | Flameweaver Pants of Gilded Thorns |
| Mage | Flameweaver | Chest | 178891 | Flameweaver Robe of Gilded Thorns |
| Enchanter | Mindlock | Wrist | 178892 | Mindlock Wristguard of Gilded Thorns |
| Enchanter | Mindlock | Hands | 178893 | Mindlock Gloves of Gilded Thorns |
| Enchanter | Mindlock | Feet | 178894 | Mindlock Sandals of Gilded Thorns |
| Enchanter | Mindlock | Head | 178895 | Mindlock Cap of Gilded Thorns |
| Enchanter | Mindlock | Arms | 178896 | Mindlock Sleeves of Gilded Thorns |
| Enchanter | Mindlock | Legs | 178897 | Mindlock Pants of Gilded Thorns |
| Enchanter | Mindlock | Chest | 178898 | Mindlock Robe of Gilded Thorns |
| Beastlord | Dragonbrood | Wrist | 178899 | Dragonbrood Wristguard of Gilded Thorns |
| Beastlord | Dragonbrood | Hands | 178900 | Dragonbrood Gloves of Gilded Thorns |
| Beastlord | Dragonbrood | Feet | 178901 | Dragonbrood Boots of Gilded Thorns |
| Beastlord | Dragonbrood | Head | 178902 | Dragonbrood Cowl of Gilded Thorns |
| Beastlord | Dragonbrood | Arms | 178903 | Dragonbrood Armwraps of Gilded Thorns |
| Beastlord | Dragonbrood | Legs | 178904 | Dragonbrood Leggings of Gilded Thorns |
| Beastlord | Dragonbrood | Chest | 178905 | Dragonbrood Tunic of Gilded Thorns |
| Berserker | Warmonger | Wrist | 178906 | Warmonger Wristguard of Gilded Thorns |
| Berserker | Warmonger | Hands | 178907 | Warmonger Guantlets of Gilded Thorns |
| Berserker | Warmonger | Feet | 178908 | Warmonger Boots of Gilded Thorns |
| Berserker | Warmonger | Head | 178909 | Warmonger Coif of Gilded Thorns |
| Berserker | Warmonger | Arms | 178910 | Warmonger Sleeves of Gilded Thorns |
| Berserker | Warmonger | Legs | 178911 | Warmonger Leggings of Gilded Thorns |
| Berserker | Warmonger | Chest | 178912 | Warmonger Coat of Gilded Thorns |
