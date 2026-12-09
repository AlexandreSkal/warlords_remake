Os dois críticos rodaram em paralelo. Nenhum achou bloqueador, e os dois aprovam com mudanças. Nenhum arquivo foi alterado.

Há uma contradição no critic-gameplay: o texto do relatório diz "Approve with changes", mas a última linha diz `verdict: request changes`. Na prática, ele exige 4 mudanças antes de levar ao dono (ver o veredito dele no fim).

---

## critic-ui: aprovar com mudanças

| # | Sev. | Local | Problema → correção |
|---|---|---|---|
| F1 | major | §3 header, §7 T0d, wireframe | A busca aparece no header, mas nenhuma tarefa a constrói. → Criar um índice de busca no cliente (entidades, linhas da referência, guias, tarefas), com resultados agrupados por tipo, combobox ARIA, atalho `/` e estado "No results". Enquanto não existir, tirar o campo do header. |
| F2 | major | §4 "Header Update", §5.1, §5.11 | O botão Update do T001 não tem estados definidos (409, 429 com Retry-After, timeout, comentários adiados). O segundo botão e o link para o log não estão especificados, não existe rota para `hub/logs` e servir os logs é uma questão de segurança. → Criar `GET /api/update/status`, que os dois botões leem, com mensagem em `aria-live`. Ou criar a rota de log com revisão do critic-security, ou mostrar só o nome do arquivo. Colocar no escopo do T0j. |
| F3 | major | §5 inteiro, §6 | Faltam os estados de carregando, erro e desatualizado. Hoje, se uma API falha, a página inteira cai. Também não estão cobertos: WebGL indisponível, pareamento órfão após reextração, `HUB_REFERENCE_DIR` ausente, links cruzados quebrados e comentários órfãos. → Adicionar uma subseção "States" no §5, fazer cada painel falhar sozinho, e colocar testes e2e no T0d, T0i e T0j. |
| F4 | major | §7, stubs do T0a | Depois do T0c e do T0d, quase toda a navegação Game fica vazia. → Estados vazios que dizem o que falta e como adicionar (caminho, schema, tarefa) e oferecem o dataset WBC2 correspondente. Mostrar contagem ou marcador "empty" na navegação, ou esconder o item até a tarefa dele entrar. |
| F5 | major | wireframe `@media 760px`, §5.2/5.5/5.6/5.10 | No celular, a navegação vira 4–5 linhas de botões, o modelo vai parar abaixo de todos os stats, e as tabelas largas e a árvore de tecnologia não têm tratamento. O teste "screenshot sem scroll horizontal" não consegue verificar isso. → Botão "Menu" com `aria-expanded`, Model logo após o título, tabelas com scroll interno e primeira coluna fixa, seletor de nível nos buildings, árvore de tecnologia em lista por tier, teste em 360×640 comparando `scrollWidth` com `clientWidth`. |
| F6 | major | §7 T0c/T0d | Entre o T0c e o T0d, as páginas antigas rodam sobre dados v2 e podem quebrar. → O T0c adapta as páginas antigas e mantém o e2e atual verde, ou T0c e T0d entram no mesmo merge. |
| F7 | major | §5.4 painel Model, §5.2/5.3 miniaturas | O viewer espremido numa coluna de 180px fica pior que a página própria de hoje. Miniaturas em three.js estouram o limite de cerca de 16 contextos WebGL do navegador. → Botão "Expand" (Esc fecha, foco volta), carregar o viewer só quando o painel aparece, miniaturas como imagem estática, e controles de câmera pelo teclado ou botões de vista prontos. |
| F8 | major | Req. 2 × §5.7, §5.5 | A página de classe de herói não tem modelo nem animações, e os níveis de building não têm animações. → Adicionar o painel Model aos heróis e `animations` aos níveis. Declarar no §1 que isso diverge do requisito 2. |
| F9 | major (a11y) | wireframe `.dot`, `.diff`, §5.6 | O status é mostrado só por cor. → Adicionar texto ou ícone ("No model", "differs", "missing: <id>") e exigir contraste de 4.5:1 (os cinzas do wireframe estão no limite). |
| F10 | minor | §3, breadcrumb | Vários segmentos do breadcrumb (`/races/<r>/units` e outros) não são rotas e dão 404. → Apontar para âncoras do pai ou redirecionar, e usar `<nav aria-label="Breadcrumb">` com `aria-current`. |
| F11 | minor | §3 | Um mundo com id `campaign` colide com `/world/campaign`. → O validador rejeita ids reservados, ou a campanha vai para `/campaign`. |
| F12 | minor | §4, §6, teste do T0i | O teste confunde `#index` (sintaxe de alvo de feedback, que nunca chega ao servidor) com o segmento de caminho das URLs. Um índice antigo pode cair no registro errado depois do T002. → Separar redirecionamento de URL de reescrita de alvo. Chaves nunca só com dígitos. Página "This record moved" quando não der para mapear. Usar 302/307 até a estrutura estabilizar, depois 308. |
| F13 | minor | §5.11 | O inbox de feedback está raso. → Cada linha com entidade + campo + status + data e link para o alvo, marcador do próximo lote do Update, "Mark done" ou declarar que é só leitura, estado vazio. Considerar "Feedback" como item de topo em Studio. |
| F14 | minor | §5, abas do wireframe | Teclado e foco não estão especificados. → Foco no `h1` após navegar, skip link, `aria-current` no item pai, abas que mudam a URL como links, níveis de building como `tablist` com setas, `#model` foca o painel depois de renderizar. |
| F15 | minor | botões "C" | → Rótulo "Comment", nome acessível `Comment on <entity> <field>`, contador "(2)". |
| F16 | minor | §5 × wireframe | A ordem da coluna lateral difere entre as seções. → Uma ordem só, e "Appears in" na coluna principal. |
| F17 | minor | §3, §5.11 | `/production` não tem conteúdo próprio. → Redirecionar para `/production/tasks`. |
| F18 | minor | §4 | O mapeamento não cobre filtro e ordenação da referência, detalhe do registro, links "All worlds"/"All model races" e o toast `#notice`. → Adicionar linhas dizendo se cada um fica ou é substituído. |
| F19 | minor | §7 testes | → Locators por role e label, landmarks com nome, nada de esperas por classe CSS ou tempo. |
| F20 | minor | T0d × T0j | A pílula "N pending" aponta para um stub até o T0j. → Mover o inbox para o T0d, ou deixar a pílula sem link até lá. |
| F21–23 | nit | — | O tema claro do wireframe não muda o tema escuro do Hub. Breakpoint: 760 no wireframe, 700 no CSS atual (escolher um). Card temporário "What moved" na Home. |

