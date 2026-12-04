# Biblioteca de prompts — Game Studio Pro Max

[Português](PROMPTS.md) · [English](PROMPTS.en.md) · [Español](PROMPTS.es.md)

Copia un bloque por etapa en el cliente de IA local autorizado. Sustituye los campos entre corchetes por valores aprobados. Los prompts no conceden permisos ni prueban ejecución; sigue el protocolo oficial. Usa pilot por defecto; all es opcional. Usa solo el cliente actual y herramientas gratuitas, respetando los límites de suscripción.

## 1. Instalación asistida

```text
Instala Game Studio Pro Max desde https://github.com/Pexex/game-studio-pro-max en la revisión que apruebe. Lee INSTALL.md. Identifica el cliente actual, raíz del juego, identificador del proyecto, bóveda existente y checkout externo del framework. Usa pilot, o all si lo solicito. Conserva archivos y configuración, no habilites escritura sin aprobación ni uses APIs de pago. Muestra la vista previa y preview_sha256; espera aprobación antes de aplicar con el digest exacto. Ejecuta doctor e informa códigos de salida, conflictos y limitaciones. No cambies el código del juego.
```

## 2. Reutilizar la bóveda existente

```text
Reutiliza la bóveda Obsidian existente. No crees otra, ni muevas, renombres, copies o sobrescribas notas o configuración. Si está estrictamente dentro del juego, revisa la exposición en Git y sincronización, solicita consentimiento explícito y usa --allow-nested-vault en install, update y doctor. Mantén separado el framework. Propón enlaces de State.md a índices, decisiones, pendientes e historial de regresiones; no sustituyas un State.md existente. Usa rutas relativas de notas como fuentes explícitas de contexto. Compara hashes antes y después si está autorizado. Informa cambios y limitaciones.
```

## 3. Configuración operativa

```text
Lee STUDIO_START.md, docs/NATIVE_MODEL_DISCOVERY.md, docs/TOKEN_GOVERNOR.md y docs/STUDIO_DIRECTOR_RUNTIME.md en la revisión instalada. Actúa como Studio Director. Identifica modelos y niveles de razonamiento observados: en Codex usa discover-codex si está autorizado; en otros importa el selector observado según la documentación. No inventes identificadores, derechos de uso, costes o métricas. Propón perfiles T0–T4 y política de pares autorizados, priorizando suficiencia y coste relativo; pide aprobación antes de escribir. Propón presupuesto acumulado por proyecto, tarea, rol e intento con reserva para revisión, sin cifras supuestas ni reinicio automático. Guarda catálogo, política y registro de forma privada según la documentación. Ejecuta doctor con los archivos aprobados, informa pendientes y distingue metadatos de ejecución validada. No inicies tareas ni modifiques el juego.
```

## 4. Evaluación inicial del juego

```text
Actúa como Studio Director. Revisa de forma autorizada y limitada la arquitectura, tecnologías, estado y mecánicas. Usa State.md y solo notas relevantes. Selecciona el equipo mínimo y skills suficientes; identifica riesgos y oportunidades y propone un backlog priorizado con criterios de aceptación. Distingue recomendaciones de delegaciones reales; no simules agentes como procesos activos. No modifiques código, reserves ni ejecutes trabajo sin aprobación.
```

## 5. Primer piloto controlado

```text
Lee docs/PILOT_PROTOCOL.md y docs/STUDIO_DIRECTOR_RUNTIME.md. Propón una tarea pequeña [objetivo], línea base, alcance, criterios de aceptación, responsable y revisor distinto. Usa copia/worktree desechable para cambios. Presenta fuentes de contexto, modelo/esfuerzo observado y autorizado, presupuesto y vista previa del paquete/oleada; espera aprobación. Reserva solo tras aprobación y controles de admisión. Si no se puede delegar o aplicar ajustes nativos, informa el bloqueo y ofrece traspaso manual explícito. Registra evidencias, pruebas, revisión independiente y discrepancias; confirma que la sesión terminó antes de liquidar la reserva. Usa consumo real por intento solo si es observable; si no, déjalo desconocido. Sin merge, despliegue o aceptación automáticos.
```

