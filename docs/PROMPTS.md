# Biblioteca de prompts — Game Studio Pro Max

[Português](PROMPTS.md) · [English](PROMPTS.en.md) · [Español](PROMPTS.es.md)

Copie um bloco por etapa no cliente de IA que tem acesso autorizado ao projeto. Substitua os campos entre colchetes por valores aprovados. Os prompts não concedem permissões, não provam execução e não substituem o protocolo oficial. Escolha o perfil pilot por padrão; all é opcional. Use somente o cliente atual e ferramentas gratuitas, respeitando os limites da assinatura.

## 1. Instalação assistida

```text
Instale o Game Studio Pro Max de https://github.com/Pexex/game-studio-pro-max na revisão que eu aprovar. Leia INSTALL.md. Identifique o cliente atual, raiz do jogo, slug do projeto, cofre existente e checkout externo do framework. Use o perfil pilot, ou all se eu solicitar. Preserve arquivos e configurações, não habilite escrita dos agentes sem autorização e não utilize APIs pagas. Mostre a prévia e o preview_sha256; aguarde minha aprovação antes de aplicar com o digest exato. Execute doctor e informe os códigos de saída, conflitos e limitações. Não altere o código do jogo.
```

## 2. Reutilizar cofre existente

```text
Reutilize o cofre Obsidian existente. Não crie outro cofre, não mova, renomeie, copie ou sobrescreva notas ou configurações. Se ele estiver estritamente dentro do jogo, verifique a exposição no Git e na sincronização, peça autorização explícita e use --allow-nested-vault no install, update e doctor. Mantenha o framework separado. Proponha links da State.md para os índices, decisões, pendências e histórico já existentes; não substitua uma State.md existente. Use os caminhos relativos das notas como fontes explícitas de contexto. Compare hashes dos arquivos existentes antes e depois, se autorizado. Informe alterações e limitações.
```

## 3. Configuração operacional

```text
Leia STUDIO_START.md, docs/NATIVE_MODEL_DISCOVERY.md, docs/TOKEN_GOVERNOR.md e docs/STUDIO_DIRECTOR_RUNTIME.md na revisão instalada. Atue como Studio Director. Identifique modelos e esforços observados no cliente atual: no Codex, use discover-codex se autorizado; nos demais, importe o seletor observado conforme a documentação. Não invente identificadores, direitos de uso, custos ou métricas. Proponha mapeamento dos perfis T0–T4 e política de pares autorizados, priorizando suficiência e custo relativo; peça aprovação antes de gravar. Proponha orçamento cumulativo por projeto, tarefa, função e tentativa com reserva para revisão, sem valores presumidos ou reset automático. Guarde catálogo, política e ledger em local privado conforme a documentação. Execute doctor com os arquivos aprovados, informe pendências e diferencie metadados de execução validada. Não inicie tarefas nem altere o jogo.
```

## 4. Diagnóstico inicial do jogo

```text
Atue como Studio Director. Faça uma leitura autorizada e limitada da arquitetura, tecnologias, estado e mecânicas do projeto. Utilize o State.md e somente as notas necessárias. Selecione a menor equipe e skills suficientes; identifique riscos, inconsistências, oportunidades e proponha backlog priorizado com critérios de aceitação. Diferencie recomendações de delegações realmente executadas; não simule agentes como se fossem processos reais. Não altere código, não reserve nem execute trabalho sem aprovação.
```

## 5. Primeiro piloto controlado

```text
Leia docs/PILOT_PROTOCOL.md e docs/STUDIO_DIRECTOR_RUNTIME.md. Proponha uma tarefa pequena [objetivo], com baseline, escopo, critérios de aceitação, especialista e revisor distinto. Use uma cópia/worktree descartável quando houver edição. Apresente fontes de contexto, modelo/esforço observado e autorizado, orçamento e prévia do pacote/onda; aguarde aprovação. Reserve somente após aprovação e verificação de capacidade. Se o cliente não puder delegar ou aplicar as configurações, informe o bloqueio e ofereça handoff manual explícito. Registre evidências, testes, revisão independente e discrepâncias; confirme que a sessão nativa terminou antes de liquidar a reserva. Use consumo real por tentativa somente se observável, senão deixe desconhecido. Não faça merge, deploy ou aceite automático.
```

