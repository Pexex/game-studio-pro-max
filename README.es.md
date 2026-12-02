# Game Studio Pro Max

[Português (Brasil)](README.md) · [English](README.en.md) · **Español**

![Identidad visual de Game Studio Pro Max](docs/assets/studio-banner.svg)

**Un estudio de desarrollo de videojuegos asistido por IA, local-first y con herramientas gratuitas.**

Organiza especialistas con funciones definidas, skills reutilizables, memoria persistente compatible con Obsidian y recuperación selectiva de contexto. El productor humano mantiene el control de las decisiones.

## Estado actual

MVP inicial: 41 contratos de roles (no son agentes en ejecución), 40 skills y enrutamiento determinista en 45 dominios. Búsqueda textual local con SQLite FTS5 y generación de paquetes de contexto. El ciclo de tareas local en Markdown registra aprobaciones, entregas y revisiones mediante CLI. La orquestación nativa, MCP y la sincronización concurrente siguen en desarrollo. La cola local ordena prioridades y bloquea tareas con dependencias pendientes. Los checkpoints locales conservan resúmenes, decisiones y evidencias; al reanudar detectan cambios en la tarea y consultan los bloqueos actuales. El motor de contexto añade un catálogo ligero de skills, presupuesto en caracteres, manifiesto de fuentes, deduplicación y comparación de versiones. El instalador genera agentes nativos y skills seleccionadas por proyecto para Codex y Claude Code; la ejecución en los clientes aún requiere validación. Studio MCP Hub ofrece herramientas locales de solo lectura para consultar tareas, checkpoints, skills y notas de un proyecto. No realiza llamadas de inferencia. Studio Plugin Registry recomienda herramientas por cargo y capacidad, comprueba su disponibilidad local y mantiene las integraciones externas deshabilitadas por defecto. Los 41 cargos tienen contratos especializados; la sesión principal coordina los otros 40 mediante rutas explícitas. Biblioteca de 73 mecánicas reutilizables y 32 plantillas por género, con equipos y pruebas sugeridas. Mechanics Composer combina patrones, señala dependencias y preguntas de revisión, y genera un borrador de GDD. La biblioteca ampliada contiene 73 mecánicas, 32 plantillas de género y 16 estilos de experiencia. Game Design Atlas consulta metadatos paginados; el Composer combina varios géneros, registra el origen de las mecánicas e incluye principios y alertas de estilos. La biblioteca de anti-patrones ofrece 16 fichas de revisión; Simulation Lab incluye tres modelos deterministas de combate, resistencia y economía. Simulation Lab incluye seis modelos y análisis de sensibilidad de un parámetro, con loot ponderado y pity, progresión y cooldown. El laboratorio avanzado compara configuraciones de combate y calcula trayectorias ideales con comprobación de paso sobre la red. La biblioteca de implementación incluye un primer paquete candidato para Godot con cinco componentes GDScript, demo de entrenamiento y verificaciones headless aún no ejecutadas. La biblioteca de implementación incluye nueve componentes candidatos para Godot, con plataformas e inventario.

Para probar las novedades de este PR antes de integrarlo, utiliza `git switch feat/godot-platformer-inventory`.

El framework usa la inteligencia y los subagentes nativos del cliente elegido. No realiza llamadas directas a APIs de inferencia, no requiere claves de modelos ni incluye un servidor de IA propio. El instalador también genera configuraciones nativas de Antigravity sin iniciar el cliente. La ejecución real en los tres entornos aún requiere validación.

## Cómo funciona

![Arquitectura objetivo del estudio](docs/assets/studio-architecture.svg)

El Studio Director selecciona un especialista, sus skills y, para tareas relevantes, un revisor distinto. El Context Architect y el Chief Knowledge Officer son funciones de apoyo previstas para el contexto y la memoria; el flujo automatizado completo aún no está implementado.

## Requisitos

Git; Python 3 (se recomienda 3.10 o superior) con SQLite FTS5; una terminal. Obsidian, Codex y Claude Code son opcionales. El núcleo no requiere paquetes pip, claves API, Docker ni servicios de pago. Los clientes externos de IA pueden tener límites o costes propios y no son necesarios para ejecutar los scripts locales.

## Instalación

```bash
git clone https://github.com/Pexex/game-studio-pro-max.git
cd game-studio-pro-max
```

En Windows utiliza `py -3` en lugar de `python` si es necesario. En Linux/macOS utiliza `python3` si `python` no está disponible. Ejecuta los comandos desde la raíz del repositorio.

Clona el repositorio y utiliza la rama principal. El instalador funciona localmente sin llamadas a modelos.

Comprueba que la versión de SQLite de Python admite FTS5:

```bash
python -c "import sqlite3; c=sqlite3.connect(':memory:'); c.execute('CREATE VIRTUAL TABLE t USING fts5(content)'); print('FTS5 OK')"
python -m unittest discover -s tests -v
```

## Primeros pasos

1. **Prepara la bóveda.** Abre `vault/` como bóveda en Obsidian (opcional). Para un juego privado, crea una bóveda separada y copia `vault/08-Templates/Project-State.md` y las demás plantillas. Nunca publiques datos privados en el repositorio público.

2. **Indexa y recupera contexto.** Los ejemplos utilizan la bóveda de muestra del repositorio; el índice local se guarda en `.cache/`.

```bash
python tools/studio_context.py index vault
python tools/studio_context.py search "project"
python tools/studio_context.py pack "project" --char-budget 1800
```

3. **Planifica una tarea.** El enrutador devuelve JSON con responsable, skills, rutas, revisor (si se solicita) y estado `proposed`.

```bash
python tools/studio_director.py "Prototipar el saque de tenis playa" --domain 3d --acceptance "Movimiento y colisión reproducibles" --material
```

4. **Ejecuta con supervisión.** Revisa el plan, aprueba los cambios relevantes, carga solo los archivos indicados, realiza la tarea y registra las pruebas. Utiliza `vault/08-Templates/Handoff.md` y `Decision.md` para compartir decisiones.

## Uso en Codex, Claude Code y Antigravity

Para instalar en tu juego, sustituye `../my-game` por la carpeta existente del proyecto. Previsualiza los cambios y luego aplícalos:

```bash
python -m tools.studio_install detect
python -m tools.studio_install install --host all --target ../my-game
python -m tools.studio_install install --host all --target ../my-game --apply
```

Abre el proyecto de destino y solicita al cliente leer `STUDIO_START.md` y actuar como Studio Director. El instalador no modifica permisos ni ejecuta modelos.

Abre el repositorio en tu cliente y pídele que lea `AGENTS.md` (Codex) o `CLAUDE.md` (Claude Code), la visión del juego y su estado actual. Usa el enrutador y carga los contratos y skills seleccionados. El archivo de instrucciones no instala ni inicia subagentes automáticamente. En entornos cloud, clona o sincroniza únicamente la bóveda autorizada y utiliza handoffs manuales si no hay soporte nativo.

```text
Actúa como Studio Director. Lee AGENTS.md y el estado del proyecto. Selecciona un dominio y el conjunto mínimo de skills relevantes. Propón un plan con criterios de aceptación, espera mi aprobación antes de cambios relevantes y registra evidencias de QA. Utiliza solo herramientas gratuitas.
```

## Flujo supervisado

![Flujo de trabajo supervisado](docs/assets/studio-workflow.svg)

El diagrama muestra el proceso previsto; actualmente el enrutamiento y la recuperación local son scripts separados y los handoffs son manuales.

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