## 6. Reanudar sesión

```text
Lee STUDIO_START.md, State.md y checkpoint relevante. Revalida revisión del juego, tarea, dependencias, permisos, catálogo/política y reservas pendientes. Resume hechos, decisiones, bloqueos y siguiente paso; no trates un checkpoint como aprobación vigente. No cargues toda la bóveda. Solicita aprobación para nuevas acciones materiales y evita repetir trabajo comprobado.
```

## 7. Actualizar el framework

```text
Verifica origen y revisión del checkout externo. Propón revisión de destino y espera aprobación; no hagas reset ni sobrescribas cambios locales. Genera vista previa de update con --allow-nested-vault si corresponde y conserva la selección existente. No apliques con conflictos o reservas activas. Muestra el digest y espera aprobación; aplica con --confirm-sha256, ejecuta doctor y compara integridad. No borres archivos retirados ni cambies el juego.
```

## 8. Informar fallo o resultado del piloto

```text
Registra revisión del framework, cliente, plataforma, perfil, comando anonimizado, código de salida, resultado esperado/observado, recuento de archivos, pruebas, bloqueos y evidencias. Separa configuración, instalación, delegación real, calidad y consumo de tokens. Indica lo no verificado. Elimina nombres de cuenta, rutas privadas, contenido del juego, secretos y datos de sesión antes de compartir públicamente. No afirmes ahorros de tokens sin comparación válida.
```

## 9. Calibrar delegación, razonamiento y presupuesto

```text
Actúa como Studio Director. Audita los registros privados del piloto completado sin repetir delegaciones. Distingue agente instalado, sesión nativa ejecutada, modelo/esfuerzo solicitado, ajustes efectivos comprobados y consumo por intento observado. Marca como desconocido lo que no pueda verificarse. Compara reservas, importes contabilizados por falta de telemetría y consumo medido; incluye intentos, revisiones y sobrecarga del coordinador cuando sea observable, sin convertir caracteres en tokens reales. Comprueba aprobación explícita de cambios de política y reservas de revisión. No borres el registro, liberes contabilización histórica sin mecanismo documentado ni cambies presupuestos o rangos automáticamente.

Propón un experimento limitado de solo lectura con una tarea real pequeña, criterios objetivos, un especialista y un revisor distinto. Selecciona candidatos observados y autorizados de menor capacidad suficiente; explica elección, escalada y coste relativo sin deducir capacidad de los nombres. Para comparar pares, conserva línea base, contexto, criterios, cliente y herramientas equivalentes, aísla sesiones y usa la misma rúbrica. Si no se observan ajustes efectivos o tokens, limita las conclusiones a calidad, evidencias y volumen de contexto; no afirmes ahorros de tokens. Presenta presupuesto incremental propuesto, vistas previas, reservas de revisión y condiciones de parada. Espera aprobación antes de cambiar política, reservar o ejecutar. Registra resultados en privado; no hagas merge ni modifiques el juego.
```

## 10. Inspeccionar telemetría nativa

```text
Usa herramientas deterministas locales para preparar una exportación privada de notificaciones de uso Codex v2 de un único dispatch e hilo, según docs/NATIVE_TELEMETRY.md y el protocolo instalado. Registra línea base observada, versión, alcance y cierre; no inventes datos. Ejecuta telemetry inspect-codex, compara incrementos y acumulados, informa lagunas y conserva fuente e informe privados. No cambies registro, política ni juego, no inicies agentes ni infieras costes o ahorro de tokens.
```

## 11. Conciliar consumo histórico

