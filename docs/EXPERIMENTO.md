# Protocolo experimental

## Variáveis e ambiente
Um controlador, um dispositivo simulado, um modelo YANG autoral simples `lab-device`. Operações sequenciais, mesmo computador, configuração controlada. Registrar OS, hardware, Java, versões ODL/Testtool/Python, data e modo de datastore. A escolha inicial é o datastore simples do Testtool para reduzir setup; ele não oferece transações reais. O modo MD-SAL pode ser testado separadamente, não misture resultados.

## Casos
| ID | Ação | Critério esperado (não é resultado) | Prioridade |
|---|---|---|---|
| T01 | Montar dispositivo | Estado connected e mount disponível | P0 |
| T02 | Consultar hello e capabilities | Evidência de sessão e modelo anunciado/reconhecido | P0 |
| T03 | Ler configuração | Resposta interpretável; recurso pode não existir antes da criação | P0 |
| T04 | Criar/alterar configuração A e B | HTTP 2xx e evidência de operação | P0 |
| T05 | Ler após cada alteração | Valor obtido igual ao enviado | P0 |
| T06 | Enviar mtu fora do range ou tipo inválido | Registrar camada que rejeitou, status e erro, e confirmar estado anterior | P1 |
| T07 | Encerrar simulador e observar topologia | Registrar estado de indisponibilidade e tempo observado | P2 |

## Operações planejadas
Base RESTCONF: `http://127.0.0.1:8182/restconf`. Recurso candidato: `/data/network-topology:network-topology/topology=topology-netconf/node=17830-sim-device/yang-ext:mount/lab-device:device-config`. Confirmar suporte ao PUT na versão real, usar `Content-Type: application/yang-data+json` e `Accept: application/yang-data+json`. Exemplo de payload, ainda não testado:

```json
{"lab-device:device-config":{"hostname":"lab-router-a","mtu":1500,"enabled":true}}
```

No próximo PUT usar `hostname: lab-router-b` e manter demais campos. Ler com GET no mesmo recurso e `?content=config`. Se PUT não funcionar, validar os exemplos POST ao mount e a estratégia de atualização da documentação oficial. Não tratar 2xx como prova suficiente de consistência: comparar os campos recuperados. Capturar evidência do NETCONF no lado do ODL/Testtool por logs ou RPCs, não inferir que uma captura HTTP contém NETCONF. SSH criptografa a comunicação: Wireshark pode mostrar transporte, não XML em claro. Opcionalmente use ncclient para leitura independente do dispositivo, mantendo esse fluxo separado do benchmark via ODL.

## Medição (após MVP)
- Realizar 3 ciclos de aquecimento não contabilizados, depois 30 ciclos de PUT e GET sequenciais; alternar hostname entre A e B. Cada operação gera uma linha. Sem paralelismo e sem retries silenciosos. Se interromper, informar N real.
- Usar `time.perf_counter()` para medir round-trip HTTP local, em ms. Não chamar essa métrica de latência NETCONF pura; inclui ODL, API e simulador.
- Reportar N, sucessos, falhas, taxa de sucesso, mediana e média de latência de operações bem-sucedidas; p95 opcional com método explícito. Não excluir falhas da taxa de sucesso. Consistência: leituras confirmadas / ciclos tentados. Se GET não for realizado, registrar motivo e ciclo incompleto.
- Para conexão: tempo observado entre registro e primeira resposta connected, com intervalo de polling informado; opcional. Não confundir com duração do handshake SSH isolado.
- T06 é separado dos ciclos válidos; erro RESTCONF/YANG no controlador não comprova rejeição pelo servidor NETCONF. Se o simples datastore aceitar o dado, registrar comportamento, não inventar validação.

## Evidências esperadas
Criar `results/<run_id>/` somente para execuções reais, com `environment.md`, `metrics.csv`, `summary.json`, `observations.md`, logs sanitizados e gráficos opcionais. CSV proposto (apenas cabeçalho; não há dados coletados):

```csv
run_id,utc_timestamp,case_id,iteration,operation,http_status,elapsed_ms,expected_value,observed_value,success,error_category
```

Guardar evidências de T01/T02 (status e capabilities), T04/T05 (antes/depois, payload e leitura), T06 (erro e verificação posterior) e limitações. Excluir senhas, tokens, headers de autenticação, host keys privadas e outros segredos. Não publicar logs brutos.

## Limites da interpretação
Um nó, ambiente local, modelo artificial e sem tráfego de produção. Datastore simples do Testtool substitui dados a cada edição e não garante lock nem commit real; não generalizar desempenho, transações ou interoperabilidade de equipamentos reais. Descrever eventuais falhas e próximos passos.
