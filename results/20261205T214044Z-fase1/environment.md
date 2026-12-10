# Evidência da Fase 1 — 5 de dezembro de 2026

Execução autorizada no Ubuntu 24.04.4 LTS x86_64 com OpenJDK Runtime 21.0.13.1 e Python 3.12.3. Memória disponível de 31 GiB, de 38 GiB instalados. Espaço disponível de 67 GiB no volume do projeto.

## Artefatos e testes

- `karaf-0.24.1.zip`, 253.569.733 bytes, SHA-256 local `3750d208143a130f44f405a717084c6d3f03113c2903f7050792fa90707b013a`. O SHA-1 local corresponde ao publicado, `e6e8e8cffb57ef53f5def4b1d677ba5f5a18f15d`. `unzip -tq` passou. [Binário Nexus](https://nexus.opendaylight.org/content/repositories/opendaylight.release/org/opendaylight/integration/karaf/0.24.1/karaf-0.24.1.zip) · [SHA-1 Nexus](https://nexus.opendaylight.org/content/repositories/opendaylight.release/org/opendaylight/integration/karaf/0.24.1/karaf-0.24.1.zip.sha1)
- `netconf-testtool-11.0.2-executable.jar`, 45.383.351 bytes, SHA-256 local `f0a288403a7d299707285b13b99094ecd09c60a14435535da754bfbfaaa0cdbd`. O SHA-1 local corresponde ao publicado, `0f73e25b181e9b293d528dbd536a716baf954486`. `java -jar … --help` exibiu as opções de bind, porta, SSH e diretório de schemas. [Binário Maven Central](https://repo.maven.apache.org/maven2/org/opendaylight/netconf/netconf-testtool/11.0.2/netconf-testtool-11.0.2-executable.jar) · [SHA-1 Maven Central](https://repo.maven.apache.org/maven2/org/opendaylight/netconf/netconf-testtool/11.0.2/netconf-testtool-11.0.2-executable.jar.sha1)
- O estado persistido do container confirmou as features instaladas `odl-netconf-topology/11.0.2` e `odl-restconf-nb/11.0.2`. `rtk python3 -m unittest discover -s tests -v` executou três testes unitários com sucesso.

## RESTCONF e escuta

```text
GET sem credenciais: 401
GET autenticado: 200
topology-netconf presente: True
nos na topologia: 0
estados NETCONF: []
```

Recurso consultado em `127.0.0.1:8182`: `/restconf/data/network-topology:network-topology/topology=topology-netconf?content=nonconfig`. A resposta JSON foi verificada em memória e resumida acima. A execução do simulador, o hello SSH/NETCONF e o mount estão pendentes.

Na partida inicial, Pax Web tentou abrir também `0.0.0.0:8181` e recebeu `Address already in use`. O ajuste de `org.ops4j.pax.web.listening.addresses` para `127.0.0.1` seguido de reinício local resolveu esse erro. O log também registrou diagnósticos de tipo de argumento de construtor em `H2Store` e `MdsalRestconfServer`. O log registrou a ativação do H2 e a inicialização do endpoint Netty na mesma partida que respondeu ao GET.

Na segunda partida, `ss -lntup` mostrou todos os listeners do PID do Karaf em loopback (`1099`, `2550`, `8101`, `8181`, `8182`, `44444` e a porta dinâmica `40117`). A porta `17830` permaneceu livre. Após `bin/stop`, o PID saiu e a checagem das portas retornou zero listeners. [Procedimento de reprodução](../../docs/AMBIENTE.md)
