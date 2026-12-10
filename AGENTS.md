# Instruções para o Codex

## Objetivo e limites
- Trabalho acadêmico individual sobre NETCONF e OpenDaylight. Entrega 10/12/2026; arguição 15/12/2026.
- Implemente o menor laboratório reproduzível possível, usando Python e o simulador oficial. Priorize evidência da conexão ODL → NETCONF e leitura/escrita confirmada.
- Leia `docs/PLANO.md`, `docs/AMBIENTE.md`, `docs/EXPERIMENTO.md` e `docs/REFERENCIAS.md` antes de modificar arquivos.
- Trabalhe por fases. Na primeira interação execute apenas diagnóstico e preparação do ambiente, peça autorização para instalar dependências do sistema ou baixar binários grandes, e relate bloqueios.
- Não altere configurações de rede do sistema, firewall, serviços externos ou repositórios alheios. Use somente loopback e laboratório isolado. Não use sudo sem autorização explícita. Não publique portas na internet. Verifique interfaces de escuta e proteja credenciais; o simulador pode aceitar qualquer senha.
- Não exponha chaves, senhas ou cabeçalhos Authorization; não salve segredos em logs, capturas ou Git. Não desative verificações de segurança fora do ambiente isolado.
- Consulte documentação da versão escolhida; registre versões, hashes, comandos e mudanças. Não misture endpoints de releases diferentes sem confirmação. Não assuma que os exemplos deste plano já foram testados.
- Não invente métricas, capturas, saídas, testes ou resultados. Diferencie teste unitário, expectativa, teste real e não executado. Não esconda erros.

## Implementação sugerida
1. Validar Java, Python, memória, portas e downloads; iniciar controlador e features necessárias.
2. Subir Testtool e comprovar sessão SSH/NETCONF, capabilities e mount no ODL.
3. Criar `scripts/experiment.py` para operações RESTCONF; implementar leitura, escrita e confirmação com checagem semântica. Preferir `requests` com versão fixada ou urllib; documentar escolha.
4. Criar `scripts/analyze.py` para sumarizar CSV e gerar gráficos (matplotlib opcional). Manter dependências fixadas e comandos reproduzíveis.
5. Criar testes unitários sem rede e testes de integração explicitamente habilitados, não confundir os dois.
6. Salvar evidências reais em `results/<run_id>/`, sanitizadas; documentar limitações e atualizar checklist do plano.

## Qualidade
- Código pequeno e legível, timeouts finitos, erros explícitos, sem retries ocultos na medição.
- Parâmetros por ambiente/CLI; não usar credenciais de produção. Sem abstrações desnecessárias.
- Pare após cada fase com resumo do que foi executado, arquivos alterados, evidências e próximos passos. Não avance para slides antes do experimento mínimo validado.
