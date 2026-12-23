# PowerShell e Microsoft Graph para administração

## Escolher a sessão e validar o destino

Use sessões isoladas, autenticação moderna, estações administrativas autorizadas e módulos oficiais. Verifique versões disponíveis com `Get-Module -ListAvailable` e sintaxe local com `Get-Command NOME -Syntax`. Instalar, atualizar, registrar aplicativos e consentir são operações separadas. Não instale módulos ou conceda privilégios como efeito colateral de uma consulta. Substitua exemplos somente por valores conferidos no contexto autorizado. Não copie tokens, URLs pré-autenticadas, cookies, segredos ou dados de dispositivo para o chat. Use pastas protegidas e vazias por execução. Evite sincronização e sobrescrita involuntárias.

| Necessidade | Método mínimo a verificar | Cuidado |
|---|---|---|
| Políticas de sites | Centro do SharePoint ou módulo Microsoft.Online.SharePoint.PowerShell com Administrador do SharePoint | Autorização sobre arquivos é separada |
| Uso de sites | Graph v1.0, `Reports.Read.All`, função delegada que veja o detalhe, como Leitor de Relatórios | Relatórios de resumo podem omitir o detalhe |
| Capacidade de licenças | `GET /subscribedSkus`, `LicenseAssignment.Read.All` | Verificar função delegada, como Leitores de Diretório, plano e saldo no centro |
| Saúde dos serviços | `GET /admin/serviceAnnouncement/healthOverviews`, `ServiceHealth.Read.All` | Diferenciar aviso geral de incidente do locatário |
| Exchange | Módulo ExchangeOnlineManagement e RBAC do Exchange compatível com o cmdlet e destinatário | Escopo gravável e de leitura podem divergir |