## 6. Retomar sessão

```text
Leia STUDIO_START.md, State.md e o checkpoint relevante. Revalide revisão do jogo, tarefa, dependências, permissões, catálogo/política e reservas pendentes. Resuma fatos, decisões, bloqueios e próximo passo; não trate o checkpoint como aprovação vigente. Não carregue o cofre inteiro. Solicite aprovação para novas ações materiais e não repita trabalho já comprovado.
```

## 7. Atualizar o framework

```text
Verifique a origem e revisão atual do checkout externo. Proponha a revisão de destino e aguarde aprovação; não faça reset ou sobrescreva alterações locais. Execute update em prévia, com --allow-nested-vault se aplicável, e preserve a seleção existente. Não aplique se houver conflito ou reserva ativa. Mostre o digest e aguarde aprovação; aplique com --confirm-sha256, execute doctor e compare integridade. Não exclua arquivos retirados nem altere o jogo.
```

## 8. Relatar falha ou resultado do piloto

```text
Registre revisão do framework, host, plataforma, perfil, comando sanitizado, código de saída, resultado esperado/observado, contagens de arquivos, testes, bloqueios e evidências disponíveis. Separe configuração, instalação, delegação real, qualidade e consumo de tokens. Informe o que não foi verificado. Remova nomes de conta, caminhos privados, conteúdo do jogo, segredos e dados de sessão antes de compartilhar no repositório público. Não alegue economia de tokens sem comparação válida.
```

## 9. Calibração de delegação, raciocínio e orçamento

```text
Atue como Studio Director. Audite os registros privados do piloto já concluído sem repetir as delegações. Distinga agente instalado, sessão nativa realmente executada, modelo/esforço solicitado, configuração efetiva comprovada e consumo por tentativa observado. Marque como desconhecido o que não puder verificar. Compare os valores reservados, contabilizados por falta de telemetria e efetivamente medidos; inclua tentativas, revisões e overhead do coordenador quando observável, sem transformar caracteres em tokens reais. Verifique se mudanças de política e reservas de revisão tiveram aprovação explícita. Não apague o ledger, não libere contabilização histórica sem mecanismo documentado e não altere o orçamento ou os ranks automaticamente.

Proponha um experimento limitado, sem escrita no jogo, com uma tarefa real pequena e critérios objetivos, um especialista e um revisor distinto. Escolha candidatos observados e autorizados de menor capacidade suficiente; explique as razões de escolha, escalada e custo relativo, sem inferir capacidade pelos nomes dos modelos. Para comparar pares, mantenha baseline, contexto, critérios, host e ferramentas equivalentes, isole sessões e use a mesma rubrica. Se configurações efetivas ou tokens não forem observáveis, limite a conclusão à qualidade, evidências e volume de contexto; não alegue economia de tokens. Mostre o orçamento incremental proposto, prévias, reservas de revisão e condições de parada. Aguarde aprovação antes de modificar política, reservar ou executar. Registre resultados privados, não faça merge ou altere o jogo.
```

## 10. Inspecionar telemetria nativa

```text
Use ferramentas determinísticas locais para preparar uma exportação privada de notificações de uso Codex v2 de um único dispatch e thread, conforme docs/NATIVE_TELEMETRY.md e o protocolo instalado. Registre baseline observado, versão do cliente, escopo e encerramento; não invente dados. Execute telemetry inspect-codex, compare incrementos e acumulados, informe lacunas e mantenha fonte e relatório privados. Não altere ledger, política ou jogo, não inicie agentes e não infira custos ou economia de tokens.
```

## 11. Reconciliar consumo histórico

