# Roteiro dos slides — 24 páginas, 16:9

O PDF será criado após a validação do experimento; roteiro inicial, não slides finalizados.

| N | Tema | Evidência/conteúdo |
|---|---|---|
| 1 | Capa | Autora, UFRN, disciplina, título |
| 2 | Introdução | Gerenciamento programático e motivação |
| 3 | Objetivos | Questão de pesquisa e objetivos |
| 4 | Contexto SDN | Diagrama Northbound e Southbound |
| 5 | Histórico | RFC 4741 e 6241, evolução |
| 6 | Padronização | IETF, RFC 6241/6242/7950/8342 |
| 7 | Arquitetura NETCONF | Transporte, mensagens, operações, conteúdo |
| 8 | Transporte e segurança | SSH, autenticação e NACM |
| 9 | Sessão | Hello, capabilities, RPC e reply |
| 10 | Operações | get, get-config, edit-config, commit conforme capabilities |
| 11 | Datastores | running, candidate, startup e NMDA |
| 12 | YANG | Modelo de dados e exemplo autoral |
| 13 | Mensagens | XML RPC e resposta, distinguir exemplo de captura |
| 14 | OpenDaylight | Karaf, MD-SAL, conector e topologia |
| 15 | Integração Southbound | Mount point e sequência de interação |
| 16 | RESTCONF x NETCONF | Northbound e Southbound no laboratório |
| 17 | Aplicações | Provisionamento, automação e gestão |
| 18 | Experimento: método | Pergunta, variáveis, ambiente, métricas |
| 19 | Experimento: topologia | Diagrama e versões reais |
| 20 | Experimento: execução | Evidência de conexão, escrita e leitura |
| 21 | Avaliação de resultados | Dados reais, gráfico ou tabela, interpretação |
| 22 | Limitações | Simulação, datastore, amostra e segurança |
| 23 | Conclusões | Resposta à questão, análise crítica |
| 24 | Referências | RFCs e documentação oficial, fontes de figuras |

Visual acadêmico, claro, sem excesso de texto, diagramas próprios, legendas e referências nas páginas pertinentes. Como não há apresentação, explicar conceitos o suficiente para leitura independente. Não inventar resultados nem screenshots.

## Arguição: perguntas para estudar
- ODL é cliente ou servidor NETCONF neste laboratório? E o simulador?
- Qual a diferença entre RESTCONF e NETCONF, entre protocolo e modelo YANG?
- O que acontece durante hello, RPC e rpc-reply? Como o SSH protege os dados?
- Quais datastores e operações dependem de capabilities?
- Como o mount point torna o modelo remoto acessível?
- O que foi medido, qual é o caminho da requisição e por que não é latência NETCONF pura?
- O que a simulação não demonstra? Como validar em dispositivo real?
