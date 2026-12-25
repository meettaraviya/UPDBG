# Card Layout Schema

This describes the high-level structure observed on the public card detail pages. Coordinates are approximate normalized image bounds, expressed as `[x, y, width, height]` fractions from the image's top-left corner. Multiply x/width by the source width and y/height by the source height to obtain pixels.

The machine-readable schema is in [`CARD_LAYOUT_SCHEMA.json`](CARD_LAYOUT_SCHEMA.json).

## Template families

### Trainer

Trainer cards use a distinct layout:

1. A prominent Trainer type banner at the top.
2. Trainer name and set code beneath the banner.
3. A framed trainer portrait/art panel.
4. A separate ability text panel near the bottom.

The observed Trainer sample image was 757 × 1050 pixels. Normalized approximate regions:

| Region | x | y | width | height |
|---|---:|---:|---:|---:|
| Trainer type banner | 0.09 | 0.07 | 0.82 | 0.10 |
| Name and set-code row | 0.10 | 0.17 | 0.80 | 0.06 |
| Trainer portrait | 0.10 | 0.235 | 0.80 | 0.45 |
| Ability text | 0.10 | 0.70 | 0.80 | 0.23 |

### Regular deck card

The observed regular Pokémon sample was 1500 × 2100 pixels and used the standard deck-card composition:

1. Card name title strip.
2. Large artwork panel.
3. Type/subtype and set-code strip.
4. Effect text box.
5. XP and symbol footer.

| Region | x | y | width | height |
|---|---:|---:|---:|---:|
| Title | 0 | 0 | 1 | 0.125 |
| Artwork | 0 | 0.133 | 1 | 0.502 |
| Type/subtype and set strip | 0 | 0.635 | 1 | 0.06 |
| Effect text | 0.03 | 0.70 | 0.94 | 0.18 |
| XP/symbol footer | 0 | 0.88 | 1 | 0.12 |

### Mythical Pokémon

Mythical Pokémon are **not a separate visual template family** in the observed sample. They use the regular deck-card geometry and are distinguished by their type line:

- Primary type: `Pokemon`
- Subtype: `Mythical`
- The type/subtype strip identifies the card as Mythical Pokémon.

For a schema or crop pipeline, classify these as `mythical_pokemon` for semantic clarity, but inherit the standard `deck_card` region coordinates.

## Text extraction fields

The text view is preferable to OCR for card metadata. A structured record can include:

- `card_id`
- `name` or `trainer_name`
- `set_code`
- `card_type`
- `subtypes`
- `effect_text` or `ability_text`
- `xp_value`
- `art_path` or `trainer_portrait_path`

For variable XP, leave the numeric `xp_value` blank and preserve variability in a separate field if the schema needs to represent it. Keep negative numeric values signed.

## Limitations

These crop bounds are approximate observations from a small set of public samples, not verified universal templates. Image dimensions and per-generation framing can differ. Validate the template against the specific licensed/source images before using it for a bulk crop.
