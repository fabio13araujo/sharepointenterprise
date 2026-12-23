# Triagem de exportações sem autenticação

Use `scripts/triagem.py` com Python 3.9 ou superior, biblioteca padrão, a partir da pasta da skill. O script lê um CSV local por vez, sem rede, sem escrita no locatário e sem alteração do arquivo. Use cópias autorizadas em UTF-8 com ou sem BOM. Preserve o original. Não abra CSV não confiável com fórmulas habilitadas. Cada arquivo deve conter um único locatário, período e tipo de inventário. O script não autentica a procedência dos dados.

## Executar

```bash
python3 scripts/triagem.py uso uso.csv --dias 90
python3 scripts/triagem.py uso uso.csv --dias 90 --cota-manual --percentual 85
python3 scripts/triagem.py licencas licencas.csv --reserva 5
python3 scripts/triagem.py compartilhamento sites.csv --amostra 50
```

Exemplos de limiares locais para demonstrar o uso. Prefira a política informada. Na falta dela, declare os valores como hipótese de análise, sem classificar descumprimento. Para CSV delimitado por ponto e vírgula, acrescente `--separador ";"`. Use `--amostra 0` para retornar só totais. O código 0 significa leitura concluída, mesmo com alertas. O código 2 indica rejeição. Corrija a entrada antes de concluir. Não descarte linhas silenciosamente.

## Preparar a entrada

| Modo | Cabeçalhos obrigatórios com grafia exata | Interpretação |
|---|---|---|
| `uso` | `Site Id`, `Report Refresh Date`, `Report Period`, `Is Deleted`, `Last Activity Date`, `Storage Used (Byte)`, `Storage Allocated (Byte)` | CSV do Graph. Datas ISO AAAA-MM-DD, períodos 7, 30, 90 ou 180 com D opcional. Aceite true/false ou 1/0 para exclusão. Não misture MB do portal com bytes. |
| `licencas` | `SkuId`, `AppliesTo`, `CapabilityStatus`, `Enabled`, `ConsumedUnits` | Use a projeção do guia de automação. Saldo indicativo = unidades habilitadas menos consumidas para SKU de usuário habilitada. Investigue saldo baixo ou negativo e reconcilie com faturamento, grupos e erros de atribuição. |
| `compartilhamento` | `SiteKey`, `Coleta`, `SharingCapability`, `LimiteAprovado` | Use chave pseudônima única e guarde a correspondência localmente. Preencha `Identity` somente após leitura individual de Get-SPOSite sem Limit/Filter. O limite por site vem de política aprovada e exceção válida. Deixe vazio se desconhecido. |

No CSV de compartilhamento, use os valores técnicos de `SharingCapability` em ordem crescente de abertura. Um site mais restrito do que o teto não é um erro. Comparar configuração com um teto não comprova acesso, link ativo, exfiltração ou eficácia de outras políticas.

```csv
SiteKey,Coleta,SharingCapability,LimiteAprovado
EX01,Identity,ExternalUserAndGuestSharing,ExternalUserSharingOnly
EX02,Identity,ExistingExternalUserSharingOnly,Disabled
EX03,Limit,Disabled,Disabled
```

Nesse exemplo sintético, dois sites ultrapassam o teto informado e o terceiro precisa de nova coleta. Se o objetivo for identificar quem acessou dados, procure eventos do Purview com cobertura adequada.

## Preparar o CSV de compartilhamento a partir de sites autorizados

Em uma sessão SPO já verificada pelo guia de automação, substitua o host, a lista de sites e os tetos ilustrativos pelos alvos e decisões documentados. Trabalhe com lote pequeno, em pasta protegida. Não importe URLs ou código de arquivos não verificados. O exemplo não enumera arquivos, faz apenas consultas no locatário e não coloca a URL na saída. Uma linha sem resposta deve continuar visível como pendência.

```powershell
$hostEsperado = 'contoso.sharepoint.com'
$alvos = @(
    [pscustomobject]@{ Chave='EX01'; Url='https://contoso.sharepoint.com/sites/Piloto'; Teto='Disabled' }
)
$linhas = foreach ($alvo in $alvos) {
    $uri = [uri]$alvo.Url
    if ($uri.Scheme -ne 'https' -or $uri.Host -ne $hostEsperado -or
        -not $uri.IsDefaultPort -or $uri.UserInfo -or $uri.Query -or $uri.Fragment) {
        throw 'Endereço fora do escopo autorizado'
    }
    $metodo = 'Falha'
    $capacidade = ''
    try {
        $site = Get-SPOSite -Identity $uri.AbsoluteUri -ErrorAction Stop
        if ($site.Url.TrimEnd('/') -ne $uri.AbsoluteUri.TrimEnd('/')) { throw 'URL divergente' }
        $capacidade = [string]$site.SharingCapability
        $metodo = 'Identity'
    } catch {
        Write-Warning ("Coleta incompleta para " + $alvo.Chave)
    }
    [pscustomobject]@{ SiteKey=$alvo.Chave; Coleta=$metodo
        SharingCapability=$capacidade; LimiteAprovado=$alvo.Teto }
}
$linhas | Export-Csv -LiteralPath './sites.csv' -Encoding UTF8 -NoTypeInformation -NoClobber
```

Reconcile as linhas com a lista original antes de classificar. Para erros de sessão, escopo ou limitação de chamadas, suspenda a ampliação, registre falhas e corrija a origem antes de tentar novamente.

## Interpretar e agir

- `registro` começa em 1 após o cabeçalho e segue a ordem dos registros CSV, independentemente das quebras dentro de campos. Vários sinais podem corresponder ao mesmo registro. `amostra_truncada` afeta a lista de exemplos, não as contagens. A lista segue a ordem de entrada, sem ordenação por risco.
- Confira `base` e `periodo_dias` contra a janela do pedido. A análise de atividade usa a data de atualização do relatório. Datas ausentes ou inválidas não provam inatividade. Excluídos e registros de estado desconhecido ficam fora da avaliação de uso. Exija uma cota manual confirmada para interpretar percentuais. Em alocação automática examine capacidade compartilhada no centro de administração.
- Verifique se existem várias linhas para a mesma chave, se o relatório anonimiza dados e se o escopo está completo. Não desative a anonimização para facilitar a análise. Não inferir ausência de proprietário de um campo vazio. Sem sinal nos testes não significa conformidade.
- Ao receber CSV localizado, mapeie colunas e unidades explicitamente em cópia de trabalho. Se faltar ID ou houver unidade ambígua, limite a análise às métricas sustentadas. Registre excluídos, lacunas, amostra e hipóteses no relatório.

[Esquema do CSV em inglês](https://learn.microsoft.com/en-us/graph/api/reportroot-getsharepointsiteusagedetail?view=graph-rest-1.0) · [Métricas de utilização](https://learn.microsoft.com/pt-br/microsoft-365/admin/activity-reports/sharepoint-site-usage-ww?view=o365-worldwide) · [Anonimização](https://learn.microsoft.com/pt-br/troubleshoot/microsoft-365/admin/miscellaneous/reports-show-anonymous-user-name) · [Cotas de armazenamento](https://learn.microsoft.com/pt-br/sharepoint/manage-site-collection-storage-limits) · [Coleta por identidade](https://learn.microsoft.com/pt-br/powershell/module/microsoft.online.sharepoint.powershell/get-sposite?view=sharepoint-ps) · [Atributos de licença](https://learn.microsoft.com/pt-br/graph/api/resources/subscribedsku?view=graph-rest-1.0)
