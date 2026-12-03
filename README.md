# Game Studio Pro Max

**Português (Brasil)** · [English](README.en.md) · [Español](README.es.md)

![Identidade visual Game Studio Pro Max](docs/assets/studio-banner.svg)

**Um estúdio de desenvolvimento de jogos assistido por IA, local-first e com ferramentas gratuitas.**

Organize especialistas com cargos definidos, skills reutilizáveis, memória persistente compatível com Obsidian e recuperação seletiva de contexto. O produtor humano mantém o controle das decisões.

## Estado atual

Versão candidata em preparação (PRs 5 e 6 integrados): 41 contratos de agentes, 40 skills, 45 domínios, 73 mecânicas, 32 gêneros, 16 estilos e 19 ferramentas MCP locais de somente leitura. Inclui tarefas e checkpoints Markdown, contexto seletivo, memória revisada, seleção de modelo/esforço por cliente, orçamento local, ondas supervisionadas, observações de sessão, laboratório Godot e instalação gerenciada.

A execução nativa continua sem validação prática. Os agentes são contratos, não processos em execução. O framework não chama APIs de inferência nem controla permissões ou cobrança do cliente. Para experimentar a versão integrada, use uma revisão aprovada da `main`.

## Como funciona

![Arquitetura pretendida do estúdio](docs/assets/studio-architecture.svg)

O Studio Director seleciona um especialista, suas skills e, para tarefas materiais, um revisor distinto. O Context Architect e o Chief Knowledge Officer apoiam a seleção de contexto e a memória revisada. O Runtime coordena propostas e reservas; o produtor confirma e o cliente executa manualmente.

## Pré-requisitos

Git; Python 3 (recomendado 3.10 ou superior) com SQLite FTS5; terminal. Obsidian é opcional, assim como Codex ou Claude Code. O núcleo não exige pip, chave de API, Docker nem serviço pago. Clientes de IA externos podem ter limites ou custos próprios: não são necessários para executar os scripts locais.

## Instalação pelo próprio cliente de IA

Abra seu projeto no Codex, Claude Code ou Antigravity e envie:

> Instale o Game Studio Pro Max de https://github.com/Pexex/game-studio-pro-max. Leia INSTALL.md na revisão que eu aprovar, use apenas o cliente atual e me mostre a prévia antes de aplicar. Não altere permissões globais nem instale serviços pagos.

O cliente precisa ter terminal e acesso autorizado aos arquivos locais. Escolha uma revisão aprovada antes de instalar. Veja [guia de instalação assistida](INSTALL.md). Não é um plugin de marketplace nem uma instalação silenciosa.

[Biblioteca de prompts](docs/PROMPTS.md) — instalação, configuração, piloto, retomada e atualização.

## Instalação manual

Clone o repositório, revise a revisão desejada e execute na raiz do checkout. Use três pastas existentes: framework separado, jogo e cofre privado. Um cofre existente dentro do jogo pode ser reutilizado com `--allow-nested-vault` em install, update e doctor, após revisar privacidade no Git e na sincronização. Não é necessário criar outro cofre.

```bash
python -m tools.studio install --target ../meu-jogo --vault ../meu-cofre --project meu-jogo --host codex
python -m tools.studio install --target ../meu-jogo --vault ../meu-cofre --project meu-jogo --host codex --apply --confirm-sha256 PREVIEW_SHA256
python -m tools.studio doctor --target ../meu-jogo --vault ../meu-cofre --project meu-jogo
python -m tools.studio --help
```

Substitua o hash pela prévia aprovada. Use `claude`, `antigravity` ou `all` conforme necessário. No Windows, `py -3` pode substituir `python`; no Linux/macOS, `python3`. Perfil piloto por padrão; `--profile all` instala a equipe completa. Abra o jogo no cliente e solicite que leia STUDIO_START.md e atue como Studio Director.

[Primeiros passos](docs/QUICKSTART.md) · [Instalação e atualização](docs/STUDIO_SETUP.md) · [Runtime](docs/STUDIO_DIRECTOR_RUNTIME.md) · [Handoff nativo](docs/NATIVE_HOST_BRIDGE.md)

## Fluxo supervisionado

![Fluxo de trabalho supervisionado](docs/assets/studio-workflow.svg)

O diagrama representa o fluxo supervisionado. As propostas, reservas e inspeções são integradas pelo Runtime; o handoff nativo e a aprovação continuam manuais.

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

[Native Telemetry](docs/NATIVE_TELEMETRY.md) — offline Codex usage evidence inspection (candidate).
