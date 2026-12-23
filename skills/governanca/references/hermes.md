# SharePoint Enterprise no Hermes Agent

## Uso nativo

No plugin, carregue `sharepoint-enterprise:governanca` para auditoria e `sharepoint-enterprise:administracao` para suporte. Use `/spo2 status` e `/spo2 demo` em mensagens separadas. Para o diagnóstico, selecione `/spo2 auditar compartilhamento`, `/spo2 auditar uso` ou `/spo2 auditar licencas`. Experimente `/spo2 plano S01` no laboratório. A proposta não altera o site.

No modo independente, recarregue os atalhos com `/reload skills`. Envie `/sharepoint-enterprise-v2 Faça a demonstração offline`. Sem acesso às ferramentas de execução, explique apenas o resultado esperado. O exemplo contém cinco registros fictícios, dois acima do limite, dois inconclusivos e um dentro do limite.

O operador precisa de Python 3.10 ou superior para os scripts. Os caminhos relativos partem da pasta desta skill. No Windows troque `python3` por `py -3`. Nenhum dos comandos seguintes autentica com a Microsoft.

```bash
python3 -I -B scripts/spo_v2.py diagnostico
python3 -I -B scripts/spo_v2.py demo
python3 -I -B scripts/verificar.py
```

No plugin, as preferências ficam em `plugins.entries.sharepoint-enterprise.settings`. O campo `perfil` recebe o diretório absoluto do perfil de dados. Os booleanos `memoria` e `graph` começam desativados. A memória permite apenas consulta pelo plugin. O Graph exige a configuração adicional do [guia de conectores](conectores.md). Ao alterar a configuração reinicie o processo do Hermes. Não compartilhe um perfil entre organizações.

## Preparar um perfil por cliente

1. Fora da pasta da skill, reserve uma pasta local protegida para cada organização e ambiente. Separe as identidades de execução e os volumes de dados. Use uma pasta por perfil do Hermes. Evite compartilhar acesso de terminal entre organizações.
2. Copie `assets/perfil.exemplo.json` como `perfil.json` para a pasta do cliente. Troque o alias, o UUID do tenant e o host do SharePoint. Não inclua segredos. O exemplo é fictício. Use host comercial de sites, sem protocolo. Use o mesmo separador nos CSV desse perfil.
3. Coloque os arquivos autorizados na pasta do perfil, sem links simbólicos. Use `compartilhamento.csv`, `uso.csv` e `licencas.csv` conforme a necessidade. Cada arquivo pode ter até 80 MiB. Para maiores, divida em lotes mutuamente exclusivos e reconcilie as chaves. A ferramenta não comprova de qual organização veio um CSV. Confira essa origem externamente. Em laboratório, copie `assets/demonstracao.csv` como `compartilhamento.csv` e mantenha o perfil de exemplo.
4. Confirme os critérios locais. `dias` é o limiar de inatividade a revisar. `reserva` é o saldo de licenças a sinalizar inclusive. `cota_manual_percentual` fica nulo para cotas automáticas e só recebe inteiro de 1 a 100 depois de confirmar cota manual. Os valores do exemplo não constituem política da Microsoft.

```bash
python3 -I -B scripts/spo_v2.py --perfil "/dados/cliente-a" auditar compartilhamento
python3 -I -B scripts/spo_v2.py --perfil "/dados/cliente-a" auditar uso
python3 -I -B scripts/spo_v2.py --perfil "/dados/cliente-a" auditar licencas
python3 -I -B scripts/spo_v2.py --perfil "/dados/cliente-a" plano S01
```


## Ativar memória operacional quando houver autorização

```bash
python3 -I -B scripts/spo_v2.py --perfil "/dados/cliente-a" --memoria registrar compartilhamento
python3 -I -B scripts/spo_v2.py --perfil "/dados/cliente-a" --memoria historico compartilhamento
```

O registro é explícito. O SQLite local `memoria.sqlite3` vincula organização, tenant e host, sem armazenar chaves dos sites ou conteúdo. Guarda as últimas 90 coletas por modalidade e retorna as duas mais recentes. Repetir registrar cria outra coleta. A leitura não coleta novos dados. A variação de registros sinalizados inclui pendências. Só interprete tendência com população, períodos, cobertura e políticas equivalentes. A base não é um log inviolável. Proteja o volume e backups. Defina retenção temporal e exclusão conforme a organização. Essa memória é independente da memória conversacional do Hermes.

[Documentação de plugins](https://hermesagent.com/docs/developer-guide/plugins) · [Skills do Hermes](https://hermesagent.com/docs/user-guide/features/skills)
