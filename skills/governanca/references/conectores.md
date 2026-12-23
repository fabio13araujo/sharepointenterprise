# Conectores e autonomia supervisionada

## Matriz de autorização

| Ação | Executor | Condição prévia | Critério de aceite |
|---|---|---|---|
| Diagnóstico ou demonstração | Ferramenta nativa ou CLI | Sem credenciais | Identificar fonte fictícia |
| Triagem e plano | Ferramenta nativa ou CLI | Perfil e arquivo local autorizados | Conferir período, cobertura e lacunas |
| Registrar histórico | CLI do operador | Memória ativada e retenção aceita | Registro apenas de totais, perfil e horário |
| Ler o tenant ou site | Graph GET | Consentimento, certificado, perfil e permissão explícita do processo | Resposta limitada à operação e alvo esperados |
| Reduzir compartilhamento de um site | Administrador em PowerShell dedicado | Mudança aprovada, prévia, estado inicial e verificação humana independente | Releitura e testes positivos e negativos |
| Ampliar acesso, excluir, expurgar ou remover retenção | Fora das ferramentas automáticas | Processo específico da organização | Nunca inferir autorização a partir de pedido de auditoria |

O nível mais restritivo prevalece. Não usar ferramentas genéricas do terminal para contornar restrições de um perfil. Políticas de acesso devem ser aplicadas por infraestrutura que o agente não controle. Uma revisão em linguagem natural não comprova autorização.

## Graph v1.0 opcional, somente leitura

A implementação cobre nuvem comercial e host principal no padrão `empresa.sharepoint.com`. Crie um perfil separado para cada geografia suportada. Não use este cliente para nuvens com outros endpoints. Somente consultas de metadados e de política estão implementadas. CSV e histórico continuam independentes da API.

1. Use uma aplicação dedicada do Entra, com certificado de serviço protegido pelo operador. Para consulta de sites específicos avalie `Sites.Selected` com concessão explícita de leitura por recurso. Valide no endpoint do piloto. A consulta por caminho lista `Sites.Read.All` como menor permissão de aplicativo documentada. Valide a viabilidade da concessão restrita antes da implantação. Se o escopo selecionado for insuficiente no ambiente, interrompa e reavalie a arquitetura. Não eleve automaticamente.
2. Para `GET /admin/sharepoint/settings`, exija consentimento para `SharePointTenantSettings.Read.All`. Recomenda-se outra identidade e outro processo para essa função. Use `sites: {}` nesse caso. O token usa `.default` e herda as permissões de aplicativo consentidas. Verifique que a identidade não tem concessões desnecessárias.
3. Instale o pacote `azure-identity` no ambiente exclusivo do conector, com versão revisada pela empresa. O código usa `CertificateCredential` com arquivo PEM ou PKCS12 compatível sem senha interativa. Quando a política só admitir chave não exportável, use um conector institucional autorizado ou mantenha o modo offline. Não armazene certificado, chave privada ou token na skill, no chat ou no perfil JSON. Informe somente o caminho de um arquivo restrito em volume protegido do executor.
4. Substitua `graph: null` no perfil por um objeto como o abaixo. Use UUID real da aplicação, caminho local absoluto do serviço e aliases pseudônimos autorizados. O endereço completo do site é composto pelo host do perfil e pelo caminho cadastrado. Não aceite URLs de tickets.

```json
{
  "client_id": "22222222-2222-4222-8222-222222222222",
  "certificado": "/volume-restrito/identidade.pem",
  "sites": {"S01": "/sites/Piloto"},
  "ler_politica": false
}
```

5. No plugin, habilite `graph` somente em ambiente isolado. Na CLI, ative `--permitir-graph` no processo dedicado e permita somente as ferramentas necessárias. O caminho do piloto aceita um segmento simples em `/sites/` ou `/teams/`. Não há expansão de grupos, acesso a conteúdo ou escrita. Exemplos para operador autorizado, após conferir o perfil e a licença.

```bash
python3 -I -B scripts/spo_v2.py --perfil "/dados/cliente-a" --permitir-graph site S01
python3 -I -B scripts/spo_v2.py --perfil "/dados/politica-a" --permitir-graph politica
```

No piloto, teste também alias negado e resposta divergente. A consulta de metadados valida o host e a URL devolvidos. Ela não mede compartilhamento efetivo de um site. A consulta organizacional não revela concessões individuais. Revalide a conta, permissões e identidade em cada ambiente. A execução não segue redirecionamentos. Em 429 ou 503 há até duas repetições automáticas com espera limitada. Se o servidor exigir espera maior, a operação para. Para 401, 403 ou resultado incerto, revise a configuração e o horário da consulta no serviço sem registrar tokens.

[Autenticação por certificado](https://learn.microsoft.com/en-us/python/api/azure-identity/azure.identity.certificatecredential?view=azure-python) · [Permissões selecionadas](https://learn.microsoft.com/pt-br/graph/permissions-selected-overview) · [Site por caminho](https://learn.microsoft.com/en-us/graph/api/site-getbypath?view=graph-rest-1.0) · [Configurações do SharePoint](https://learn.microsoft.com/pt-br/graph/api/sharepointsettings-get?view=graph-rest-1.0) · [Limitação do Graph](https://learn.microsoft.com/en-us/graph/throttling)

## Uma correção assistida, com escopo limitado

As ferramentas do plugin apenas preparam planos. Reserve mudanças para um administrador em sessão independente, com autorização e evidências registradas. Antes de qualquer intervenção, confirme o alvo, o limite aprovado, as exceções e o impacto em parceiros e links. Faça uma prévia em homologação e registre o estado anterior para contingência.

- Confirme a política por identidade e no portal. Teste acesso de colaborador autorizado e impossibilidade de uso anônimo com material sintético. Revogar concessões específicas exige um fluxo próprio. Ampliar o teto novamente pode reativar links antigos. Suspenda o piloto se o acesso crítico falhar, preserve evidências e só restaure configuração anterior após avaliação e autorização específicas.

[Get-SPOSite](https://learn.microsoft.com/pt-br/powershell/module/microsoft.online.sharepoint.powershell/get-sposite?view=sharepoint-ps) · [Set-SPOSite](https://learn.microsoft.com/pt-br/powershell/module/microsoft.online.sharepoint.powershell/set-sposite?view=sharepoint-ps) · [Conexão SPO](https://learn.microsoft.com/en-us/powershell/module/microsoft.online.sharepoint.powershell/connect-sposervice?view=sharepoint-ps) · [Política do site](https://learn.microsoft.com/pt-br/sharepoint/change-external-sharing-site)
