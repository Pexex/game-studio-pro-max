# Game Studio Pro Max

**Português (Brasil)** · [English](README.en.md) · [Español](README.es.md)

![Identidade visual Game Studio Pro Max](docs/assets/studio-banner.svg)

**Um estúdio de desenvolvimento de jogos assistido por IA, local-first e com ferramentas gratuitas.**

Organize especialistas com cargos definidos, skills reutilizáveis, memória persistente compatível com Obsidian e recuperação seletiva de contexto. O produtor humano mantém o controle das decisões.

## Estado atual

MVP inicial: 41 contratos de agentes (não são agentes em execução), 40 skills e roteamento determinístico em 45 domínios. Busca textual local com SQLite FTS5 e geração de pacotes de contexto. O ciclo de tarefas pode ser registrado localmente em Markdown, com aprovação, entrega e revisão via CLI. A orquestração nativa, MCP e sincronização concorrente ainda estão em desenvolvimento. A fila local ordena prioridades e bloqueia tarefas com dependências pendentes. Os checkpoints locais preservam resumos, decisões e evidências; a retomada detecta mudanças na tarefa e consulta os bloqueios atuais. O motor de contexto adiciona catálogo leve de skills, orçamento em caracteres, manifesto de fontes, deduplicação e comparação de versões. O instalador gera agentes nativos e skills selecionadas por projeto para Codex e Claude Code; a execução nos clientes ainda precisa ser validada. O Studio MCP Hub permite consultar tarefas, checkpoints, skills e notas de um projeto por ferramentas locais de somente leitura. Não faz chamadas de inferência. O Studio Plugin Registry recomenda ferramentas por cargo e capacidade, verifica sua disponibilidade local e mantém integrações externas desabilitadas por padrão. Todos os 41 cargos têm contratos especializados; a sessão principal coordena os 40 demais cargos por rotas explícitas. Biblioteca de 73 mecânicas reutilizáveis e 32 templates por gênero, com equipes e testes sugeridos. O Mechanics Composer combina padrões, sinaliza dependências e pontos de revisão e gera uma proposta inicial de GDD. A biblioteca ampliada possui 73 mecânicas, 32 templates de gênero e 16 estilos de experiência. O Game Design Atlas pesquisa metadados com paginação; o Composer combina múltiplos gêneros, registra a origem das mecânicas e inclui princípios e alertas de estilos. A biblioteca de anti-patterns oferece 16 fichas de revisão; o Simulation Lab inclui três modelos determinísticos de combate, stamina e economia. O Simulation Lab agora inclui seis modelos e comparações de sensibilidade de um parâmetro, incluindo loot ponderado com pity, progressão e cooldown. O laboratório avançado compara builds de combate e calcula trajetórias ideais de projéteis, com verificação de passagem sobre a rede. A biblioteca de implementação inclui um primeiro pacote candidato para Godot, com cinco componentes GDScript, demo de treino e verificações headless ainda não executadas. A biblioteca de implementação agora tem nove componentes candidatos para Godot, incluindo plataforma e inventário.

Para testar as novas funcionalidades deste PR antes do merge, utilize `git switch feat/godot-platformer-inventory`.

O framework usa a inteligência e os subagentes nativos do cliente escolhido. Não faz chamadas diretas a APIs de inferência, não solicita chaves de modelos e não inclui servidor de IA próprio. O instalador agora também gera configurações nativas para Antigravity, sem iniciar o cliente. A execução real nos três ambientes ainda precisa ser validada.

## Como funciona

![Arquitetura pretendida do estúdio](docs/assets/studio-architecture.svg)

O Studio Director seleciona um especialista, suas skills e, para tarefas materiais, um revisor distinto. O Context Architect e o Chief Knowledge Officer são funções previstas de suporte à memória e ao contexto; o fluxo automatizado completo ainda não existe.

## Pré-requisitos

Git; Python 3 (recomendado 3.10 ou superior) com SQLite FTS5; terminal. Obsidian é opcional, assim como Codex ou Claude Code. O núcleo não exige pip, chave de API, Docker nem serviço pago. Clientes de IA externos podem ter limites ou custos próprios: não são necessários para executar os scripts locais.

## Instalação

```bash
git clone https://github.com/Pexex/game-studio-pro-max.git
cd game-studio-pro-max
```

No Windows, use `py -3` no lugar de `python` se necessário. No Linux/macOS, use `python3` quando `python` não estiver disponível. Execute os comandos na raiz do repositório.

Clone o repositório e utilize a branch principal. O instalador funciona localmente, sem chamadas a modelos.

Verifique se o SQLite do Python suporta FTS5:

```bash
python -c "import sqlite3; c=sqlite3.connect(':memory:'); c.execute('CREATE VIRTUAL TABLE t USING fts5(content)'); print('FTS5 OK')"
python -m unittest discover -s tests -v
```

## Primeiros passos

1. **Prepare o cofre.** Abra a pasta `vault/` como cofre no Obsidian (opcional). Para um jogo privado, crie um cofre separado e copie `vault/08-Templates/Project-State.md` e os demais templates. Nunca envie dados privados ao repositório público.

2. **Indexe e recupere contexto.** Os exemplos usam o cofre de demonstração do repositório; o índice local fica em `.cache/`.

```bash
python tools/studio_context.py index vault
python tools/studio_context.py search "project"
python tools/studio_context.py pack "project" --char-budget 1800
```

