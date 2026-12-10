# Avaliação RESTCONF e NETCONF

A execução de 05/12/2026 confirmou 30 de 30 ciclos e 60 de 60 operações RESTCONF, com zero falhas e zero ciclos incompletos. Os 3 ciclos de aquecimento foram registrados à parte. [Medições](metrics.csv) · [Aquecimento](warmup.csv) · [Resumo calculado](summary.json)

## Tempo de ida e volta RESTCONF em loopback

- **PUT** — 30 operações bem-sucedidas. Média de 29,28 ms, mediana de 31,03 ms e p95 de 39,51 ms.
- **GET** — 30 operações bem-sucedidas. Média de 11,20 ms, mediana de 11,20 ms e p95 de 15,76 ms.

Média, mediana e p95 usam as operações bem-sucedidas. O p95 usa a 29ª observação de cada amostra ordenada de 30 valores. O Testtool registrou 30 RPCs `edit-config` na janela medida, além de leituras e operações de lock, commit e unlock. [Gráfico por ciclo](latency.png) · [Extrato sanitizado de RPCs](testtool-rpcs.txt)

## T06 — MTU fora do intervalo YANG

O PUT com `mtu=575` recebeu HTTP 400 e `error-tag=invalid-value`. Os GETs anterior e posterior retornaram HTTP 200 e a mesma configuração, com `mtu=1500`. Na janela do T06, o log NETCONF tem dois RPCs `get-config` e nenhum `edit-config`. Isso situa a rejeição no OpenDaylight, na camada RESTCONF/YANG. [T06 em JSON](invalid.json) · [RPCs observados](testtool-rpcs.txt)

## Limites

A medição corresponde a uma execução curta no mesmo computador, com um cliente sequencial, um controlador, um dispositivo simulado e SSH em loopback. O tempo inclui o caminho RESTCONF, o processamento no OpenDaylight e a interação com o Testtool. O datastore simples mantém a configuração por sessão e simula lock e commit. Os resultados descrevem o laboratório observado. [Ambiente](environment.md) · [Limites do protocolo experimental](../../docs/EXPERIMENTO.md#limites-da-interpretação)
