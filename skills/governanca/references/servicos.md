# Exchange Online, Teams, Microsoft 365 Apps e dispositivos

## Configurar domínio ou alterar entrega

- Confirme titularidade, ambiente de DNS, subdomínios, domínios aceitos, serviços ativos, TTL, conectores, gateways, aplicativos que enviam como o domínio e cenários híbridos. Capture os registros atuais. Use o TXT fornecido pelo assistente para validar a propriedade quando apropriado. Nunca invente destinos MX ou valores de verificação.
- Separe verificação do domínio e corte do fluxo. Prepare destinatários, aliases e roteamento antes do MX. Para SPF consolide emissores legítimos em um único registro SPF por nome, valide limites de consultas e evite autorizações amplas. Para DKIM publique os seletores fornecidos ao locatário, ative e confira a assinatura. Para DMARC revise alinhamento e relatórios, evoluindo a política com base em evidências de envio legítimo.
- Teste envio e recebimento internos e externos, encaminhamento autorizado, aplicativos, falhas TLS e rejeição esperada. Examine cabeçalhos sanitizados e rastreamento. Se ocorrer falha, restaure registros e rotas capturados conforme o plano, considerando cache, filas e mensagens em trânsito.

[Domínio personalizado](https://learn.microsoft.com/pt-br/microsoft-365/admin/setup/add-domain?view=o365-worldwide) · [Autenticação de e-mail](https://learn.microsoft.com/pt-br/defender-office-365/email-authentication-about) · [Conectores de fluxo](https://learn.microsoft.com/pt-br/exchange/mail-flow-best-practices/use-connectors-to-configure-mail-flow/use-connectors-to-configure-mail-flow)

## Localizar uma mensagem

1. Obtenha janela UTC, remetente e destinatário mínimos, ID de mensagem e código de não entrega sanitizado. Compare problema de um destinatário com falha geral. Verifique a Integridade do serviço.
2. Use o rastreamento no centro do Exchange ou `Get-MessageTraceV2` em sessão exclusiva autenticada. O exemplo abaixo requer `$operador`, `$tenantEsperado` e `$destinatario` validados. Não cole a saída nominal no chat.

```powershell
$ErrorActionPreference = 'Stop'
Connect-ExchangeOnline -UserPrincipalName $operador -ShowBanner:$false
try {
    $cx = @(Get-ConnectionInformation)
    if ($cx.Count -ne 1 -or $cx[0].TenantID -ne $tenantEsperado -or
        $cx[0].UserPrincipalName -ne $operador) { throw 'Confira a conexão' }
    $fim = [datetime]::UtcNow
    Get-MessageTraceV2 -RecipientAddress $destinatario -StartDate $fim.AddHours(-2) -EndDate $fim |
        Select-Object Received, Status, MessageTraceId
} finally { Disconnect-ExchangeOnline -Confirm:$false }
```

3. Para resultados truncados, repita a consulta sem a projeção de colunas e guarde o resultado apenas em ambiente protegido. Consulte os limites atuais por janela e volume. Use o horário de recebimento e endereço do último registro em `-EndDate` e `-StartingRecipientAddress` conforme a referência. Não conclua ausência a partir de recorte parcial.
4. Falhou → examine NDR, domínio, conector, regra e autenticação. Pendente → procure fila, incidente e falha temporária. Entregue → avalie regras de caixa, cliente, pasta, redirecionamento e delegações. Quarentena → verifique veredito e políticas no Defender. Antes de liberar, valide a mensagem e o alcance. Não crie exceção de domínio inteira como atalho.
5. Repita um teste com mensagem sintética rastreável e valide o destino final. Entrega pelo transporte não comprova leitura.

[Rastreamento no centro do Exchange](https://learn.microsoft.com/pt-br/exchange/monitoring/trace-an-email-message/message-trace-modern-eac) · [Get-MessageTraceV2](https://learn.microsoft.com/pt-br/powershell/module/exchangepowershell/get-messagetracev2?view=exchange-ps) · [Conexão](https://learn.microsoft.com/pt-br/powershell/exchange/connect-to-exchange-online-powershell?view=exchange-ps) · [Identidade da conexão](https://learn.microsoft.com/pt-br/powershell/module/exchangepowershell/get-connectioninformation?view=exchange-ps) · [Encerrar sessão](https://learn.microsoft.com/pt-br/powershell/module/exchangepowershell/disconnect-exchangeonline?view=exchange-ps)

## Delegar uma caixa compartilhada

Verifique tipo de destinatário, ambiente híbrido, tamanho, arquivo, hold, licenças de delegados e finalidade. Mantenha bloqueada a entrada direta da identidade da caixa compartilhada. Diferencie Acesso Total para abrir e gerenciar conteúdo, Enviar Como para representar a caixa e Enviar em Nome de para explicitar o delegado. Não conceda todos por padrão. Revise delegações por grupo e diretas, automapeamento, cópia de enviados e regras de encaminhamento. Teste abrir, enviar e conferir remetente com um delegado e uma pessoa sem concessão. Reverta apenas a nova delegação.

[Caixas compartilhadas](https://learn.microsoft.com/pt-br/microsoft-365/admin/email/about-shared-mailboxes?view=o365-worldwide) · [Permissões de destinatários](https://learn.microsoft.com/pt-br/exchange/recipients-in-exchange-online/manage-permissions-for-recipients) · [Get-EXOMailbox](https://learn.microsoft.com/pt-br/powershell/module/exchangepowershell/get-exomailbox?view=exchange-ps)

## Organizar colaboração no Teams

| Necessidade | Rota | Validar |
|---|---|---|
| Conversar com outro domínio | Acesso externo conforme políticas | Federações dos dois lados, chat e reunião. Não inferir acesso a arquivos |
| Integrar parceiro a uma equipe | Convidado B2B | Convite, associação, Entra, Grupos, Teams e arquivos em SharePoint |
| Trabalhar em canal compartilhado entre organizações | B2B Direct Connect | Políticas de canal e acesso de entrada e saída nos dois locatários, identidade de origem e site do canal |
| Restringir parte da equipe | Canal privado | Membros autorizados e site próprio. Remova o acesso pelo canal e revise eventuais concessões de itens |
| Manter arquivos dos canais padrão | Site pai da equipe | Pastas dos canais e permissões efetivas dos arquivos |

Para falha de reunião, compare organizador e participante, convidado e anônimo, política de lobby, gravação, transcrição e compartilhamento. Para cada tipo elegível de política verifique atribuição direta, depois política de grupo de maior prioridade e por fim padrão global. Confirme se a opção é do organizador ou participante, se houve propagação e qual política efetiva aparece. Teste uma nova reunião com os perfis necessários. Para retenção, identifique o local real da gravação e separe mensagens e arquivos.

[Tipos de canais](https://learn.microsoft.com/pt-br/microsoftteams/teams-channels-overview) · [Acesso externo](https://learn.microsoft.com/pt-br/microsoftteams/manage-external-access) · [Convidados](https://learn.microsoft.com/pt-br/microsoftteams/guest-access) · [Canais compartilhados](https://learn.microsoft.com/pt-br/microsoftteams/shared-channels) · [Precedência de políticas](https://learn.microsoft.com/pt-br/microsoftteams/policy-assignment-overview) · [Reuniões](https://learn.microsoft.com/pt-br/microsoftteams/meeting-policies-overview)

## Gerenciar aplicativos e dispositivos

Inventarie plataforma, versão, canal de atualização, suporte, ativação, suplementos críticos, arquitetura e autoridade de gerenciamento. Compare política de grupo, Intune e gerenciamento de atualizações na nuvem antes de alterar o canal. Crie grupos piloto com usuários de suplementos e macros essenciais. Valide abertura, salvamento, autenticação, sincronização e reuniões. Monitore falhas por versão, interrompa distribuição quando necessário e confira se a versão de retorno continua suportada e segura.

Para requisito de dispositivo compatível, valide registro, política de conformidade, sincronização e avaliação no Intune, depois o resultado no Acesso Condicional. Teste navegador e cliente de sincronização. Não trate inscrição como garantia de conformidade. Se o sintoma variar por rede, compare proxy, DNS e conectividade pelos procedimentos oficiais sem desativar proteções indiscriminadamente.

[Canais de atualização](https://learn.microsoft.com/pt-br/microsoft-365-apps/updates/overview-update-channels) · [Atualização na nuvem](https://learn.microsoft.com/pt-br/microsoft-365-apps/admin-center/cloud-update) · [Conformidade do dispositivo](https://learn.microsoft.com/pt-br/intune/intune-service/protect/device-compliance-get-started) · [Conectividade](https://learn.microsoft.com/pt-br/microsoft-365/enterprise/microsoft-365-network-connectivity-principles?view=o365-worldwide)