```text
Usa una exportación privada completa de un único hilo y dispatch según docs/NATIVE_TELEMETRY.md y docs/TOKEN_GOVERNOR.md. Confirma atribución exclusiva, línea base, cierre y ausencia de reservas pendientes. Previsualiza budget reconcile; muestra saldo anterior y posterior, evidencias y digest. No cambies política, borres historial ni inicies agentes. Espera aprobación específica del productor antes de aplicar con digest exacto y referencia privada. Verifica informe e integridad; registra excesos completos sin confundir corrección con facturación o límite nativo.
```

## 12. Gobernar cambios de presupuesto

```text
Inspecciona budget policy y el informe del Governor. Si es legado, propone primero adoptar los valores actuales sin ratificar cambios históricos. Luego prepara una propuesta privada schema 1 con justificación, valores anteriores y posteriores, saldo e impacto sobre la reserva de revisión. Previsualiza; espera aprobación específica del productor y usa digest exacto y referencia única. No edites policy.json manualmente, reinicies registro, inicies agentes ni apliques sin aprobación. Informa limitaciones de autenticación y conserva copias privadas.
```

## 13. Ejecutar operaciones deterministas T0

```text
Antes de solicitar inferencia nativa, clasifica el trabajo. Consulta docs/DETERMINISTIC_EXECUTOR.md y usa python -m tools.studio t0 para operaciones soportadas con entradas privadas autorizadas y alcance explícito. Mantén hashes, estado de solo lectura, presupuesto, telemetría y validación estructural en el controlador. Entrega solo el brief compacto y evidencias necesarias. Validación estructural no es aceptación. No ejecutes comandos arbitrarios generados, cambies estado o política ni inicies agentes sin aprobación. Informa bloqueos.
```

## 14. Gobernar el contexto del especialista

```text
Consulta docs/CONTEXT_GOVERNOR.md. Propón context_limits por tarea según perfil y evidencias necesarias. Muestra vista previa compacta con caracteres, bytes, fuentes obligatorias/opcionales y digest del brief completo. No reserves si se superan límites; no elimines evidencias obligatorias ni aumentes límites automáticamente. Tras aprobación usa solo el brief compacto, verifica tamaño y digest e inspecciona resultado sin truncar. Separa tamaño del framework, sobrecarga nativa desconocida y tokens medidos. No inicies agentes sin autorización.
```

## 15. Diagnosticar exposición de herramientas

```text
Consulta docs/TOOL_EXPOSURE.md e inspecciona solo la versión instalada, configuración autorizada y registros existentes del cliente actual. Identifica herramientas internas, MCP y plugins, alcance global/proyecto/agente/invocación, nombres y volumen serializado observable. Distingue ocultar schemas de denegar ejecución. Usa mcp --describe-tools para previsualizar subconjuntos; no inicies servidor ni agentes. Propón aislamiento sin afectar al controlador ni perder evidencias. No cambies configuración, juego, registro o permisos, no uses APIs de pago ni expongas datos privados. Marca controles no comprobados como desconocidos.
```

## 16. Evaluar límites de ejecución nativa

```text
Antes de una prueba práctica, confirma la revisión aprobada del framework y usa el prompt de actualización, vista previa, aprobación y Doctor. Renueva catálogo caducado mediante descubrimiento real sin modificar política ni fechas. Consulta docs/NATIVE_EXECUTION_MONITOR.md. Prueba el núcleo en fixture sintética desechable, con reserva e hilo simulados, límites explícitos y digest revisado. Evalúa contadores acumulados, lagunas, reloj, excesos, decisiones de parada y confirmación simulada. No inicies agentes, envíes interrupciones reales, cambies registro/política del proyecto ni declares monitorización nativa validada. Informa requisitos pendientes.
```

## 17. Preparar calibración controlada

```text
Confirma la revisión aprobada y sigue actualización, vista previa, aprobación y Doctor antes de pruebas prácticas. Consulta docs/MODEL_CALIBRATION.md. Define casos equivalentes, criterios obligatorios, controles congelados y un eje de comparación. Ejecuta calibration plan y muestra digest, orden, alcance, límites, evaluación y condiciones de parada. Usa solo registros sintéticos para probar calibration report sin inferencia. En pruebas futuras incluye todos los intentos, fallos, consumo de coordinación/revisión/evaluación y métricas desconocidas; no promociones candidatos automáticamente. No inicies agentes ni cambies presupuesto, registro, políticas o juego sin autorización específica.
```