**Critérios da tarefa:** requisitos 1 e 3 atendidos, mas o 3 sem os estados (F3). Requisito 2 quase atendido (F8, F18). Requisito 4 atendido, com as lacunas de fase F6 e F20. Requisito 5 ainda pendente: estes relatórios são a entrada dele.

**Veredito:** aprovar com mudanças. A estrutura está certa, mas F1–F9 precisam entrar na proposta e no escopo e testes das tarefas do §7 antes de ir ao dono.

---

## critic-gameplay: aprovar com mudanças (linha final diz "request changes")

| # | Sev. | Local | Problema → correção |
|---|---|---|---|
| 1 | major | §5.10, §5.2, wireframe tela 3 | Não há views de counter, eficiência por custo ou curva de poder. A única view entre raças é uma lista crua de armadura por tipo de dano. → Matriz de dano efetivo (atacante × defensor, DPS por custo) em `/systems/combat`, curva custo × poder por tier em `/races`, e cobertura de counters por raça com aviso quando falta resposta. Fontes: `units-combat.md`, `balancing-data-telemetry.md`, `factions-asymmetry.md`. Colocar no T0h ou num novo T0k. |
| 2 | major | §3 Studio, §5.10, §5.12 | Não há onde registrar decisões do dono, notas de playtest ou mudanças de balance. → `content/design/decisions/<id>.md` mostrado em `/design/decisions`, perguntas abertas marcadas como abertas ou decididas, `/production/playtests`, e uma aba "Changes" por entidade gerada do `git log` (o changelog de balance). |
| 3 | major | §5.10 `formula: "text"` | Uma fórmula em texto livre não alimenta as views nem pode ser testada. → Parâmetros estruturados em `systems/combat.json` (tipos de dano, modelo de armadura, curva, dano mínimo, bônus por tag), uma função pura `hub/server/combat-model.js` com testes, e o mesmo para a curva de XP e o poder dos feitiços. |
| 4 | major | §5.4 `unit.json` | O schema fixa como chaves os tipos de dano e os recursos, que ainda são questões abertas. Faltam tags e bônus contra tag (o counter real do WBC2, por exemplo piques ×3 contra cavalaria), combat skill, veterancy, retinue e custo de população. → O validador deriva as chaves de `armor` e `cost` dos dados de sistema. Adicionar `tags`, `bonuses[{vsTag, multiplier}]`, `combatSkill`, `popCost` e `veterancy` opcionais. Aviso quando um custo usa mais de um recurso secundário. |
| 5 | major | §3, §5.9 | Unidades neutras, minas, santuários e acampamentos não têm lugar, e o core loop depende deles. → `content/neutral/units/` e `content/neutral/objects/` com páginas em `/world/neutral`. Mapas listam os objetos. Renda da mina como campo do objeto. |
| 6 | major | §5.7 | Não há view de herói contra exército, e esse é o risco central do pilar 1. Faltam professions, o herói como unidade (stats, modelo) e uma entidade para hero abilities. → Tabela de herói por nível contra o valor do exército do mesmo tier, com faixas-alvo vindas de um registro de decisão. Adicionar `heroes/professions/`, `heroes/abilities/` e `races/<race>/hero.json`. |
| 7 | minor | §5.5, Q2 | Não dá para compartilhar um conjunto de buildings entre raças sem copiar. → Nova pergunta Q13. Se a resposta for sim, `content/building-sets/<set>/` com overrides por raça. |
| 8 | minor | §5.4 `tier` | O `tier` armazenado pode divergir do `requires`. Pesquisas ficam fora da árvore, e não dá para exigir nível de herói. → Derivar o tier, ou o validador falha quando divergem. Ids de pesquisa globais. Permitir `requires: ["hero@level"]`. |
| 9 | minor | §3, §5.12 | Visão, pilares e core loop estão tratados como pesquisa. → Painel ou página `/design/vision` em Game. |
| 10 | minor | §5.10 | Faltam IA, regras de partida e fog of war em Systems. → Listar `ai` (personalidade por raça), `match` (vitória, duração-alvo, modos) e `vision` como páginas futuras, ou descartá-las explicitamente como o Q12 faz com população. |
| 11 | major | §2.4, Q4 | O roster seed copia o conjunto humano do WBC2 (peasant, knight, griffon, magos black/red/white), o que identifica a fonte. Tratar isso como "aceitável" pela opinião do especialista é mais fraco que a regra do AGENTS.md. → Levar ao dono como decisão. Recomendação: renomear tudo ou marcar `placeholder: true` com nomes neutros, antes do T0c. |
| 12 | minor | §7 T0i, §6 | A checagem de nomes WBC2 só existe no T0i e só cobre escritas de pareamento. → Mover para o validador do T0b, rodar após cada Update, comparar com os nomes e códigos extraídos usando uma allowlist versionada, e incluir a regra no prompt do agente do Update. |
| 13 | nit | §6, `.diff` | Destacar a diferença em relação ao WBC2 sugere que o WBC2 é a meta. → Mostrar Δ neutro com a nota "WBC2 balance is not a target". |
| 14 | nit | wireframe | Faltam telas para o índice de Races (matriz + curva de custo) e para a classe de herói (stats por nível × exército). → Adicionar essas duas telas. |

**Veredito:** aprovar com mudanças. Antes do aceite do dono, e antes que T0b e T0c congelem o schema, a proposta precisa incluir os achados 1, 2, 3 e 4. Os achados 5 e 6 fecham as lacunas do pilar 1 e do core loop. O Q4 vai ao dono como decisão sobre o roster inteiro.

---

**Próximo passo da T012:** anexar estes achados à proposta (requisito 5), com as respostas do especialista. O F8 da UI e o 6 do gameplay coincidem (herói sem modelo), assim como o 11 e o 12 do gameplay (fronteira com o WBC2). Quer que eu anexe e commite?

[exited with code 0]
