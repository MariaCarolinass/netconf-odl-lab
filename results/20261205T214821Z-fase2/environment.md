# Evidência da Fase 2 — 5 de dezembro de 2026

Ubuntu 24.04.4 LTS x86_64, OpenJDK 21.0.13.1 e Python 3.12.3. OpenDaylight Chromium SR1 (distribuição 0.24.1) com `odl-netconf-topology/11.0.2` e `odl-restconf-nb/11.0.2`, e NETCONF Testtool 11.0.2 com o datastore simples. Foram reutilizados os binários verificados na Fase 1. [Hashes dos artefatos](../20261205T214044Z-fase1/environment.md)

## T02 — hello e capabilities

Um cliente SSH abriu o subsistema `netconf` em `127.0.0.1:17830` e trocou mensagens `hello`. A chave pública foi coletada depois de confirmar que a porta pertencia ao PID do Testtool recém-iniciado e foi exigida na conexão SSH. O servidor anunciou 11 capabilities, incluindo NETCONF base 1.0 e 1.1 e `urn:lab:netconf:device?module=lab-device&revision=2026-12-05`. [Hello sanitizado](hello-sanitizado.txt)

## T01 — sessão OpenDaylight e mount

- O `PUT` do conector `17830-sim-device` retornou HTTP 201. O primeiro GET operacional retornou HTTP 409 durante o registro. O GET seguinte, com intervalo de 2 s, retornou HTTP 200 e `connection-status=connected`.
- `ss -tnp` mostrou uma conexão TCP estabelecida entre o PID Java do Karaf na porta efêmera 53344 e o PID Java do Testtool na porta 17830, ambos em loopback. O nó operacional registrou SSH com `chacha20-poly1305`, chave de host `rsa-sha2-512` e troca de chaves `sntrup761x25519-sha512`.
- A consulta operacional listou `(urn:lab:netconf:device?revision=2026-12-05)lab-device` com origem `device-advertised`. A primeira extração do cliente procurou a sintaxe usada no hello e retornou uma lista vazia. A consulta foi repetida com a representação usada pelo OpenDaylight.
- O GET de `/restconf/data/network-topology:network-topology/topology=topology-netconf/node=17830-sim-device/yang-ext:mount?content=config` retornou HTTP 200. O RPC `ietf-netconf-monitoring:get-schema`, chamado via `/restconf/operations/network-topology:network-topology/topology=topology-netconf/node=17830-sim-device/yang-ext:mount/ietf-netconf-monitoring:get-schema`, retornou HTTP 200. O texto do YANG retornado foi idêntico ao arquivo `schemas/lab-device@2026-12-05.yang`. [Guia do mount e do get-schema](https://docs.opendaylight.org/projects/netconf/en/stable/user-guide.html#invoking-custom-rpc)

## Verificações complementares

```text
ODL HTTP 200; estados NETCONF: ['connected']
NETCONF: porta TCP 17830 acessivel (nao comprova sessao NETCONF).
```

Resultado do `python3 scripts/preflight.py --check-services` autenticado. Os três testes unitários também passaram. Durante a validação, todos os listeners do Karaf e do Testtool estavam em loopback. O Karaf foi encerrado via `bin/stop` e o Testtool recebeu SIGTERM no PID desta execução.

Após o encerramento, os dois PIDs saíram e os listeners da execução fecharam. O Testtool gerou cinco módulos YANG internos no diretório passado em `--schemas-dir`. Esses arquivos foram movidos para `downloads/testtool-fase2/schemas/`, que é ignorado pelo Git. O roteiro passou a utilizar uma cópia do modelo autoral nesse diretório.
