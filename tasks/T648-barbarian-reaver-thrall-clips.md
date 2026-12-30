---
id: T648
title: Clips of the Reaver and the Thrall, and the Barbarian's made again
status: done
implementer: claude
reviewer: owner
branch: claude/T648-barbarian-reaver-thrall-clips
depends_on: [T643, T638]
area: [art]
scope: [content/art/barbarians/**, art/models/barbarians/**, art/models/humans/kit/**, art/pipeline/mocap/**, art/pipeline/tools/**, tasks/T643-*, tasks/T648-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-29 (chat): "aprovado, pode fazer as animações do Reaver e do Thrall e refaca a animacao do lanceiro ta muito travada veja que
ele joga a lanca por cima. E se precisar use rigs de animacoes que deem mais fluidez para o movimento. Unico que tenho exigencia e o arremesso
da lanca por cima o resto pode pegar ate Modelo pronto para ter um movimento maia fluido".

## Implementer report

- In the Hub, waiting for the owner: Barbarian, all six clips as v002; Reaver idle, walk, run, attack, convert and death v001; Thrall idle, walk, run, attack and death v001.
- Every clip is captured motion from free libraries (CMU, Quaternius, 100STYLE); no Tripo credits used. Licences and credits: `art/pipeline/mocap/README.md`.
- The spear is thrown over the shoulder, and `verify.py` checks it.
- `kit/verify.py` passes for the three units, with the FBX files. Some limits are wider than those of the Humans: `art/models/barbarians/units/CLIPS.md`.
- The kit got new keys. The clips of six Humans (Squire, Pikeman, the three mages, Human Hero) were built with the old and the new kit:
  every bone is the same. The riders have their own clip builder; the Peasant and the Mercenary cannot be built by this script, before or after.
- Second round (owner, 2026-12-29: the Thrall opens his legs too much to strike, the spearman holds the shield too far from the body): Barbarian, all six
  clips v003; Thrall attack v002. In v002 of the throw the shield also went through the body at frame 40; the check now looks at it there too.
- Third round (owner, 2026-12-29: do not copy the stiff motion of WBC2, make it anew with modern motion): Barbarian all six clips v004, Reaver all six v002,
  Thrall idle v002, attack v003 and death v002. The Thrall's feet are at most .80 m apart in the blow (.92 m before); the shield stays at the
  body in the throw and in the taunt. The six Humans were built again with the old and the new kit: every bone is the same.
- The Thrall has no building clip: in WBC2 he disappears while he builds.
- Not seen in Unreal. No independent reviewer ran.
- Approved by the owner on 2026-12-30, with the rig of the Barbarian. In Unreal: T658.