## 18. Preparar benchmark público

```text
Actualiza el checkout externo a la revisión main aprobada explícitamente, conserva instalación/bóveda/registro, presenta vista previa y espera aprobación antes de aplicar; ejecuta Doctor y renueva catálogo caducado por descubrimiento real. Consulta docs/PUBLIC_BENCHMARK.md. Ejecuta pruebas offline, lista cinco casos y prepara especificación/plan de calibración con controles congelados. Propón solo el primer par (agente convencional frente a flujo revisado), sesiones aisladas, mismo caso/modelo/esfuerzo del responsable, presupuesto total con coordinación y revisión, telemetría y parada explícitas. No inicies inferencia sin aprobación específica. No entregues respuestas de referencia, uses datos privados/APIs de pago ni cambies juego/registro/política. Informa límites de aislamiento, contaminación pública e interrupción. Tras aprobación futura registra resultados y fallos; un par no permite promoción.
```

## 19. Elegir estrategia híbrida

```text
Consulta docs/ADAPTIVE_DELEGATION.md antes de reservar o delegar. Revisa la tarea registrada, criterios, riesgo y revisión exigida. Propón estimaciones de coste incremental total (responsable, coordinación y revisión), con evidencias y desconocidos explícitos. Usa delegation con entradas privadas autorizadas. Prefiere T0 cuando cubra la operación; considera directo, especialista virtual, delegado o estudio según capacidad y presupuesto. No confundas especialización virtual con revisión independiente ni eludas presupuesto mediante la sesión actual. Si no hay contabilización o interrupción real, informa el bloqueo. No inicies agentes ni cambies tareas, políticas o registro sin autorización específica.
```

## 20. Contabilizar intervalo de sesión reutilizada

```text
Antes de pruebas confirma el commit aprobado y sigue actualización, vista previa, aprobación y Doctor. Consulta docs/SESSION_ACCOUNTING.md. En fixture desechable selecciona contadores acumulados antes/después de turnos cerrados, alcance disjunto confirmado y evidencias completas. Usa budget session-reconcile para vista previa; aplica solo a la fixture tras aprobación específica del digest. Prueba intervalos adyacentes, solapamientos, turnos repetidos, lagunas y consumo desconocido. No confundas cierre de turno con cierre de sesión; no modifiques registro real ni inicies inferencia. Informa límites de atribución e integración nativa.
```

## 21. Validar controlador offline

```text
Confirma commit aprobado, sigue actualización, vista previa, aprobación y Doctor. Consulta docs/NATIVE_EXECUTION_CONTROLLER.md. Usa reserva sintética desechable y controller bind/replay; simula eventos, silencio, interrupción, confirmación terminal, contadores finales y consumo tardío. Confirma que no se transmitió ninguna petición nativa ni cambió el registro real. Inspecciona interfaz instalada solo mediante documentación/schema local, sin iniciar turnos, cambiar permisos ni usar APIs de pago. Informa si transporte autorizado y aislado puede entregar eventos y confirmar cierre; no declares integración real validada.
```

## 22. Validar transporte Codex sin inferencia

```text
Confirma revisión aprobada, sigue actualización, vista previa, aprobación y Doctor. Consulta docs/CODEX_NATIVE_TRANSPORT.md. Ejecuta pruebas locales con canales sintéticos y proceso Python. Verifica límites, silencio, petición única, respuesta, evento terminal y fallos. No conectes Desktop, inicies Codex o turnos, apruebes automáticamente ni cambies registro/configuración. Informa requisitos pendientes de inicialización y cierre real.
```

[INSTALL.md](../INSTALL.md) · [Quickstart](QUICKSTART.md) · [Pilot protocol](PILOT_PROTOCOL.md)
