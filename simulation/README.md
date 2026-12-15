# Standalone simulation

Run `make -C simulation test` with GNU Make and a C++20 compiler.
World advances one integer tick per step. Schedule unique IDs on future
ticks only. Commands for elapsed ticks are ignored. Snapshots are ordered
by spawn tick then submission order. Copy before advancing or resetting.
No renderer or wall clock is required.

Run `make -C simulation core` for the dependency-free test or install
JsonCpp (Arch package jsoncpp) for the complete suite. The fixture at
`content/prototype/scene.json` has version 1 and an entities array.
Each entity has a unique positive id, positive spawn tick, signed x and z
(all 32-bit integers in world units), and type unit or building.
Loading returns a new World only after all rows validate.

Use move_to(id, x100, z100) for an active unit. Targets and snapshot fields
x100 and z100 use hundredths of a world unit. The adapter converts snapshots
back to world units. New orders replace the destination before the next step.
Speed is approximately 15 hundredths per tick using an integer distance estimate.