[Shell do SharePoint](https://learn.microsoft.com/pt-br/powershell/sharepoint/sharepoint-online/connect-sharepoint-online) · [Conexões do Graph](https://learn.microsoft.com/pt-br/powershell/microsoftgraph/authentication-commands) · [Migração de módulos antigos](https://learn.microsoft.com/pt-br/powershell/microsoftgraph/migration-steps) · [Autorização dos relatórios](https://learn.microsoft.com/pt-br/graph/reportroot-authorization) · [Permissões de SKUs](https://learn.microsoft.com/pt-br/graph/api/subscribedsku-list?view=graph-rest-1.0) · [Integridade](https://learn.microsoft.com/pt-br/graph/api/serviceannouncement-list-healthoverviews?view=graph-rest-1.0) · [Sessão do Exchange](https://learn.microsoft.com/pt-br/powershell/exchange/connect-to-exchange-online-powershell?view=exchange-ps)

## Ler o SharePoint Online

Em PowerShell 7 no Windows, importe o módulo SPO com `-UseWindowsPowerShell`. Em Windows PowerShell compatível, use a importação normal. Confirme endereço do centro de administração da geografia, conta e host do site antes da coleta. Confira os pré-requisitos do cmdlet. As referências de Get-SPOSite e Set-SPOSite indicam Administrador do SharePoint Online e administrador do conjunto de sites. Não se autoatribua acesso ao conteúdo. Use o portal ou evidência autorizada se faltar escopo. Use uma conexão SPO por sessão. Os exemplos de domínio são da nuvem comercial.

```powershell
$ErrorActionPreference = 'Stop'
$adminUrl = 'https://contoso-admin.sharepoint.com'
$siteUrl = 'https://contoso.sharepoint.com/sites/Piloto'
Connect-SPOService -Url $adminUrl
try {
    Get-SPOTenant | Select-Object SharingCapability, SharingDomainRestrictionMode
    $s = Get-SPOSite -Identity $siteUrl
    if ($s.Url.TrimEnd('/') -ne $siteUrl.TrimEnd('/')) { throw 'URL divergente' }
    $s | Select-Object Url, Template, SharingCapability, SharingDomainRestrictionMode,
        SensitivityLabel, LockState, StorageUsageCurrent, StorageQuota
} finally { Disconnect-SPOService }
```

Para inventário autorizado de todo o escopo use `Get-SPOSite -Limit All | Select-Object Url` somente para descobrir endereços. Separe sites pessoais, redirecionamentos, excluídos e outras geografias. `-Limit` ou `-Filter` podem deixar propriedades com valores padrão, inclusive compartilhamento, rótulo e domínios. Reconsulte cada alvo autorizado por `-Identity` sem esses parâmetros. Não use `-Detailed` como solução. Registre falhas e cobertura, limite concorrência e evite percorrer todo o locatário para responder sobre um site. Compare o resultado com o portal se houver valores ausentes.

[Connect-SPOService](https://learn.microsoft.com/pt-br/powershell/module/microsoft.online.sharepoint.powershell/connect-sposervice?view=sharepoint-ps) · [Limitações de Get-SPOSite](https://learn.microsoft.com/pt-br/powershell/module/microsoft.online.sharepoint.powershell/get-sposite?view=sharepoint-ps) · [Get-SPOTenant](https://learn.microsoft.com/pt-br/powershell/module/microsoft.online.sharepoint.powershell/get-spotenant?view=sharepoint-ps) · [Desconexão](https://learn.microsoft.com/pt-br/powershell/module/microsoft.online.sharepoint.powershell/disconnect-sposervice?view=sharepoint-ps)

## Exportar uma fonte por sessão do Microsoft Graph

Em um processo novo, use somente o escopo necessário. Confirme o GUID, a nuvem e a conta administrativa antes de usar a sessão. Solicitação inesperada de consentimento exige análise separada. O exemplo abaixo recebe variáveis já verificadas e um diretório local protegido. Confira antes se a função delegada permite a operação. Escolha apenas um modo por chamada.

```powershell
function Exportar-DadosAdministrativos {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][guid]$TenantId,
        [Parameter(Mandatory)][string]$Conta,
        [Parameter(Mandatory)][ValidateSet('uso','licencas')][string]$Modo,
        [Parameter(Mandatory)][string]$Pasta
    )
    $ErrorActionPreference = 'Stop'
    if (Get-MgContext) { throw 'Use outro processo sem sessão Graph ativa' }
    if (-not (Test-Path -LiteralPath $Pasta -PathType Container)) { throw 'Pasta inválida' }
    $arquivo = Join-Path $Pasta ($Modo + '.csv')
    if (Test-Path -LiteralPath $arquivo) { throw 'Destino já existe' }
    $escopo = if ($Modo -eq 'uso') { 'Reports.Read.All' } else { 'LicenseAssignment.Read.All' }
    try {
        Connect-MgGraph -Environment Global -TenantId ($TenantId.ToString()) -Scopes $escopo -ContextScope Process -NoWelcome
        $ctx = Get-MgContext
        if (-not $ctx -or $ctx.TenantId -ne $TenantId.ToString() -or
            $ctx.Account -ne $Conta -or ($ctx.Environment -and $ctx.Environment -ne 'Global') -or
            $ctx.AuthType -ne 'Delegated' -or $ctx.Scopes -notcontains $escopo) {
            throw 'Contexto diferente do autorizado'
        }
        if ($Modo -eq 'uso') {
            Get-MgReportSharePointSiteUsageDetail -Period D180 -OutFile $arquivo
        } else {
            Get-MgSubscribedSku -All |
                Select-Object SkuId, SkuPartNumber, AppliesTo, CapabilityStatus,
                    @{Name='Enabled';Expression={$_.PrepaidUnits.Enabled}}, ConsumedUnits |
                Export-Csv -LiteralPath $arquivo -NoTypeInformation -Encoding UTF8 -NoClobber
        }
        if ((Get-Item -LiteralPath $arquivo).Length -eq 0) { throw 'Exportação vazia' }
    } finally { if (Get-MgContext) { Disconnect-MgGraph | Out-Null } }
}
```

A função requer Microsoft.Graph.Authentication e, conforme o modo, Microsoft.Graph.Reports ou Microsoft.Graph.Identity.DirectoryManagement. Ajuste D180 ao período requerido entre D7, D30, D90 e D180. Em falha, isole arquivos parciais e recomece em pasta nova. Confira cabeçalho, data e cobertura antes de usar o resultado. O download REST do relatório pode redirecionar para uma URL temporária já autenticada. Use o SDK ou valide o destino, nunca registre essa URL nem encaminhe o cabeçalho Authorization ao host de download.

[Connect-MgGraph](https://learn.microsoft.com/pt-br/powershell/module/microsoft.graph.authentication/connect-mggraph?view=graph-powershell-1.0) · [Relatório de sites](https://learn.microsoft.com/pt-br/powershell/module/microsoft.graph.reports/get-mgreportsharepointsiteusagedetail?view=graph-powershell-1.0) · [Contrato do relatório](https://learn.microsoft.com/pt-br/graph/api/reportroot-getsharepointsiteusagedetail?view=graph-rest-1.0) · [Get-MgSubscribedSku](https://learn.microsoft.com/pt-br/powershell/module/microsoft.graph.identity.directorymanagement/get-mgsubscribedsku?view=graph-powershell-1.0) · [Campos de SKU](https://learn.microsoft.com/pt-br/graph/api/resources/subscribedsku?view=graph-rest-1.0)

## Operar em escala

- Prefira Graph v1.0 e SDK atual, valide versão e disponibilidade na nuvem alvo. Consulte a referência antes de sugerir beta ou substituir APIs legadas. Confira a distinção entre permissões delegadas, de aplicativo e RBAC. Para rotinas não assistidas, prefira identidade gerenciada ou certificado protegido quando suportados. Defina dono, rotação, validade e revogação.
- Para acesso restrito de um aplicativo a sites, avalie `Sites.Selected`. Verifique consentimento do escopo, concessão explícita sobre o recurso com função apropriada e token com permissão correspondente. Use identidade de provisionamento separada. Teste um site permitido e outro negado. Investigue concessões amplas paralelas que tornem o teste inválido. Não aumente o escopo por causa de um 403.
- Para coleções Graph siga `@odata.nextLink` integralmente no host autorizado até desaparecer. Para 429 respeite `Retry-After`, use recuo exponencial com variação aleatória e limite de tentativas na ausência dele. Trate falhas individuais em lotes. Para 401 revalide a sessão. Para 403 investigue escopo, consentimento, papel, política e recurso. Para 404 confirme o ID e o contexto. Em 409/412 releia o estado e recalcule a diferença. Em falha ambígua de escrita reconcilie antes de repetir.
- Use chaves estáveis, lotes pequenos, checkpoint por objeto, limite de erros e retomada sem duplicar operações. Para cada alteração valide que o estado ainda corresponde à captura inicial. Implemente `SupportsShouldProcess` e chame `$PSCmdlet.ShouldProcess()` em funções próprias de escrita. Não prometa que `-WhatIf` existe sem conferir o cmdlet e efeitos indiretos. Registre somente metadados necessários.

[Permissões selecionadas](https://learn.microsoft.com/pt-br/graph/permissions-selected-overview) · [Permissões do Graph](https://learn.microsoft.com/pt-br/graph/permissions-reference) · [Paginação](https://learn.microsoft.com/pt-br/graph/paging) · [Limitação de chamadas](https://learn.microsoft.com/pt-br/graph/throttling) · [Revisão de consentimento](https://learn.microsoft.com/pt-br/entra/identity/enterprise-apps/manage-consent-requests)
