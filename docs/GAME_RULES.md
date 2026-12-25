# Game Rules and Mechanics

This document describes the rules and mechanics represented by the repository's bundled rule documents, card data, comments, and Git history. It is a maintainer reference, not a replacement for the official rules PDFs.

Primary sources:

- [Comprehensive Rules](../public/downloads/Rules%20Documents/Comprehensive%20Rules.pdf)
- [Tournament Rules](../public/downloads/Rules%20Documents/Tournament%20Rules.pdf)
- [Original Game Rulebook](../public/downloads/Game%20Rulebooks/Pokemon%20Deckbuilding%20Game%20Rulebook.pdf)
- Historical card data recovered from Git, including `wcs_tier`, card types, keywords, locations, effects, and evolution/attack text

## 1. Core Game Loop

Pokémon Deckbuilding Game is a multiplayer point-scoring deckbuilder.

- Every player starts with a similar 10-card deck and an oversized Trainer card.
- Players take turns clockwise.
- Cards provide **Energy** and sometimes XP, card draw, tutoring, attacks, defenses, or player effects.
- Energy is spent during the Main Phase to buy cards from the Route, Potion Stack, Challenge Stack, and applicable expansion stacks.
- Bought or gained cards normally go into the owner's discard pile.
- A player's deck is recycled when necessary: if an action requires a deck to have a card and the deck is empty, its discard pile is shuffled into a new deck.
- The game ends during the End Phase when the Main Deck cannot refill the Route or when the Challenge Stack cannot reveal the next Challenge.
- Each player totals XP owned across the deck, hand, discard pile, play zone, under Trainer, and on top of Trainer.
- The highest XP total wins. XP tie-breakers are, in order:
  1. Most Challenge cards
  2. Most Pokémon cards
  3. Shared victory if still tied

### XP values

All non-Starter cards can contribute XP. The card system distinguishes three XP forms:

- **Fixed XP**: a numeric value is added to the total.
- **Negative XP**: negative values subtract from the total.
- **Variable XP**: represented by `*` and calculated according to card or token text.

Cards and XP Tokens outside the owner's counted zones do not normally contribute. XP Tokens count as 1 XP each.

## 2. Turn Structure

Each player turn has three phases:

1. **Start Phase**
   - Expires old start-of-turn modifiers.
   - Creates newly applicable modifiers.
   - Resolves start-of-turn triggered effects.
2. **Main Phase**
   - Play cards.
   - Activate once-per-turn or "during this turn" effects.
   - Use unrestricted effects.
   - Buy cards.
3. **End Phase**
   - Remaining hand cards are discarded.
   - End-of-turn modifiers expire.
   - End-of-turn triggers resolve.
   - Non-Ongoing cards and cards not in front of the Trainer are discarded.
   - Unspent Energy is lost.
   - Empty Route slots are refilled.
   - Encounter Attacks and other end-triggered effects resolve when applicable.
   - The player typically draws five cards for the next start of their next turn.

Outside an Attack Window, cards normally can only be played on the turn owner's Main Phase, with priority, and while the chain is empty. The default hand size is five, but effects can modify it and there is no natural maximum hand size unless an effect imposes one.

## 3. Starting the Game

The general setup rules are:

1. Deal or shuffle two oversized Trainer cards to each player.
2. Each player chooses one Trainer face-down and then reveals it.
3. Remove unused Trainers.
4. Build each player's starting deck from:
   - Cards specified by the Trainer
   - Standard Tackle starters
   - Standard Energy Removal starters
   - Normally, 10 cards total
5. Shuffle each deck and draw five cards.
6. Shuffle and place the Main Deck face-down.
7. Create the five-slot face-up Route.
8. Arrange the Challenge Stack face-down in numeric order, with the lowest number on top, and reveal the top card.
9. Create the Poison or Status Condition Stack.
10. Create the Potion Stack and Evolution Stack.
11. Determine the starting player, then fill the Route.

Specific expansions may replace or extend these stacks. In a specific game's setup, expansion instructions take precedence over the general setup section.

### Trainer abilities

Trainers have an oversized card in front of the player and a player-specific ability package.

