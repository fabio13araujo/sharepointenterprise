# SharePoint Enterprise 2.1.0 para Hermes Agent

O plugin `sharepoint-enterprise` reúne **duas skills nativas, oito ferramentas e o comando `/spo2`**. Você pode começar pela demonstração sem credenciais da Microsoft. A configuração do modelo e a política de acesso do seu Hermes continuam valendo.

## Instalar pelo GitHub

Use o terminal do ambiente em que o Hermes Agent roda. O repositório é privado. Configure antes o acesso de leitura do Git ao repositório nesse ambiente. Não inclua credenciais no comando ou no chat. Se já instalou o mesmo plugin manualmente, preserve suas alterações fora da pasta de plugins e evite carregar duas cópias.

```bash
hermes plugins install fabio13araujo/sharepointenterprise --enable
hermes plugins list
```

Confira a ativação de `sharepoint-enterprise` e reinicie o Hermes. As duas skills são registradas pelo plugin. A demonstração usa apenas a biblioteca padrão do Python. Consulte a [documentação de plugins do Hermes](https://hermesagent.com/docs/user-guide/features/plugins) para configuração de acesso a repositórios privados.

## Primeiro uso

Envie cada comando em uma mensagem no Hermes.

```text
/spo2 status
/spo2 demo
/spo2 ajuda
```

Com a configuração inicial, o status indica oito ferramentas, as duas skills registradas, perfil de dados nulo e consultas Graph desativadas. A demonstração usa cinco registros fictícios. Dois excedem o limite aprovado, dois têm evidência insuficiente e um está dentro do limite.

| Skill registrada | Quando usar |
|---|---|
| `sharepoint-enterprise:administracao` | Planejamento, acesso, sites, OneDrive, Teams, Exchange, Entra ID, proteção de dados e continuidade. |
| `sharepoint-enterprise:governanca` | Auditoria, consumo, licenças, revisão de compartilhamento, histórico e consultas autorizadas. |

Para carregar a skill explicitamente, peça ao agente que use `skill_view("sharepoint-enterprise:administracao")` ou `skill_view("sharepoint-enterprise:governanca")`. Os nomes têm o prefixo do plugin, conforme a [API de skills incorporadas](https://hermesagent.com/docs/developer-guide/plugins).

> Use sharepoint-enterprise:administracao para investigar por que uma pessoa acessa a equipe do Teams e recebe acesso negado a uma biblioteca. Liste as evidências mínimas e proponha dois testes sem alterar permissões.

> Use sharepoint-enterprise:governanca no perfil de laboratório. Separe os sites acima do limite dos casos inconclusivos. Prepare um plano para S01 e explique por que S03 deve permanecer como está.

## Ferramentas nativas

| Chat | Ferramenta | Resultado |
|---|---|---|
| `/spo2 status` | `spo2_status` | Versão, alias do perfil, opções habilitadas e dependências locais. Não testa autenticação. |
| `/spo2 demo` | `spo2_demo` | Análise reproduzível de cinco sites fictícios. |
| `/spo2 guia acesso` | `spo2_guia` | Procedimento ou modelo solicitado. |
| `/spo2 auditar compartilhamento` | `spo2_auditar` | Contagens do CSV. Aceita também `uso` e `licencas`. |
| `/spo2 plano S01` | `spo2_plano` | Proposta de revisão, solicitação de evidência ou manutenção do estado. |
| `/spo2 historico uso` | `spo2_historico` | Até duas coletas registradas pelo operador quando a leitura está habilitada. |
| `/spo2 site S01` | `spo2_site` | Identidade e datas de um site autorizado pelo alias no Graph. |
| `/spo2 politica` | `spo2_politica` | Configurações gerais selecionadas mediante autorização no Graph. |

Para consultar a orientação geral, use `/spo2 guia principal`. Os temas técnicos são `acesso`, `automacao`, `conectores`, `continuidade`, `hermes`, `identidade`, `operacoes`, `protecao`, `servicos`, `sharepoint` e `triagem`. Os modelos são `avaliacao`, `incidente`, `mudanca`, `site` e `migracao`.

Os resultados ficam disponíveis na conversa. Em `compartilhamento`, interprete `classificacao.acima_do_limite`, `classificacao.evidencia_insuficiente` e `classificacao.dentro_do_limite` separadamente. O número de registros sinalizados inclui evidências pendentes. Uma configuração acima do teto não comprova que uma pessoa acessou o conteúdo.

## Laboratório opcional

Copie a pasta `laboratorio` para fora do diretório do plugin antes de configurar o caminho. Ela contém um perfil fictício e três arquivos CSV. Para testar com ela, mescle o trecho no `config.yaml` do perfil, preservando as outras configurações e a lista `enabled`. Substitua o caminho pela pasta absoluta do laboratório. No Windows use, por exemplo, `C:/Piloto/laboratorio`.

```yaml
plugins:
  entries:
    sharepoint-enterprise:
      settings:
        perfil: "/dados/piloto/laboratorio"
        memoria: false
        graph: false
```

Reinicie o Hermes. Confira `/spo2 status` e procure `laboratorio`. O nome é uma declaração do perfil, não uma verificação da origem dos CSV.

| Ensaio | Resultado esperado |
|---|---|
| `/spo2 auditar uso` | Três registros. Um para revisão de atividade e outro sem data de atividade. |
| `/spo2 auditar licencas` | Três registros. Um saldo a revisar e uma SKU organizacional fora da análise. |
| `/spo2 plano S01` | Revisão humana. O resultado contém `executado` igual a `false`. |
| `/spo2 plano S02` | Nova coleta individual por identidade. |
| `/spo2 plano S03` | Manter o compartilhamento desabilitado. |
| `/spo2 site S01` | Acesso recusado com o Graph desligado. |

Concluído o teste, deixe `perfil` vazio e reinicie. Para usar dados autorizados, crie uma pasta protegida por organização e ambiente. Copie `skills/governanca/assets/perfil.exemplo.json` para `perfil.json` nessa pasta e ajuste os parâmetros. Confirme as colunas em `/spo2 guia triagem`. Use arquivos UTF-8 de até 80 MiB. Não misture períodos nem organizações.

## Limites de acesso

- Isole o perfil do Hermes, a conta de execução, a rede e a pasta de dados por organização. Revise quem acessa o gateway, o histórico das conversas e as ferramentas de terminal. Não forneça segredos ao modelo.
- `memoria: true` autoriza o plugin a ler agregados locais no arquivo `memoria.sqlite3`. O registro de cada coleta exige uma ação separada do operador, descrita em `/spo2 guia hermes`. A leitura reconstrói os campos reconhecidos sem regravar registros antigos.
- `graph: true` é opcional. Antes de habilitar, revise `/spo2 guia conectores`. O conector exige `azure-identity` no ambiente Python do Hermes, aplicação no Entra, certificado protegido, consentimento e alvos configurados no perfil. Mantenha-o desligado se o agente puder ler a chave privada pelo terminal. As únicas operações conectadas são consultas de site e política. Para auditorias em lote, use os CSV autorizados.
- As oito ferramentas não alteram o Microsoft 365. Aplique a política de mudanças da organização antes de qualquer intervenção.
- Confira as referências da Microsoft para [sites por caminho](https://learn.microsoft.com/en-us/graph/api/site-getbypath?view=graph-rest-1.0), [políticas do SharePoint](https://learn.microsoft.com/pt-br/graph/api/sharepointsettings-get?view=graph-rest-1.0) e [permissões selecionadas](https://learn.microsoft.com/pt-br/graph/permissions-selected-overview). Os guias técnicos remetem ao [SharePoint](https://learn.microsoft.com/pt-br/sharepoint/) e ao [Microsoft 365](https://learn.microsoft.com/pt-br/microsoft-365/?view=o365-worldwide).

## Diagnóstico

Na raiz do repositório, use os comandos abaixo. No Windows substitua `python3` por `py -3`.

```bash
python3 -I -B skills/governanca/scripts/verificar.py
hermes plugins doctor . --ci
python3 -I -B testes/verificar_plugin.py
hermes plugins list
```

Se `/spo2` estiver ausente, confira a versão, o perfil ativo e a habilitação do plugin. O Doctor em modo de isolamento `host` pode não executar plugins de terceiros. Nesse caso, use um perfil de desenvolvimento apropriado para validação, preservando a política da produção. Os testes locais simulam o contexto do Hermes e as respostas do Graph. Valide o carregamento real no seu perfil.

Para desativar, use `hermes plugins disable sharepoint-enterprise` e reinicie o processo do Hermes. A gestão dos arquivos de dados externos cabe à organização.
