# Standalone simulation

Run `make -C simulation test` with GNU Make and a C++20 compiler.
World advances one integer tick per step. Schedule unique IDs on future
ticks only. Commands for elapsed ticks are ignored. Snapshots are ordered
by spawn tick then submission order. Copy before advancing or resetting.
No renderer or wall clock is required.
