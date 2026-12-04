# name
card-authoring

# intent
Author original CountryCards entries (country-class cards and global meme neutrals) that fit the 2014-inspired ruleset and content ethics.

# trigger_conditions
- Adding or revising cards, countries, or tribes
- Expanding the starter catalog
- Balancing mana costs against role tags

# required_inputs
- Target country class or `global` affinity
- Meme/persona source note with evidence_status
- Intended board role (tempo, removal, taunt, draw, finisher, etc.)
- Ruleset version (`ruleset_id: hs2014-core-inspired-v0`)

# procedure
1. Check content ethics and SOUL constraints; reject hate or private-person harassment.
2. Draft narrative in `KnowledgeBase/kb-cards/` with origin notes.
3. Encode stats in `data/cards/*.yaml` using the schema.
4. Prefer original names; never paste Blizzard card names/text into shippable data.
5. Run `python -m src.validate_cards` and `python -m pytest -q`.
6. Update catalog index docs if a new country or set is introduced.

# validation
- YAML schema validation passes
- Deckbuilding limits documented (2 copies non-legendary, 1 legendary)
- Ethics checklist completed in PR description

# expected_outputs
- KB narrative entry and/or catalog update
- Valid card YAML
- Passing tests

# failure_modes
- Shipping Blizzard IP text
- Dehumanizing national content framed as "just a meme"
- Stats without a play role or curve intent

# handoff_notes
- Mechanics changes belong in ADRs + `kb-mechanics`, not only card text
- Art pipelines are out of scope until a later ADR
