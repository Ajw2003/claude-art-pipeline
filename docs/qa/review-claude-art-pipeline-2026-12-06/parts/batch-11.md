
## Batch 11 (docs 8/10) - raw: HouseholdKnight.png, KeeperOfTheFlame, LanternWarden, ManAtArms, Musketeer, PalaceGuard (JSON)
- No new defects. Reviewer checked key sets, clip names, lengths (all >= 0, only "rest pose" at 0.0 and non-looping), probe values and finiteness: no NaN or negative numbers; clip names follow `<Name>_carry`. The PNG was skipped as a binary.
- [low, optional] `raw/LanternWarden.json:~13-14` - only "rest pose" and "warden_turn" rows, no idle, walk or carry, unlike other controller-based sheets. Reviewer could not tell whether the controller has no other clips or the generator dropped them. Worth a glance only if a full locomotion set is expected.
