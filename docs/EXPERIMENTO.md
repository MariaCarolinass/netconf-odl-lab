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

## Operações validadas na Fase 3

A base RESTCONF é `http://127.0.0.1:8182/restconf`. O PUT usa `/data/network-topology:network-topology/topology=topology-netconf/node=17830-sim-device/yang-ext:mount/lab-device:device-config` com `Content-Type: application/yang-data+json`. O GET usa o mesmo recurso com `?content=config`. O cliente solicita `Accept: application/yang-data+json`. O primeiro PUT envia o valor A.

```json
{"lab-device:device-config":{"hostname":"lab-router-a","mtu":1500,"enabled":true}}
```

O segundo PUT usa `lab-router-b` e mantém os demais campos. O cliente verifica valores e tipos de `hostname`, `mtu` e `enabled` após cada escrita. Na execução de 05/12/2026, a leitura inicial retornou HTTP 409 com `data-missing`. A criação retornou HTTP 201, a substituição retornou HTTP 204 e as duas leituras de confirmação retornaram HTTP 200. O log do Testtool registrou os RPCs `edit-config` e `get-config` durante a sequência. [Evidência da Fase 3](../results/20261205T215632Z-fase3/environment.md)

### Reproduzir a Fase 3

Inicie os serviços e confirme o mount conectado conforme o [guia do ambiente](AMBIENTE.md#fase-2--testtool-sessão-ssh-e-mount). O experimento substitui `device-config` do nó do laboratório. Use um Testtool recém-iniciado para reproduzir a criação em um datastore vazio. Na raiz do projeto, informe as credenciais locais no prompt e capture o JSON Lines em um diretório novo.

```bash
run_dir="results/$(rtk date -u +%Y%m%dT%H%M%SZ)-fase3"
rtk mkdir "$run_dir" && (
  read -rp 'Usuário local do ODL: ' ODL_USERNAME
  read -rsp 'Senha local do ODL: ' ODL_PASSWORD
  printf '\n'
  ODL_USERNAME="$ODL_USERNAME" ODL_PASSWORD="$ODL_PASSWORD" \
    rtk python3 -m scripts.experiment > "$run_dir/restconf.jsonl"
)
```

O script usa `urllib.request` da biblioteca padrão. Cada requisição tem tempo limite de 10 segundos. O cliente restringe a URL ao loopback, ignora proxies, rejeita redirecionamentos e termina com código diferente de zero em caso de falha ou divergência. Use `--node-id` para outro nó e `ODL_BASE_URL` se o endereço RESTCONF local for diferente.

## Medição da Fase 4

- A coleta usa 3 ciclos de aquecimento e 30 ciclos medidos, com um PUT seguido de um GET por ciclo e hostname alternado entre A e B. O CSV registra cada operação e sua confirmação. O aquecimento tem CSV próprio. A coleta é sequencial, sem novas tentativas automáticas.
- `time.perf_counter()` mede em milissegundos o tempo entre o início da chamada do cliente HTTP e o fim da leitura da resposta. Esse percurso inclui RESTCONF, processamento no ODL e o simulador.
- A taxa de sucesso divide as operações bem-sucedidas pelas efetivamente tentadas. Se um PUT falhar, o GET correspondente fica marcado como ignorado e o ciclo como incompleto. A consistência divide os ciclos confirmados pelos tentados. Média, mediana e p95 usam as latências das operações bem-sucedidas. O p95 adota o posto `ceil(0,95 × N)` na amostra ordenada.
- O caso T06 vem após o benchmark. O cliente lê a configuração, envia `mtu=575` e lê novamente para verificar a preservação do valor anterior. A correlação com os RPCs no Testtool determina se houve encaminhamento de escrita.

### Reproduzir a Fase 4

Com o nó conectado conforme o [guia do ambiente](AMBIENTE.md#fase-2--testtool-sessão-ssh-e-mount), execute a coleta em um diretório novo.

```bash
run_dir="results/$(rtk date -u +%Y%m%dT%H%M%SZ)-fase4"
(
  read -rp 'Usuário local do ODL: ' ODL_USERNAME
  read -rsp 'Senha local do ODL: ' ODL_PASSWORD
  printf '\n'
  ODL_USERNAME="$ODL_USERNAME" ODL_PASSWORD="$ODL_PASSWORD" \
    rtk python3 -m scripts.benchmark "$run_dir"
)
rtk python3 -m scripts.analyze "$run_dir"
```

Para gerar o PNG, use o ambiente local opcional com as versões fixadas em `requirements-plot.txt`.

```bash
rtk uv venv --python /usr/bin/python3 downloads/plot-venv
rtk uv pip install --python downloads/plot-venv/bin/python -r requirements-plot.txt
rtk downloads/plot-venv/bin/python -m scripts.analyze "$run_dir" --plot
```

Na execução registrada, os 30 ciclos foram confirmados. O OpenDaylight devolveu HTTP 400 com `invalid-value` no T06. O GET posterior confirmou `mtu=1500`, e o Testtool registrou apenas os dois `get-config` desse caso. [Resultados da Fase 4](../results/20261205T220344Z-fase4/observations.md)

## Evidências esperadas
Crie `results/<run_id>/` para cada execução real. Guarde `environment.md`, `metrics.csv`, `summary.json`, `observations.md`, logs sanitizados e gráficos opcionais. O CSV medido usa o cabeçalho abaixo.

```csv
run_id,utc_timestamp,case_id,iteration,operation,http_status,elapsed_ms,expected_value,observed_value,success,error_category
```

Guardar evidências de T01/T02 (status e capabilities), T04/T05 (antes/depois, payload e leitura), T06 (erro e verificação posterior) e limitações. Excluir senhas, tokens, headers de autenticação, host keys privadas e outros segredos. Não publicar logs brutos.

## Limites da interpretação
Um nó, ambiente local, modelo artificial e sem tráfego de produção. O datastore simples do Testtool 11.0.2 substitui os dados a cada edição e mantém o estado por sessão NETCONF. Um `get-config` aberto em uma sessão SSH separada retornou `data` vazio após a sequência A/B. As respostas aos RPCs simulados `lock` e `commit` não demonstram bloqueio ou persistência reais. [Guia do Testtool](https://docs.opendaylight.org/projects/netconf/en/latest/testtool.html#supported-operations) · [Código-fonte publicado da versão 11.0.2](https://repo.maven.apache.org/maven2/org/opendaylight/netconf/netconf-testtool/11.0.2/netconf-testtool-11.0.2-sources.jar)
