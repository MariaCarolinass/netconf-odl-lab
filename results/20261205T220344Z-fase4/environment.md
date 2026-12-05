# Ambiente da avaliação

- Execução local em 05/12/2026, com Ubuntu 24.04.4 LTS x86_64, Intel Core i7-1355U (12 CPUs lógicas), 38 GiB de RAM total, OpenJDK 21.0.13.1 e Python 3.12.3.
- OpenDaylight Chromium SR1 (distribuição 0.24.1), features `odl-restconf-nb/11.0.2` e `odl-netconf-topology/11.0.2`. NETCONF Testtool 11.0.2, datastore simples, um dispositivo, modelo `lab-device@2026-12-05`. Foram usados os binários verificados na Fase 1. [Versões e hashes](../20261205T214044Z-fase1/environment.md)
- RESTCONF em `127.0.0.1:8182`, Testtool SSH/NETCONF em `127.0.0.1:17830`. Antes da coleta, o preflight retornou HTTP 200 com o nó `connected`. Após a coleta, `ss` confirmou uma sessão TCP estabelecida entre os PIDs do Karaf e do Testtool. Todos os listeners desses processos estavam em loopback.
- Três ciclos de aquecimento, seguidos de 30 ciclos de PUT e GET sequenciais. Cada resposta foi lida integralmente para medir o tempo de ida e volta RESTCONF local. A alteração de `mtu` inválida foi testada depois dessa sequência. [Protocolo e comandos](../../docs/EXPERIMENTO.md#reproduzir-a-fase-4)
- Coleta e análise de CSV com a biblioteca padrão. Gráfico com Matplotlib 3.10.8 em ambiente Python do projeto em `downloads/plot-venv`. [Dependências do gráfico](../../requirements-plot.txt)
- Sete testes unitários passaram. Karaf e Testtool foram encerrados, e as portas da execução ficaram livres.
