# Warlords

Projeto criado do zero neste PC Gamer (CachyOS), em
`/home/asantos/Projects/warlords`. O trabalho acontece aqui, acessado por SSH
(alias `pc-gamer`), porque o projeto vai usar o Blender e servidores MCP que
rodam nesta máquina.

Responda em português, de forma curta e direta. Nomes de pastas, código,
documentação e notas do projeto ficam em inglês.

## Estado atual

- Repositório sem remote no GitHub.
- Engine do jogo ainda não escolhida (decisão adiada).
- Engenharia reversa do jogo de referência (Warlords Battlecry 2) configurada:
  Ghidra 12.2 + REA registrado como MCP `rea`. Ver
  `reverse-engineering/README.md`.
- Blender MCP e o Hub web ainda não configurados.

## Estrutura

- `reverse-engineering/`: análise do WBC2 (notas e scripts versionados;
  `extracted/` e `ghidra-projects/` fora do git).
- `game-files/wbc2/`: cópia do jogo (fora do git; nunca editar o original em
  `~/Games/Heroic/Warlords Battlecry 2`).

## Regras

- Não leia nem mova arquivos `.env` ou outros arquivos com segredos.
- Nunca grave senhas ou tokens no repositório.
- O WBC2 é só referência de mecânicas e balanceamento: nomes, arte, modelos,
  sons e textos dele não entram no Warlords.