3. **Planeje uma tarefa.** O roteador gera JSON com responsável, skills, caminhos, revisor (quando solicitado) e status `proposed`.

```bash
python tools/studio_director.py "Prototipar o saque de beach tennis" --domain 3d --acceptance "Movimento e colisão reproduzíveis" --material
```

4. **Execute com supervisão.** Revise o plano, aprove mudanças relevantes, abra apenas os arquivos indicados, execute a tarefa e registre os testes. Use `vault/08-Templates/Handoff.md` e `Decision.md` para compartilhar decisões.

## Uso em Codex, Claude Code e Antigravity

Para instalar no seu jogo, substitua `../my-game` pela pasta existente do projeto. Primeiro visualize as alterações, depois aplique:

```bash
python -m tools.studio_install detect
python -m tools.studio_install install --host all --target ../my-game
python -m tools.studio_install install --host all --target ../my-game --apply
```

Abra o projeto de destino e solicite: leia `STUDIO_START.md` e atue como Studio Director. O instalador não modifica suas permissões nem executa modelos.

Abra o repositório no cliente, peça que leia `AGENTS.md` (Codex) ou `CLAUDE.md` (Claude Code), a visão do jogo e o estado atual. Use o roteador e carregue os contratos e skills indicados. O arquivo de instruções não instala nem inicia subagentes automaticamente. Em ambientes cloud, clone ou sincronize somente o cofre autorizado e use handoffs manuais se não houver suporte nativo.

```text
Atue como Studio Director. Leia AGENTS.md e o estado do projeto. Selecione o domínio e o menor conjunto de skills. Proponha um plano com critérios de aceitação, aguarde minha aprovação antes de mudanças relevantes e registre as evidências de QA. Use apenas ferramentas gratuitas.
```

## Fluxo supervisionado

![Fluxo de trabalho supervisionado](docs/assets/studio-workflow.svg)

O diagrama representa o processo desejado; hoje o roteamento e a recuperação local são scripts separados, e os handoffs são manuais.

## Economia de contexto e privacidade

Comece pelo índice e estado do jogo. Consulte apenas as notas relevantes, selecione skills sob demanda e compartilhe handoffs curtos. `--char-budget` limita caracteres, não tokens reais. Não há embeddings pagos nem promessa de redução percentual medida. Mantenha o cofre privado e o índice local; não coloque segredos em prompts ou no Git.

## Estrutura do projeto

```text
game-studio-pro-max/
├── AGENTS.md
├── CLAUDE.md
├── core/agents/         # 41 role contracts + registry
├── .agents/skills/      # 40 SKILL.md files
├── vault/              # Markdown / Obsidian
├── tools/              # Offline Python CLI
├── tests/              # unittest
├── docs/               # Architecture, governance, diagrams
├── README.md           # PT-BR
├── README.en.md        # EN
└── README.es.md        # ES
```

## Documentação

[PRD](docs/PRD.md) · [Arquitetura](docs/ARCHITECTURE.md) · [Política de ferramentas gratuitas](docs/FREE_TOOLS.md) · [Obsidian](docs/OBSIDIAN.md) · [Roteamento](docs/DIRECTOR_WORKFLOW.md) · [Ciclo de tarefas](docs/TASK_LIFECYCLE.md) · [Fila de tarefas](docs/TASK_SCHEDULER.md) · [Checkpoints de sessão](docs/SESSION_CHECKPOINT.md) · [Otimização de contexto](docs/CONTEXT_OPTIMIZATION.md) · [Adaptadores nativos](docs/NATIVE_ADAPTERS.md) · [Antigravity](docs/ANTIGRAVITY.md) · [Studio MCP Hub](docs/STUDIO_MCP.md) · [Catálogo de ferramentas](docs/PLUGIN_REGISTRY.md) · [Advanced Game Design](docs/DESIGN_SKILLS.md) · [Professional Roles](docs/PROFESSIONAL_ROLES.md) · [Biblioteca de mecânicas e templates](docs/MECHANICS_LIBRARY.md) · [Compositor de mecânicas](docs/MECHANICS_COMPOSER.md) · [Game Design Atlas](docs/GAME_DESIGN_ATLAS.md) · [Design Anti-patterns](docs/DESIGN_ANTI_PATTERNS.md) · [Simulation Lab](docs/SIMULATION_LAB.md) · [Combat & Physics Lab](docs/COMBAT_PHYSICS_LAB.md) · [Implementation Library](docs/IMPLEMENTATION_LIBRARY.md) · [Roadmap](docs/ROADMAP.md) · [Proveniência](docs/UPSTREAM_SKILLS.md)

## Contribuições e licença

Abra uma issue ou pull request com escopo, evidências de testes e fontes. O código e os documentos originais usam licença MIT. As skills de design partem de uma pesquisa parcial sobre CandleSan, sem alegar análise integral de transcrições. A arquitetura de roteamento incorpora conceitos de Agentic Awesome Skills, com atribuição documentada.

[CandleSan](https://www.youtube.com/@candlesan) · [Agentic Awesome Skills](https://github.com/sickn33/agentic-awesome-skills/tree/main/skills/game-development) · [MIT LICENSE](LICENSE)

## Protocolo dos pilotos

[Integration Kit](docs/INTEGRATION_KIT.md) · [Protocolo dos pilotos](docs/PILOT_PROTOCOL.md)
