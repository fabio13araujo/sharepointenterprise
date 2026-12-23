# Acesso efetivo e compartilhamento externo

## Investigar uma recusa ou exposição

Registre horário UTC, ID de correlação, locatário, identidade efetiva, dispositivo, tipo de vínculo e o recurso exato. Não peça o token nem o link de compartilhamento completo. Use um identificador de item ou URL sem parâmetros sensíveis. Compare com um caso funcional equivalente e reproduza com conta de teste autorizada.

| Sinal | O que verificar primeiro | Evidência que diferencia as causas |
|---|---|---|
| Erro de autenticação ou repetição de MFA | Conta selecionada, locatário de origem e recurso, logs de entrada Entra, política aplicada | ID da entrada, recurso, horário e resultado do Acesso Condicional |
| Site abre, arquivo nega | Herança da biblioteca, pasta e item, compartilhamento direto, link, rótulo de arquivo | Verificar Permissões e Gerenciar acesso no nível onde a divergência começa |
| Home acessível, canal inacessível | Tipo de canal, identidade e associação no Teams | ID do canal e URL do site correspondente |
| Convidado não consegue resgatar | Identidade usada no convite, B2B, domínio, restrição de convite, expiração, políticas entre organizações | Estado de resgate, logs e mensagem do serviço |
| Novo usuário com endereço reaproveitado | ID de objeto atual versus principal antigo | Diagnóstico de incompatibilidade de IDs. Não remova o principal antes de mapear acessos |
| Acesso persiste após retirar um grupo | Grupos paralelos, administradores, vínculo direto, link amplo, sessão e propagação | Releitura de cada caminho e novo teste em sessão independente |
| Só o download falha | Dispositivo não gerenciado, controle de sessão, link com restrição ou proteção do arquivo | Comparação entre navegador e cliente, dispositivo autorizado e não gerenciado |

Reconstrua o caminho da identidade ao item, incluindo site → biblioteca → pasta → item, grupos Microsoft 365, segurança e SharePoint, administradores, compartilhamentos e links. Acesso Limitado pode viabilizar travessia até um item compartilhado. Não retire entradas indiscriminadamente. Para controle de acesso restrito, exija permissão ao conteúdo e participação no grupo autorizado. Administrador do SharePoint não ganha automaticamente acesso a arquivos. Para canal privado ou compartilhado, gerencie associação no Teams. Para canal compartilhado com externos, avalie B2B Direct Connect e as configurações nos dois locatários.