- Two Trainer cards are offered to each player; the player selects one.
- Trainers are revealed together after selection.
- A Trainer can determine first player.
- A Trainer can add a named unique card to the starting deck.
- Some Trainers have two printed sides or change state during play.
- A face-down Trainer with no printed face-up side has no effects.
- Cards under or on top of a Trainer are handled according to the zone rules below.

The original rulebook's trainer list included Ash, Brock, Misty, Nurse Joy, Officer Jenny, Bill, Gary, and Professor Oak. Gary always went first in that version. This is a product-specific setup rule rather than a general rule for every expansion.

## 4. Card Classes

All cards have a type line containing one or more primary types and subtypes. Referencing a card type in an effect is based on the complete type line.

### Pokémon

Pokémon are the most common purchasable card class. They commonly generate Energy and may provide effects or attacks.

- Pokémon are played from hand.
- Evolved Pokémon are commonly represented by an `Evolved Pokémon` subtype.
- Pokémon in play generate attack/defense effects and can control ongoing modifiers.
- Some Pokémon have the `Evolve` keyword.
- Evolving requires paying the displayed Energy while the Pokémon is in play and the chain is empty.
- Evolution normally puts the previous Pokémon under the Trainer and gains a named evolved Pokémon from the Evolution Stack.
- Evolution clears pending effects and modifiers originating from the pre-evolution Pokémon.

### Item

Items represent tools, supplies, and objects.

- Item cards are often usable once and then discarded according to normal end-of-turn or card-text rules.
- Potion is an Item.
- The Potion Stack normally contains four Potions per player.
- Potions can be bought and are gainable through card text.

### TM / HM

TM / HM is a primary card type and must be referred to by the full phrase **“TM / HM”**.

- TM / HM cards represent techniques and teachable abilities.
- They are used by effects that teach or copy moves.

### Move

Moves represent abilities learned by Pokémon.

- A Move may be gained through the `Learn` keyword.
- `Unique Move` is a multi-word subtype.
- Unique Moves usually stay in front of the Trainer.
- Unique Moves are protected from effects that do not explicitly name the card or `Unique Move` type.

### Status Condition

Status Conditions represent harmful conditions.

- A card is a Status Condition only if `Status Condition` appears on its type line.
- Gaining a Status Condition normally puts it in its owner's discard pile unless card text says otherwise.
- If a Status Condition enters a player's hand, it typically triggers a waiting effect that puts it into play.
- Most Status Conditions use `Ongoing` and are destroyed when another Status Condition enters play under that player's control.
- Multiple simultaneously entering Status Conditions are added to the chain according to normal trigger rules.

### Poison

Poison is not itself a primary card type in every game mode.

- The Poison Stack is face-up and public.
- Poison cards are gained through harmful effects, not normally bought from the Main Deck.
- Poison is typically a negative-XP card at game end.
- Some games replace or supplement the Poison Stack with a Status Condition Stack.

### Challenge

Challenges represent Gym Battles, League Badges, iconic characters, or similar milestones.

- The Challenge Stack is ordered from the lowest number on top to the highest on the bottom.
- Normally only the top face-up Challenge can be bought or gained per turn.
- Gaining a Challenge performs its gain effect.
- Most Challenges go under the Trainer and provide a large XP value.
- Challenges are used to break XP ties.
- The Challenge Stack can end the game if the next Challenge cannot be revealed.
- Some Challenges use `Stack Ongoing`, which remains active while the card is face-up on the Challenge Stack.

### Encounter

Encounters represent battles, villainous teams, traps, or events.

- Cards with `Encounter Attack:` attempt to resolve the Encounter Attack when entering the Route.
- Encounter Attacks open an Attack Window.
- Multiple Encounter Attacks added at the same time are ordered by the turn player.
- Some Encounters cannot be bought or gained and are destroyed at end of turn.

### Starter

Starters are the basic cards of a starting deck.

- A typical original-game starting package contains Tackle and Energy Removal cards plus a unique Trainer card.
- Starters are excluded from the Main Deck and Route.
- A starting deck is usually 10 cards.
- Energy Removal and similar fatigue cards provide no Energy and become weaker draw options over a game.

## 5. Card Zones

### Personal zones