```text
Use o export privado completo de uma única thread e dispatch conforme docs/NATIVE_TELEMETRY.md e docs/TOKEN_GOVERNOR.md. Confirme atribuição exclusiva, baseline, encerramento e ausência de reservas pendentes. Execute budget reconcile em prévia; apresente saldo anterior e posterior, evidências e digest. Não altere política, não apague histórico, não execute agentes. Aguarde aprovação específica do produtor antes de aplicar com o digest exato e referência privada de aprovação. Verifique relatório e integridade; informe estouros integralmente e não trate a correção como cobrança ou limite nativo.
```

## 12. Governar alterações de orçamento

```text
Inspecione budget policy e o relatório do Governor. Se a política for legada, proponha primeiro adoção dos valores atuais, sem ratificar mudanças anteriores. Depois prepare um arquivo privado de proposta schema 1, com justificativa, valores anteriores e posteriores, impacto no saldo e reservas de revisão. Execute a prévia; aguarde aprovação específica do produtor e use digest exato e referência única. Não altere manualmente policy.json, não reinicie ledger, não inicie agentes e não aplique sem aprovação. Informe limitações de autenticação e preserve backups privados.
```

## 13. Executar operações determinísticas T0

```text
Antes de solicitar inferência nativa, classifique o trabalho. Consulte docs/DETERMINISTIC_EXECUTOR.md e use python -m tools.studio t0 para operações suportadas, com entradas privadas autorizadas e escopo explícito. Mantenha hashes, status consultivo, orçamento, telemetria e validação estrutural no controlador. Entregue aos especialistas apenas o brief compacto e evidências necessárias. Não confunda validação estrutural com aceite. Não execute comandos arbitrários gerados, não altere estado ou política e não inicie agentes sem aprovação. Relate bloqueios.
```

## 14. Controlar o contexto do especialista

```text
Consulte docs/CONTEXT_GOVERNOR.md. Proponha context_limits por tarefa considerando perfil e evidências necessárias. Mostre a prévia compacta com caracteres, bytes, fontes obrigatórias/opcionais e digest do brief completo. Não reserve se o limite for excedido; não remova evidências obrigatórias nem aumente limites automaticamente. Após aprovação use apenas o brief compacto, confira tamanho e digest e inspecione a entrega sem truncá-la. Separe tamanho do framework, overhead nativo desconhecido e tokens medidos. Não inicie agentes sem autorização.
```

## 15. Diagnosticar exposição de ferramentas

```text
Consulte docs/TOOL_EXPOSURE.md e inspecione apenas a versão instalada, configuração autorizada e registros existentes do cliente atual. Identifique ferramentas internas, MCP e plugins, escopo global/projeto/agente/invocação, nomes e volume serializado quando observável. Diferencie ocultar schemas de bloquear execução. Use mcp --describe-tools para prévia de subconjuntos do framework; não inicie servidor ou agentes. Proponha isolamento de ferramentas por especialista sem afetar o controlador, preservando evidências necessárias. Não altere configurações, jogo, ledger ou permissões, não use APIs pagas e não exponha dados privados. Informe controles não comprovados como desconhecidos.
```

## 16. Avaliar limites de execução nativa

```text
Antes de um teste prático, confirme a revisão aprovada do framework e use o prompt de atualização, prévia, aprovação e Doctor. Renove o catálogo expirado por descoberta real sem modificar a política ou timestamps. Consulte docs/NATIVE_EXECUTION_MONITOR.md. Teste o núcleo em fixture sintética descartável, com reserva e thread simuladas, limites explícitos e digest aprovado. Avalie contadores cumulativos, lacunas, relógio, ultrapassagem, decisão de parada e confirmação simulada. Não inicie agentes, não envie interrupções reais, não altere ledger/política do projeto e não declare monitoramento nativo validado. Informe o que falta para um controlador real.
```

## 17. Preparar calibração controlada

```text
Confirme a revisão aprovada e siga atualização, prévia, aprovação e Doctor antes de testes práticos. Consulte docs/MODEL_CALIBRATION.md. Defina casos equivalentes, critérios obrigatórios, controles congelados e uma única dimensão de comparação. Execute calibration plan e apresente digest, ordem, escopo, limites, avaliação e condições de parada. Use somente registros sintéticos para testar calibration report sem inferência. Em testes futuros registre todas as tentativas, falhas, consumo de coordenação/revisão/avaliação e métricas desconhecidas; não promova candidatos automaticamente. Não inicie agentes nem modifique orçamento, ledger, políticas ou jogo sem autorização específica.
```

