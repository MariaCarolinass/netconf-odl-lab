# NETCONF e OpenDaylight

**Maria Carolina de Sousa Soares** · Redes Convergentes · Trabalho da Unidade III · Universidade Federal do Rio Grande do Norte (UFRN) · Dezembro de 2026

Este trabalho demonstra o uso de **NETCONF como interface Southbound do OpenDaylight**. Um cliente Python usa RESTCONF para consultar e alterar a configuração de um dispositivo simulado. O OpenDaylight mantém a sessão NETCONF com o simulador e disponibiliza os dados do dispositivo à aplicação.

[Apresentação final em PDF](presentation/NETCONF_OpenDaylight_final.pdf) · [PowerPoint editável](presentation/NETCONF_OpenDaylight_final.pptx)

## Arquitetura do laboratório

```mermaid
flowchart LR
    P["Cliente Python"] -->|"Northbound · RESTCONF/HTTP · 127.0.0.1:8182"| O["OpenDaylight<br/>MD-SAL e conector NETCONF"]
    O -->|"Southbound · NETCONF/SSH · 127.0.0.1:17830"| T["NETCONF Testtool<br/>Servidor NETCONF"]
```

Na topologia NETCONF do OpenDaylight, o Testtool foi registrado como `17830-sim-device`. O *mount point* é o ponto de acesso aos dados e às operações do dispositivo remoto. A aplicação escreve com `PUT` e relê a configuração com `GET` e `?content=config`.

`lab-device` é o módulo YANG criado para o laboratório. Seu contêiner `device-config` define três campos: `hostname` (1 a 64 caracteres), `mtu` (576 a 9000) e `enabled` (booleano). [Modelo YANG](schemas/lab-device%402026-12-05.yang)

## Resultados observados

A execução de **5 de dezembro de 2026** confirmou o nó como `connected`. O Testtool anunciou 11 capacidades no `hello`, incluindo NETCONF 1.0, NETCONF 1.1 e o módulo `lab-device`. O esquema recuperado pelo OpenDaylight era idêntico ao arquivo do laboratório. [Evidências da conexão](results/20261205T214821Z-fase2/environment.md)

No teste funcional, o `GET` inicial retornou HTTP 409 com `data-missing`. O primeiro `PUT` criou `lab-router-a` (HTTP 201) e o segundo alterou o valor para `lab-router-b` (HTTP 204). A leitura após cada escrita retornou HTTP 200 e confirmou os três campos e seus tipos. [Registro de leitura e escrita](results/20261205T215632Z-fase3/restconf.jsonl)

### Avaliação de latência e consistência

Após três ciclos de aquecimento, o cliente executou **30 ciclos sequenciais de PUT e GET**. As **60 operações RESTCONF** foram bem-sucedidas, os **30 ciclos** foram confirmados por releitura e o log registrou **180 RPCs NETCONF** na janela medida. [CSV](results/20261205T220344Z-fase4/metrics.csv) · [Resumo](results/20261205T220344Z-fase4/summary.json) · [Gráfico por ciclo](results/20261205T220344Z-fase4/latency.png)

| Operação | Sucesso | Média (ms) | Mediana (ms) | p95 (ms) |
| --- | ---: | ---: | ---: | ---: |
| PUT | 30/30 | 29,28 | 31,03 | 39,51 |
| GET | 30/30 | 11,20 | 11,20 | 15,76 |

O p95 corresponde à 29ª observação ordenada de cada amostra. O tempo inclui a chamada HTTP, o processamento no OpenDaylight e a interação com o simulador em loopback.

O trecho abaixo mostra o primeiro ciclo medido. Os cinco primeiros RPCs ocorreram durante o `PUT` e o último durante o `GET`. [Log sanitizado do Testtool](results/20261205T220344Z-fase4/testtool-rpcs.txt)

```text
19:03:44.288 get-config
19:03:44.296 lock
19:03:44.304 edit-config
19:03:44.311 commit
19:03:44.316 unlock
19:03:44.327 get-config
```

Os cinco RPCs da escrita podem contribuir para a maior latência observada do `PUT`. O desenho experimental mede o percurso completo e inclui o tempo das demais etapas.

No caso T06, realizado após a coleta, o OpenDaylight rejeitou `mtu=575` com HTTP 400 e `invalid-value`. O log mostrou duas leituras e nenhum `edit-config` nesse intervalo. A leitura posterior confirmou `mtu=1500`. [Resultado do T06](results/20261205T220344Z-fase4/invalid.json)

### Limitações

O datastore simples do Testtool mantém o estado por sessão. Um `get-config` aberto em outra sessão SSH retornou dados vazios. O Testtool simula as operações `lock` e `commit`. O resultado confirma a escrita e a releitura na sessão mantida pelo ODL. Persistência, bloqueio real, escala e desempenho em equipamentos físicos ficaram fora do ensaio. [Leitura em sessão independente](results/20261205T215632Z-fase3/netconf-get-config.json) · [Observações da avaliação](results/20261205T220344Z-fase4/observations.md)

## Reprodução

O ambiente validado usou Ubuntu 24.04.4 LTS, OpenJDK 21.0.13.1, Python 3.12.3, OpenDaylight Chromium SR1 (distribuição Karaf 0.24.1) e NETCONF Testtool 11.0.2. Os scripts usam a biblioteca padrão do Python. A geração do gráfico tem dependências opcionais fixadas. [Versões e hashes](results/20261205T214044Z-fase1/environment.md) · [Dependências do gráfico](requirements-plot.txt)

1. Inicie o OpenDaylight e o Testtool em loopback, habilite as features `odl-restconf-nb` e `odl-netconf-topology` e confirme que o nó está conectado. [Guia do ambiente](docs/AMBIENTE.md)
2. Execute o teste A/B com `scripts/experiment.py` e confirme os valores lidos após cada escrita. [Procedimento da Fase 3](docs/EXPERIMENTO.md#reproduzir-a-fase-3)
3. Use `scripts/benchmark.py` para coletar a nova execução em um diretório próprio e `scripts/analyze.py` para calcular o resumo. [Procedimento da Fase 4](docs/EXPERIMENTO.md#reproduzir-a-fase-4)

Os testes unitários rodam sem os serviços de rede. Na raiz do repositório, execute o comando abaixo.

```bash
python3 -m unittest discover -s tests -v
```

[Plano do trabalho](docs/PLANO.md) · [Referências técnicas](docs/REFERENCIAS.md) · [Licença GPL-3.0](LICENSE)