| Zone | Visibility and behavior |
|---|---|
| Deck | Face-down to the player; contains drawn cards. May not normally be reordered or searched. |
| Hand | Private to the owner; number of cards is public. |
| Discard pile | Face-up and public; owner-owned cards are recycled into the deck when needed. |
| Play | Public; a card enters play by moving into this zone. |
| Under Trainer | Face-up and public; owned by the player but not controlled as a normal play-zone card. |
| On top of Trainer | Public stack; player controls the cards. Orientation follows card text. |
| Destroyed Pile | Face-up and public; destroyed cards are removed from normal card loops. |
| Removed from Game | Public unless removed face-down. |

Cards under a Trainer remain visible and can contribute XP. Evolution commonly uses this zone. Cards on top of the Trainer are controlled and can contribute XP. Ongoing cards and cards placed in front of a Trainer are in play.

### Shared zones

| Zone | Behavior |
|---|---|
| Main Deck | Face-down supply deck; Route cards come from here. |
| Route | Exactly five public slots, refilled from the Main Deck. Card order cannot be rearranged. |
| Evolution Stack | Public evolved Pokémon and any extra cards specified by the specific game. |
| Potion Stack | Public Item cards, usually four Potion cards per player. |
| Poison/Status Condition Stack | Public harmful-card stack, with count and type determined by setup rules. |
| Challenge Stack | Ordered public top Challenge plus private lower cards. |

### Ongoing and in-front cards

- `Ongoing:` means a card remains in play at end of turn and continues to apply its text.
- A card placed “in front of your Trainer” is considered to be in the play zone.
- Normal end-of-turn cleanup discards in-play cards that are neither Ongoing nor in front of the Trainer.
- Unique Moves in front of a Trainer have card-specific protection from broad destructive or copying effects.

Additional expansion zones include the Mythical Pokémon Stack, Mega Evolution Stack and Line, Ultra Beast Stack and Line, and Max Raid Stack.

## 6. Buying, Playing, Gaining, and Attacks

### Energy and buying

- Players accumulate Energy by playing cards during the turn.
- Available card cost is deducted from the Energy pool.
- A card cannot be bought for more Energy than remains.
- Cost reductions are cumulative but cannot reduce cost below zero.
- Buying a card gains it and places it in the owner's discard pile unless the card says otherwise.
- Gaining a card does not require an Energy cost.

### Playing and resolving

- Playing a card adds its source to the chain.
- Links are announced, resolved, interrupted, or copied according to the comprehensive rules.
- Triggered effects use `when` or `at` events.
- Mandatory effects must resolve when their text has no `may`.
- A player can use priority to activate effects and play cards while the chain rules allow it.

### Attack Windows

Encounter and Pokémon attacks can open an Attack Window.

- A normal `Attack:` text identifies an attack or attack effect.
- `Defense:` effects can avoid or respond to attacks.
- `Encounter Attack:` triggers when an Encounter enters the Route.
- Attack and response resolution follows the same priority/window machinery.
- Cards with no impactful text can be played together as an Energy shortcut in tournament play.

## 7. Generation and Expansion Gimmicks

The core rules support named expansion zones and gimmicks through card text and expansion setup.

### Mega Evolution

- Mega symbols and `Mega Evolved` references were intended to connect cards across the Hoenn Chapter and Mega Evolved! expansion.
- The Mega Evolution Stack and Mega Evolution Line are additional expansion zones.
- Mega cards are normally gained or resolved through explicit card text rather than the generic Evolve keyword.

### Ultra Sun & Moon / Z-Moves

Historical Ultra Sun & Moon data defines Z-Move mechanics:

- Z-Move cards are gained from or move to the Evolution Stack.
- Z-Ring and Z-Power Ring cards provide a two-sided gimmick.
- Playing a Z-Move can activate the Z-Ring; flipping or exhausting the ring changes state and prevents reuse until reset.
- Ultra Beast cards use the private/public Ultra Beast Stack and Ultra Beast line.
- Some Ultra Beast cards have Attack or Defense subtypes.
- Beast Ball cards and encounters can refill temporary Ultra Beast Route zones.
- `Ultra Wormhole` can replace the normal supply: destroy/replace relevant stacks and add the Ultra Main Deck, Ultra Challenge Stack, Ultra Beast Stack, and more Super Potion cards.
- Challenges in this mode can grant a Z-Ring or exchange it for a Z-Power Ring.

The repository does not include the complete Ultra Sun & Moon setup document; the bullets above are derived from card effects and the comprehensive rules' named zones.

