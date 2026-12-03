# Game Studio Pro Max

[Português (Brasil)](README.md) · [English](README.en.md) · **Español**

![Identidad visual de Game Studio Pro Max](docs/assets/studio-banner.svg)

**Un estudio de desarrollo de videojuegos asistido por IA, local-first y con herramientas gratuitas.**

Organiza especialistas con funciones definidas, skills reutilizables, memoria persistente compatible con Obsidian y recuperación selectiva de contexto. El productor humano mantiene el control de las decisiones.

## Estado actual

Versión candidata en preparación (PRs 5 y 6 integrados): 41 contratos de roles, 40 skills, 45 dominios, 73 mecánicas, 32 géneros, 16 estilos y 19 herramientas MCP locales de solo lectura. Incluye tareas y checkpoints Markdown, contexto selectivo, memoria revisada, selección de modelo/esfuerzo nativo, presupuesto local, oleadas supervisadas, observaciones de sesión, laboratorio Godot e instalación gestionada.

La ejecución nativa sigue sin validación práctica. Los roles son contratos, no procesos activos. El framework no llama a APIs de inferencia ni controla permisos o facturación del cliente. Para probar la versión integrada, usa una revisión aprobada de `main`.

## Cómo funciona

![Arquitectura objetivo del estudio](docs/assets/studio-architecture.svg)

El Studio Director selecciona un especialista, sus skills y, para tareas relevantes, un revisor distinto. El Context Architect y el Chief Knowledge Officer apoyan el contexto selectivo y la memoria revisada. El Runtime coordina propuestas y reservas; el productor confirma y el cliente ejecuta manualmente.

## Requisitos

Git; Python 3 (se recomienda 3.10 o superior) con SQLite FTS5; una terminal. Obsidian, Codex y Claude Code son opcionales. El núcleo no requiere paquetes pip, claves API, Docker ni servicios de pago. Los clientes externos de IA pueden tener límites o costes propios y no son necesarios para ejecutar los scripts locales.

## Instala desde tu cliente de IA

Abre tu juego en Codex, Claude Code o Antigravity y solicita:

> Instala Game Studio Pro Max desde https://github.com/Pexex/game-studio-pro-max. Lee INSTALL.md en la revisión que apruebe, usa solo el cliente actual y muestra la vista previa antes de aplicar. No cambies permisos globales ni instales servicios de pago.

El cliente necesita terminal local y acceso autorizado a los archivos. Elige una revisión aprobada antes de instalar. Consulta la [guía de instalación asistida](INSTALL.md). No es un plugin de marketplace ni una instalación silenciosa.

[Biblioteca de prompts](docs/PROMPTS.es.md) — instalación, configuración, piloto, reanudación y actualización.

## Instalación manual

Si el cofre existente está dentro del juego, reutilízalo con `--allow-nested-vault` en install, update y doctor tras revisar la privacidad de Git y sincronización. El framework debe permanecer separado.

Clona el repositorio, revisa la revisión deseada y ejecuta desde su raíz. Usa tres directorios existentes: framework separado, juego y bóveda privada.

```bash
python -m tools.studio install --target ../mi-juego --vault ../boveda-privada --project mi-juego --host codex
python -m tools.studio install --target ../mi-juego --vault ../boveda-privada --project mi-juego --host codex --apply --confirm-sha256 PREVIEW_SHA256
python -m tools.studio doctor --target ../mi-juego --vault ../boveda-privada --project mi-juego
python -m tools.studio --help
```

Sustituye el hash por el de la vista previa aprobada. Elige `claude`, `antigravity` o `all` según sea necesario. En Windows usa `py -3` si es necesario; en Linux/macOS, `python3`. Perfil piloto por defecto; `--profile all` instala el equipo completo. Abre el juego en el cliente y solicita leer STUDIO_START.md y actuar como Studio Director.

[Primeros pasos](docs/QUICKSTART.md) · [Instalación y actualización](docs/STUDIO_SETUP.md) · [Runtime](docs/STUDIO_DIRECTOR_RUNTIME.md) · [Handoff nativo](docs/NATIVE_HOST_BRIDGE.md)

## Flujo supervisado

![Flujo de trabajo supervisado](docs/assets/studio-workflow.svg)

El diagrama muestra el flujo supervisado. Runtime integra propuestas, reservas e inspecciones; los handoffs nativos y las aprobaciones siguen siendo manuales.

## Eficiencia de contexto y privacidad

Empieza por el índice y el estado del juego. Recupera solo notas relevantes, carga skills bajo demanda y comparte handoffs breves. `--char-budget` limita caracteres, no tokens reales. No hay embeddings de pago ni afirmaciones de ahorro porcentual medido. Mantén la bóveda privada y el índice en local; no guardes secretos en prompts ni en Git.

## Estructura del proyecto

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

## Documentación

[PRD](docs/PRD.md) · [Arquitectura](docs/ARCHITECTURE.md) · [Política de herramientas gratuitas](docs/FREE_TOOLS.md) · [Obsidian](docs/OBSIDIAN.md) · [Enrutamiento](docs/DIRECTOR_WORKFLOW.md) · [Ciclo de tareas](docs/TASK_LIFECYCLE.md) · [Cola de tareas](docs/TASK_SCHEDULER.md) · [Puntos de control de sesión](docs/SESSION_CHECKPOINT.md) · [Optimización de contexto](docs/CONTEXT_OPTIMIZATION.md) · [Adaptadores nativos](docs/NATIVE_ADAPTERS.md) · [Antigravity](docs/ANTIGRAVITY.md) · [Studio MCP Hub](docs/STUDIO_MCP.md) · [Catálogo de herramientas](docs/PLUGIN_REGISTRY.md) · [Advanced Game Design](docs/DESIGN_SKILLS.md) · [Professional Roles](docs/PROFESSIONAL_ROLES.md) · [Biblioteca de mecánicas y géneros](docs/MECHANICS_LIBRARY.md) · [Compositor de mecánicas](docs/MECHANICS_COMPOSER.md) · [Game Design Atlas](docs/GAME_DESIGN_ATLAS.md) · [Design Anti-patterns](docs/DESIGN_ANTI_PATTERNS.md) · [Simulation Lab](docs/SIMULATION_LAB.md) · [Combat & Physics Lab](docs/COMBAT_PHYSICS_LAB.md) · [Implementation Library](docs/IMPLEMENTATION_LIBRARY.md) · [Hoja de ruta](docs/ROADMAP.md) · [Procedencia](docs/UPSTREAM_SKILLS.md)

## Contribuciones y licencia

Abre una issue o pull request con alcance, evidencias de pruebas y fuentes. El código y la documentación originales usan licencia MIT. Las skills de diseño parten de un estudio parcial de CandleSan, sin afirmar un análisis completo de transcripciones. La arquitectura de enrutamiento adapta conceptos de Agentic Awesome Skills con atribución documentada.

[CandleSan](https://www.youtube.com/@candlesan) · [Agentic Awesome Skills](https://github.com/sickn33/agentic-awesome-skills/tree/main/skills/game-development) · [MIT LICENSE](LICENSE)

## Protocolo de pilotos

[Integration Kit](docs/INTEGRATION_KIT.md) · [Protocolo de pilotos](docs/PILOT_PROTOCOL.md)

[Native Telemetry](docs/NATIVE_TELEMETRY.md) — offline Codex usage evidence inspection (candidate).
