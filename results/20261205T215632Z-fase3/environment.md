# Evidência da Fase 3 — 5 de dezembro de 2026

Execução em Ubuntu 24.04.4 LTS x86_64, OpenJDK 21.0.13.1 e Python 3.12.3. Reutilizados OpenDaylight Chromium SR1 (distribuição 0.24.1), features `odl-restconf-nb/11.0.2` e `odl-netconf-topology/11.0.2`, e NETCONF Testtool 11.0.2 com datastore simples. Os listeners de ambos os processos estavam em loopback. O Karaf abriu uma sessão com o Testtool na porta 17830 e o nó `17830-sim-device` respondeu como `connected`. [Hashes dos artefatos](../20261205T214044Z-fase1/environment.md) · [Validação do mount e do modelo](../20261205T214821Z-fase2/environment.md)

## Sequência observada

- **T03** — GET inicial do recurso `lab-device:device-config` retornou HTTP 409 com `data-missing`.
- **T04 e T05, A** — PUT de `lab-router-a` retornou HTTP 201 e o GET subsequente retornou HTTP 200 com `hostname=lab-router-a`, `mtu=1500` e `enabled=true`.
- **T04 e T05, B** — PUT de `lab-router-b` retornou HTTP 204 e o GET subsequente retornou HTTP 200 com `hostname=lab-router-b`, `mtu=1500` e `enabled=true`.

A comparação em Python verificou os três campos e seus tipos. O registro contém horário UTC, método, caminho, status, payloads de teste e leituras filtradas. [Registro RESTCONF](restconf.jsonl)

## Verificação no lado NETCONF

O log do Testtool no mesmo intervalo mostra dois RPCs `edit-config`, além de `get-config`, `lock`, `commit` e `unlock`. A evidência retém somente horário local e nome do RPC. Esses eventos corroboram o caminho pelo NETCONF e o resultado RESTCONF demonstra a igualdade dos valores. [Extrato de RPCs](testtool-rpcs.txt)

O `get-config` independente em uma nova sessão SSH retornou `data` vazio. A checagem inicial esperava encontrar B também nessa sessão. A investigação do código publicado mostrou que o provedor simples cria um `DataList` por sessão e o compartilha entre os RPCs daquela sessão. Portanto, a leitura de B vale para a sessão mantida pelo conector do OpenDaylight. Os RPCs simulados de lock e commit não comprovam persistência. [Leitura independente](netconf-get-config.json) · [Código-fonte 11.0.2](https://repo.maven.apache.org/maven2/org/opendaylight/netconf/netconf-testtool/11.0.2/netconf-testtool-11.0.2-sources.jar)

Os seis testes unitários sem rede passaram. Após a execução, o Karaf e o Testtool foram encerrados e suas portas ficaram livres. A trilha de reprodução está no [protocolo experimental](../../docs/EXPERIMENTO.md#reproduzir-a-fase-3).
