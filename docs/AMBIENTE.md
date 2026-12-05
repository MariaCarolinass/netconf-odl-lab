# Ambiente local — OpenDaylight e NETCONF

## Fase 1 — resultado em 05/12/2026

- Ubuntu 24.04.4 LTS (Noble), x86_64, OpenJDK Runtime 21.0.13.1 e Python 3.12.3. O compilador `javac` estava ausente do PATH. O runtime existente executou os artefatos da Fase 1 com sucesso.
- 38 GiB de RAM, 31 GiB disponíveis, 4 GiB de swap e 67 GiB livres no sistema de arquivos do projeto. As portas 1099, 2550, 2830, 8101, 8181, 8182, 17830 e 44444 estavam livres antes da partida.
- OpenDaylight Chromium SR1, distribuição `karaf-0.24.1` (Apache Karaf 4.4.11), e Testtool 11.0.2. A distribuição contém os descritores de `odl-netconf-topology` e `odl-restconf-nb` na versão **11.0.2**, que fundamenta a escolha do JAR da mesma versão. Os dois binários retornaram HTTP 200 em consultas HEAD e foram baixados e verificados. [Downloads Chromium](https://docs.opendaylight.org/en/stable-chromium/downloads.html) · [Requisito Java 21](https://docs.opendaylight.org/en/stable-chromium/release-notes/index.html) · [Notas NETCONF](https://docs.opendaylight.org/en/stable-chromium/release-notes/projects/netconf.html) · [Testtool no Maven Central](https://repo.maven.apache.org/maven2/org/opendaylight/netconf/netconf-testtool/11.0.2/)
- Os três testes unitários passaram com `rtk python3 -m unittest discover -s tests -v`. O GET RESTCONF autenticado retornou HTTP 200 com `topology-netconf` presente e zero nós. O GET sem credenciais retornou 401. O Testtool executou `--help`. A Fase 1 terminou com a topologia vazia. [Evidência da execução](../results/20261205T214044Z-fase1/environment.md)

## Reproduzir a Fase 1

Os arquivos já baixados e a instalação local ficam em `downloads/`, ignorado pelo Git. Em uma cópia nova, obtenha autorização para os downloads (cerca de 299 MB) antes de executar:

```bash
rtk mkdir -p downloads
rtk curl -fSL --max-time 300 -o downloads/karaf-0.24.1.zip \
  https://nexus.opendaylight.org/content/repositories/opendaylight.release/org/opendaylight/integration/karaf/0.24.1/karaf-0.24.1.zip
rtk curl -fSL --max-time 300 -o downloads/netconf-testtool-11.0.2-executable.jar \
  https://repo.maven.apache.org/maven2/org/opendaylight/netconf/netconf-testtool/11.0.2/netconf-testtool-11.0.2-executable.jar
rtk sha256sum downloads/karaf-0.24.1.zip downloads/netconf-testtool-11.0.2-executable.jar
rtk unzip -tq downloads/karaf-0.24.1.zip
rtk unzip -qn downloads/karaf-0.24.1.zip -d downloads
```

Compare os hashes com os valores da evidência. Em uma extração nova, ajuste estes arquivos em `downloads/karaf-0.24.1` **antes de iniciar**. O descritor da feature RESTCONF confirma o nome do arquivo e o modelo de configuração para a release.

- Em `etc/org.apache.karaf.shell.cfg`, defina `sshHost = 127.0.0.1`.
- Em `etc/jetty.xml`, ajuste o host do conector HTTP para `<Set name="host" type="java.lang.String">127.0.0.1</Set>`. Em `etc/org.ops4j.pax.web.cfg`, defina `org.ops4j.pax.web.listening.addresses = 127.0.0.1`. As duas configurações evitam a tentativa de um segundo bind do Pax Web em `0.0.0.0:8181` observada na primeira partida.
- Em `etc/org.apache.karaf.management.cfg`, confira `rmiRegistryHost = 127.0.0.1` e `rmiServerHost = 127.0.0.1`, valores já presentes no ZIP.
- Copie `system/org/opendaylight/netconf/restconf-nb/11.0.2/restconf-nb-11.0.2-config.cfg` para `etc/org.opendaylight.restconf.nb.rfc8040.cfg` e defina `bind-address=127.0.0.1`. O Netty usa por padrão a porta 8182 e a raiz `/restconf`. [Guia de instalação Chromium](https://docs.opendaylight.org/en/stable-chromium/getting-started-guide/installing_opendaylight.html) · [Guia NETCONF](https://docs.opendaylight.org/projects/netconf/en/stable/user-guide.html#restconf-northbound-configuration)

Use um terminal para o Karaf:

```bash
cd downloads/karaf-0.24.1
umask 077
rtk ./bin/karaf
```

No console do Karaf:

```text
feature:install odl-netconf-topology odl-restconf-nb
feature:list -i
```

Em outro terminal, na raiz do projeto, use `rtk ss -lntup` para conferir todos os sockets do PID Java do Karaf. Aceite apenas endereços de loopback para o laboratório. O formato `[::ffff:127.0.0.1]` representa IPv4 mapeado em IPv6. Depois de confirmar a escuta em 8182, consulte a topologia com a função de diagnóstico existente. Informe a conta descartável do laboratório no prompt:

```bash
read -rp 'Usuário local do ODL: ' ODL_USERNAME
read -rsp 'Senha local do ODL: ' ODL_PASSWORD
printf '\n'
ODL_USERNAME="$ODL_USERNAME" ODL_PASSWORD="$ODL_PASSWORD" \
  rtk python3 -c 'from scripts.preflight import check_odl; raise SystemExit(0 if check_odl() else 1)'
unset ODL_PASSWORD ODL_USERNAME
```

A função consulta `GET /restconf/data/network-topology:network-topology/topology=topology-netconf?content=nonconfig` e imprime o status HTTP e os estados NETCONF filtrados. A Fase 1 usa essa função isoladamente porque `--check-services` também exige uma porta TCP do Testtool. Encerre o Karaf com `system:shutdown` no console ou `rtk ./bin/stop` na pasta extraída para uma execução em modo `server`. Confira o fechamento das portas com `rtk ss -lntup`.

## Fase 2 — Testtool, sessão SSH e mount

Na raiz do projeto, com o Karaf pronto e as portas verificadas, inicie um único simulador sobre SSH. As opções abaixo foram conferidas no `--help` do JAR 11.0.2. A partida, a sessão SSH e o mount foram validados em 05/12/2026. [Evidência da Fase 2](../results/20261205T214821Z-fase2/environment.md)

```bash
rtk mkdir -p downloads/testtool-fase2/schemas
rtk cp --update=none schemas/lab-device@2026-12-05.yang downloads/testtool-fase2/schemas/
rtk java -jar downloads/netconf-testtool-11.0.2-executable.jar \
  --ip 127.0.0.1 --device-count 1 --starting-port 17830 --ssh true \
  --schemas-dir "$PWD/downloads/testtool-fase2/schemas"
```

Verifique o bind local, confirme a chave do host e consulte o subsistema com `rtk ssh -p 17830 -s usuario-do-lab@127.0.0.1 netconf`. Registre o `hello` e as capabilities do servidor. O Testtool pode aceitar qualquer senha. [Guia do Testtool](https://docs.opendaylight.org/projects/netconf/en/latest/testtool.html#verifying-testtool)

Registre o nó via RESTCONF no recurso `topology=topology-netconf/node=17830-sim-device`, seguindo a seção de criação de conectores. A opção documentada de auto-registro usa `--controller-ip 127.0.0.1 --controller-port 8182 --generate-config-address 127.0.0.1` no comando de partida e depende da autenticação configurada no controlador. Se a conta de laboratório exigir credenciais diferentes das do auto-registro, use registro manual sem inserir a senha nos argumentos do processo. Consulte o nó com `?content=nonconfig` até obter `connection-status=connected`, com prazo definido, e confirme que o mount reconhece `lab-device`. Guarde os estados e capabilities filtrados. `rtk python3 scripts/preflight.py --check-services` verifica RESTCONF e o alcance TCP, enquanto o `hello` e o estado do mount confirmam a sessão. [Criação de conectores](https://docs.opendaylight.org/projects/netconf/en/stable/user-guide.html#spawning-new-netconf-connectors) · [Auto-registro do Testtool](https://docs.opendaylight.org/projects/netconf/en/latest/testtool.html#auto-connect-to-opendaylight)

O Testtool 11.0.2 exporta modelos YANG internos para o diretório indicado em `--schemas-dir`. Use a cópia em `downloads/` para manter somente o modelo autoral versionado em `schemas/`. Na execução validada, o conector foi criado por `PUT`, com SSH e uma senha descartável para o simulador. A verificação do mount usou GET da raiz com `?content=config` e o RPC `ietf-netconf-monitoring:get-schema` com `identifier=lab-device` e `version=2026-12-05`. Compare o texto YANG retornado com o arquivo autoral. [RPC pelo mount](https://docs.opendaylight.org/projects/netconf/en/stable/user-guide.html#invoking-custom-rpc)
