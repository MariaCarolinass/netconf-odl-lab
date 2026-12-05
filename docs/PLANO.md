# Plano de projeto — NETCONF / ODL

## Pergunta de pesquisa
Como o OpenDaylight permite consultar e alterar remotamente a configuração de um dispositivo gerenciado via NETCONF, a partir de uma aplicação RESTCONF, e quais limitações são observáveis em um ambiente simulado?

## Objetivos
- Descrever histórico, padrões, arquitetura, RPCs, datastores, YANG e segurança.
- Explicar a conexão southbound, o MD-SAL e os mount points, distinguindo RESTCONF de NETCONF.
- Demonstrar conexão, leitura e escrita confirmada com evidências reproduzíveis.
- Avaliar latência, taxa de sucesso e consistência; analisar limitações sem extrapolar para redes reais.

## Cronograma e entregáveis
| Data | Fase | Resultado verificável | Status |
|---|---|---|---|
| 05–06/12 | 1 — Ambiente | Java, versões, ODL e RESTCONF acessível | [Validada](../results/20261205T214044Z-fase1/environment.md) |
| 06–07/12 | 2 — Integração | Testtool, sessão SSH, mount conectado e modelo reconhecido | [Validada](../results/20261205T214821Z-fase2/environment.md) |
| 07/12 | 3 — Experimento mínimo | Escrita válida seguida de leitura equivalente | [Validada](../results/20261205T215632Z-fase3/environment.md) |
| 08/12 | 4 — Avaliação | CSV, logs sanitizados, resumo e gráfico | [Validada](../results/20261205T220344Z-fase4/observations.md) |
| 08–09/12 | 5 — Slides | PDF de 24 slides 16:9 revisado, com referências e resultados | Pendente |
| 10/12 | 6 — Entrega | Arquivo único submetido no SIGAA | Pendente |
| 11–14/12 | 7 — Estudo | Simular respostas da arguição | Pendente |
| 15/12 | Arguição | Domínio do conteúdo | Pendente |

## Escopo e prioridades
P0: conexão ODL–simulador, capabilities, leitura e escrita confirmada via mount point e registro do caminho completo. P1: erro de entrada, 30 ciclos sequenciais, estatística descritiva. P2: desconexão/reconexão, comparação direta com ncclient (opcional, nunca substitui ODL). Não incluir interface gráfica, múltiplos dispositivos, tráfego de dados, P4 ou Mininet sem necessidade demonstrada.

## Critério de conclusão do MVP
1. O controlador responde à consulta RESTCONF de topologia.
2. O nó do simulador aparece com estado connected e esquema YANG reconhecido.
3. O valor A pode ser configurado, lido, alterado para B e lido novamente com igualdade semântica.
4. Há evidências datadas do controlador, dispositivo e requisições/respostas, com segredos removidos.
5. Um README permite repetir os comandos; falhas e limitações são explícitas.

## Contingência
- Se auto-registro falhar, configurar nó manualmente conforme o guia NETCONF da versão efetiva.
- Se o simulador não funcionar, avaliar Netopeer2 (documentação oficial do ODL), sem recomeçar toda a arquitetura.
- Se o benchmark atrasar, preservar o experimento funcional e reduzir repetições, declarando N real.
- Se ODL não conectar, documentar tentativa, erros e eventual demonstração NETCONF direta como parcial; não afirmar integração concluída.

## Avaliação acadêmica
Fundamentação teórica/padronização 20%; arquitetura/funcionamento 20%; integração ODL 20%; conclusões/análise crítica 10%; arguição 30%. Entrega obrigatória em PDF único, 20 a 25 slides, paisagem 16:9, somente SIGAA. Sem apresentação presencial.
