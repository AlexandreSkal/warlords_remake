# Music of the game (T556)

WBC2 has five pieces (`game-files/wbc2/Music`): Intro in the start menu, at a victory and at a defeat, and four
Ambient ones it draws from during a match (`reverse-engineering/notes/sounds.md`). Ours take their places one by one.

- `content/music/pieces.json`: what each piece shall be. `like` names the WBC2 piece whose mood, key, pace and length it
  has. The words come from measuring that piece and from what ACE-Step's own listener says of it. The melody is not
  copied: WBC2's recording never goes into the model that makes ours.
- `make_music.py`: `compose` a take, `compare` all takes with WBC2's by numbers, `finish` the chosen one.
  Files in `~/Projects/warlords-media/sounds/music/`: `<piece>.wav` for the game, `<piece>.mp3` and `<piece>-wbc2.mp3`
  for the Hub, all takes in `takes/`.
- The owner hears ours beside WBC2's at `/game/music` in the Hub, and in a match with F10, F3 and F2.
- Then, once in each checkout and after each change: `UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_music.py`
  in `unreal/`. Which piece plays when, how loud and with what pauses: `content/mechanics/match-music.json`.

An agent cannot hear. The numbers of `compare` find a broken take (silence, another key, no dynamics), not a bad one.

## A new take of one piece

Change its `caption` in `pieces.json`, then `compose <piece> <another seed>`, `compare <piece>`, `finish <piece> <seed>`, and import.

## Tools

ACE-Step 1.5 (code and weights under MIT) through `acestep.cpp` (MIT, commit `dea01b4`), in
`~/.local/opt/warlords/music/acestep.cpp`, another path in `WARLORDS_ACESTEP`. How it was installed:

    cd ~/.local/opt/warlords/music && uv venv .venv && uv pip install -p .venv cmake ninja
    git clone --recurse-submodules https://github.com/ServeurpersoCom/acestep.cpp && cd acestep.cpp
    PATH=$PWD/../.venv/bin:$PATH cmake -G Ninja -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build

Models, 7.6 GB, from `Serveurperso/ACE-Step-1.5-GGUF` on Hugging Face into `models/`: `acestep-5Hz-lm-4B-Q8_0`,
`acestep-v15-turbo-Q8_0`, `Qwen3-Embedding-0.6B-Q8_0`, `vae-BF16`.

**Processor only**, as for the voices: a model hung the graphics card once (`../voice/README.md`). A take needs about 7 GB of
memory; two at once at most, each on its own cores (`compose <piece> <seed> 0-7,16-23`).