## 18. Preparar benchmark público

```text
Atualize o checkout externo para a revisão da main explicitamente aprovada, preserve a instalação/cofre/ledger, apresente a prévia e aguarde aprovação antes de aplicar; execute Doctor e renove o catálogo por descoberta real se expirado. Leia docs/PUBLIC_BENCHMARK.md. Rode os testes offline, liste os cinco casos e prepare a especificação e o plano de calibração com controles congelados. Proponha somente o primeiro par (agente convencional versus fluxo revisado), com sessões isoladas, mesmo caso/modelo/raciocínio do responsável, orçamento total incluindo coordenação e revisão, telemetria e parada explícitas. Não inicie inferência até aprovação específica. Não forneça respostas de referência aos participantes, não use dados privados, APIs pagas ou altere o jogo/ledger/política. Informe limites de isolamento, contaminação pública e interrupção. Após aprovação futura, registre todos os resultados e falhas; não promova com um único par.
```

## 19. Escolher estratégia híbrida

```text
Consulte docs/ADAPTIVE_DELEGATION.md antes de reservar ou delegar. Leia a tarefa registrada, critérios de aceite, risco e revisão exigida. Proponha estimativas de custo incremental total (responsável, coordenação e revisão), com evidências e desconhecidos explícitos. Use delegation com entradas privadas autorizadas. Prefira T0 quando cobrir a operação; considere direto, especialista virtual, delegado ou estúdio conforme capacidade e orçamento. Não confunda especialista virtual com revisor independente; não contorne orçamento por meio da sessão atual. Se a contabilização ou interrupção real não estiver disponível, relate o bloqueio. Não inicie agentes, altere tarefas, políticas ou ledger sem autorização específica.
```

## 20. Contabilizar intervalo de sessão reutilizada

```text
Antes de testes práticos confirme o commit aprovado e siga atualização, prévia, aprovação e Doctor. Consulte docs/SESSION_ACCOUNTING.md. Em fixture descartável, selecione contadores cumulativos antes/depois de turnos encerrados, com escopo disjunto confirmado e evidências completas. Use budget session-reconcile para prévia; aplique apenas à fixture mediante aprovação específica do hash. Teste intervalos adjacentes, sobreposição, turnos repetidos, lacunas e saldo desconhecido. Não confunda encerramento de turno com encerramento de sessão; não modifique ledger real nem inicie inferência. Informe limites de atribuição e integração nativa.
```

## 21. Validar controlador de execução offline

```text
Confirme o commit aprovado, siga atualização, prévia, aprovação e Doctor. Consulte docs/NATIVE_EXECUTION_CONTROLLER.md. Use reserva sintética descartável e controller bind/replay; simule eventos, silêncio, interrupção, confirmação terminal, contadores finais e uso tardio. Confirme que nenhum pedido nativo foi transmitido e que o ledger real não mudou. Investigue a interface nativa instalada apenas por documentação/schema local, sem iniciar turnos, modificar permissões ou usar APIs pagas. Informe se existe transporte autorizado e isolado capaz de entregar eventos e confirmar encerramento; não declare integração real validada.
```

## 22. Validar transporte Codex sem inferência

```text
Confirme revisão aprovada, siga atualização, prévia, aprovação e Doctor. Consulte docs/CODEX_NATIVE_TRANSPORT.md. Execute os testes locais do transporte com canais e processo Python sintéticos. Confirme limites de mensagens, silêncio, pedido único, resposta, evento terminal e falhas. Não conecte ao Desktop, não inicie Codex ou turnos, não conceda aprovações automáticas nem altere ledger ou configurações. Informe requisitos pendentes de inicialização nativa e encerramento real.
```

[INSTALL.md](../INSTALL.md) · [Quickstart](QUICKSTART.md) · [Pilot protocol](PILOT_PROTOCOL.md)