### Mythical Pokémon

- Mythical Pokémon use a private Mythical Pokémon Stack.
- The Mythical Pokémon Stack can be used as a buy source in its expansion rules.

### Max Raid

- The comprehensive rules reserve a private Max Raid Stack and related public effects.
- Specific Max Raid behavior belongs to expansion-specific card text and setup rules that are not present as a separate implementation in this repository.

### ACE SPEC

`ACE SPEC` is an exact multi-word card subtype. Card text may impose its own single-copy or deck-construction restrictions.

### Gimmick implementation status

The application stores cards and metadata, and its card browser can filter classes and attributes, but it does not implement game-state transitions for Mega Evolution, Z-Moves, Ultra Beasts, Mythical Pokémon, or Max Raid battles. These mechanisms are represented only when card text or data exposes them.

## 8. WCS Mode

### What is implemented

The repository implements WCS as a card data attribute:

- Cards have a `wcs_tier` integer field.
- The card browser supports minimum and maximum WCS tier filters.
- Card detail pages show a WCS Tier badge when present.
- The tier sort and filter logic is in `src/lib/cardQueries.js` and `src/components/CardFilters.js`.

Tier values are displayed and queried as numeric metadata. The repository does not define a separate WCS game setup rule, deck construction rule, booster draft, or AI drafting behavior.

### Drafting status

No WCS drafting rules or generation-specific WCS draft protocol were found in:

- The current repository
- The bundled comprehensive and tournament PDFs
- The OCR'd historical game rulebook
- Git history for source code or deleted card-data files

The Git snapshot includes the Play route only as a banner, and later removes the route. No in-repository WCS draft engine or card pool-generation system exists.

Until a WCS rules source is added, contributors should not invent:

- Number of draft rounds
- Pack or row sizes
- Draft turn direction
- WCS-specific rarity or card-pool construction
- Trainer or deck-size restrictions
- WCS-specific tie-breakers

The card database's WCS tier field should be treated as competitive metadata, not as an implementation of a draft format.

## 9. Bot and Automated Play

No bot, AI, simulated opponent, or turn engine exists in this repository.

Repository evidence:

- The site contains public pages and Supabase admin flows.
- Historical Git commits created and deleted a `/play` route; the retained snapshot contained only `SiteBanner`, with no game logic.
- The current banner links to `https://play.3vogaming.net/play/` instead of a local bot implementation.
- Card metadata and article/preview pages do not execute turns or resolve effects.
- No bot policy, bot deck, action selection, pass-priority, or random opponent behavior is present in source or bundled rules documents.

Consequently, no repository-supported bot behavior can be documented. Bot implementations must be defined elsewhere or added with:

- Match setup
- Deck construction and hand management
- Main/End Phase action policy
- Buying policy
- Target and trigger selection
- Attack/defense policy
- Determinism and random-seed behavior
- Priority and chain resolution
- Error or illegal-action handling

## 10. Tournament and Multiplayer Notes

Tournament rules add behavior outside the card engine:

- Unsporting behavior and cheating can lead to disqualification.
- Players may discuss public information and negotiate, but may not reveal hidden information unless an effect requires it.
- Collusion is prohibited.
- Mandatory effects must resolve; optional effects can be skipped.
- Cards without immediate impactful text can be played together as a single Energy shortcut.
- Pod Play is the recommended tournament software.
- Swiss and Double Elimination formats handle tournament progression outside the game engine.
- Swiss standings use placement points:
  - Four-player pod: 7, 3, 2, 1
  - Three-player pod: 7, 1
- Pod placement is based on final XP in-game.
- Tournament tie-breakers include Challenge count, Pokémon count, then total card count.
- Remaining ties are resolved by die roll or coin flip.

## 11. Maintainer Guidelines

When a card or rules change:

1. Update the card import CSV only with data from an authoritative rule source.
2. Preserve exact card IDs, primary types, subtypes, keywords, XP values, and `wcs_tier`.
3. Document expansion-specific setup in a dedicated section.
4. Keep official rule precedence explicit: specific game setup overrides general setup.
5. Do not encode inferred WCS drafting or bot behavior as implemented behavior.
6. Separate card metadata implementation from actual game-state or engine implementation.