[Diagnóstico de acesso](https://learn.microsoft.com/pt-br/troubleshoot/sharepoint/administration/access-denied-or-need-permission-error-sharepoint-online-or-onedrive-for-business) · [Papel do administrador](https://learn.microsoft.com/pt-br/sharepoint/sharepoint-admin-role) · [Modelo de permissões](https://learn.microsoft.com/pt-br/sharepoint/modern-experience-sharing-permissions) · [Controle de acesso restrito](https://learn.microsoft.com/pt-br/sharepoint/restricted-access-control) · [Canais compartilhados](https://learn.microsoft.com/pt-br/microsoftteams/shared-channels) · [Dispositivos não gerenciados](https://learn.microsoft.com/pt-br/sharepoint/control-access-from-unmanaged-devices)

## Determinar o limite de compartilhamento

1. Levante a política aprovada para o tipo de dado, o público e a exceção vigente. No centro do SharePoint examine Políticas → Compartilhamento e depois Sites ativos → site → configurações de compartilhamento. OneDrive e sites ficam limitados pelo teto da organização. Capture política do site e política efetiva como campos diferentes.
2. Confira domínios permitidos e bloqueados, quem pode convidar, integração com Entra B2B, regras entre locatários, convidados de grupos e Teams, rótulo de contêiner, expiração, tipo de link padrão, permissão padrão e restrição por dispositivo. O padrão de link não elimina as opções disponíveis nem revoga links anteriores. Restrições de convidados não substituem a revisão de links anônimos.
3. Compare com os níveis abaixo e investigue concessões reais. Não abra o locatário inteiro para resolver um caso local. Se o teto central impedir a demanda, exponha a dependência, proponha alternativa aprovada e avalie impacto organizacional separadamente.

| Valor técnico do site | Maior modalidade permitida por esse controle |
|---|---|
| `Disabled` | Pessoas da organização |
| `ExistingExternalUserSharingOnly` | Convidados já existentes no diretório |
| `ExternalUserSharingOnly` | Convidados novos e existentes, com autenticação |
| `ExternalUserAndGuestSharing` | Também links do tipo Qualquer pessoa para itens elegíveis |

[Política organizacional](https://learn.microsoft.com/pt-br/sharepoint/turn-external-sharing-on-or-off) · [Política por site](https://learn.microsoft.com/pt-br/sharepoint/change-external-sharing-site) · [Domínios](https://learn.microsoft.com/pt-br/sharepoint/restricted-domains-sharing) · [Set-SPOSite](https://learn.microsoft.com/pt-br/powershell/module/microsoft.online.sharepoint.powershell/set-sposite?view=sharepoint-ps) · [Acesso entre locatários](https://learn.microsoft.com/pt-br/entra/external-id/cross-tenant-access-overview)

## Reduzir exposição sem interromper a operação

- Separe quatro evidências no relatório. A capacidade configurada permite um tipo de compartilhamento. Uma concessão ou link mostra um caminho de acesso. Um teste confirma a experiência de uma identidade naquele contexto. Um evento de auditoria registra uma operação observada. Não infira incidente de uma simples configuração.
- Priorize conteúdo sensível, links anônimos de edição, acesso amplo interno, convidados vencidos, proprietários ausentes e sites sem revisão. Use relatórios de governança de acesso se disponíveis, confirme a cobertura e valide achados com donos. Para Copilot, revise públicos amplos e dados acessíveis antes da implantação. Verifique licenças específicas. Não use ocultação na busca como correção de permissões.
- Se o objetivo aprovado for retirar links anônimos preservando convidados autenticados em um site comum, capture o valor anterior, revise links existentes, parceiros, domínios, rótulo e teto superior. Quando o valor atual for `ExternalUserAndGuestSharing` e o destino aprovado `ExternalUserSharingOnly`, simule no escopo exato da sessão SPO autorizada.

```powershell
$antes = Get-SPOSite -Identity $siteUrl -ErrorAction Stop
if ($antes.Url.TrimEnd('/') -ne $siteUrl.TrimEnd('/') -or
    $antes.SharingCapability -ne 'ExternalUserAndGuestSharing') {
    throw 'Escopo ou estado inicial divergente. Recalcule a mudança.'
}
Set-SPOSite -Identity $siteUrl -SharingCapability ExternalUserSharingOnly -WhatIf
```

- Não use esse exemplo para elevar um site mais restrito. A prévia não testa todos os efeitos. Somente com a mudança de produção autorizada, releia o estado e aplique o valor acordado a um piloto. Confira por identidade e portal. Teste convidado autorizado, acesso interno, link anônimo com item sintético e tentativa por identidade indevida. Se a solicitação exigir revogação permanente, inventarie e remova concessões específicas com autorização própria. A troca de teto não comprova revogação.
- Suspenda expansão se um usuário indevido acessar dados ou um fluxo crítico falhar. Conter exposição tem precedência sobre restaurar uma configuração insegura. Reabrir compartilhamento pode reativar links antigos. Só restaure o valor anterior se a política permitir e os links tiverem sido reavaliados. Um link excluído pode exigir nova emissão.

[Governança de acesso](https://learn.microsoft.com/pt-br/sharepoint/data-access-governance-reports) · [Licenças e Copilot](https://learn.microsoft.com/pt-br/sharepoint/sharepoint-advanced-management-licensing) · [Dados do Copilot](https://learn.microsoft.com/pt-br/microsoft-365/copilot/microsoft-365-copilot-privacy) · [Eventos de auditoria](https://learn.microsoft.com/pt-br/purview/audit-log-activities)
