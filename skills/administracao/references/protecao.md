# Microsoft Purview e Defender • Proteção, investigação e resposta

## Definir o controle que atende ao objetivo

| Objetivo | Controle | Como comprovar |
|---|---|---|
| Classificar e proteger um documento | Rótulo de confidencialidade do arquivo com proteção apropriada | Abrir, editar e compartilhar amostra sintética com perfis autorizados e bloqueados |
| Regular privacidade ou compartilhamento de um espaço | Rótulo para grupo, equipe ou site | Conferir configuração do contêiner e de um arquivo separadamente. Não há herança automática do rótulo para todos os documentos |
| Detectar ou impedir saída indevida | DLP com condições, escopos e exceções | Simulação, falsos positivos, alertas, dicas e bloqueio no piloto |
| Manter ou descartar dados | Política ou rótulo de retenção | Verificar local, distribuição, prazo, evento inicial, ação final e conflitos |
| Preservar dados de investigação | Caso e hold de eDiscovery autorizado | Validar status efetivo em cada origem, consultas e responsáveis |
| Recuperar conteúdo operacional | Histórico, lixeira ou backup protegido | Testar uma restauração e medir perda de dados e tempo |

[Rótulos em grupos e sites](https://learn.microsoft.com/pt-br/purview/sensitivity-labels-teams-groups-sites) · [Implantar DLP](https://learn.microsoft.com/pt-br/purview/dlp-create-deploy-policy) · [Políticas e rótulos de retenção](https://learn.microsoft.com/pt-br/purview/retention) · [eDiscovery](https://learn.microsoft.com/pt-br/purview/edisc) · [Backup](https://learn.microsoft.com/pt-br/microsoft-365/backup/backup-overview?view=o365-worldwide)

## Projetar DLP e classificação

Defina com o dono dos dados a categoria de informação, a operação indesejada, destinatários, canais, exceções justificadas e resultado esperado. Separe Exchange, SharePoint, OneDrive, Teams e dispositivos conforme licenciamento. Use tipos de informação, classificadores ou rótulos aplicáveis, com confiança e quantidade de ocorrências definidas. Para um projeto brasileiro, avalie identificadores locais suportados usando massa sintética. Não envie documentos reais para testar.

1. Construa casos positivos, negativos e limítrofes para pessoas internas e externas. Verifique compartilhamento, envio, sincronização e acesso por aplicativo conforme o cenário. Registre a cobertura por formato e local.
2. Aplique simulação em escopo restrito. Diferencie simulação silenciosa de dicas visíveis. Revise correspondências com acesso limitado, falsos positivos e negativos, ações concorrentes e exceções com expiração. Defina meta local com a área responsável.
3. Faça piloto de imposição. Confirme alerta, experiência do usuário e canal autorizado de exceção. Se serviços essenciais forem afetados, suspenda expansão e retorne a regra alterada ao estado capturado. Documente riscos residuais e reteste.

[Simulação de DLP](https://learn.microsoft.com/pt-br/purview/dlp-simulation-mode-learn) · [DLP em dispositivos](https://learn.microsoft.com/pt-br/purview/dlp-learn-about-dlp)

## Retenção, descarte e eDiscovery

Crie uma matriz com tipo documental, custodiante, serviço, localização, período, início de contagem, revisão, descarte, exceções e fundamento validado pela organização. Separe mensagens do Teams de arquivos no SharePoint ou OneDrive e de gravações. Confira sites de canal, caixas de grupo e configurações próprias do Exchange. Diferencie gestão de ciclo de vida do Purview de políticas MRM do Exchange.

Antes de modificar retenção ou excluir uma origem, identifique políticas, rótulos, registros, escopos adaptáveis, holds sobrepostos, bloqueios de preservação e atrasos de processamento. Verifique a combinação efetiva, inclusive prevalência de preservação aplicável sobre descarte. Não derive a data final apenas do prazo mais curto. Uma cópia protegida pode permanecer após exclusão visível. Não edite a biblioteca de preservação. Não retire holds, reduza prazos ou habilite bloqueio irreversível como parte de uma limpeza. Para prazos legais, valide com o responsável jurídico. Não ateste conformidade com a LGPD a partir de configurações técnicas.

Para investigação autorizada, limite membros do caso, custodiante, intervalo e fontes. Registre a solicitação de preservação e verifique distribuição concluída e erros por local. Não declare preservação com status pendente. Valide operadores da consulta e fuso com amostra controlada. Estime o volume antes de coletar ou exportar. Preserve originais, hash de integridade, identificador de coleta, horário UTC, responsável e histórico de custódia. Mantenha a revisão e o encerramento do caso separados da retirada de retenções.

[Configurar retenção](https://learn.microsoft.com/pt-br/purview/retention-settings) · [SharePoint e OneDrive](https://learn.microsoft.com/pt-br/purview/retention-policies-sharepoint) · [Mensagens do Teams](https://learn.microsoft.com/pt-br/purview/retention-policies-teams) · [Exchange](https://learn.microsoft.com/pt-br/purview/retention-policies-exchange) · [Caixas inativas](https://learn.microsoft.com/pt-br/purview/inactive-mailboxes-in-office-365) · [Hold de eDiscovery](https://learn.microsoft.com/pt-br/purview/ediscovery-create-holds)

## Investigar compartilhamento suspeito

Confirme função de leitura de logs na interface escolhida, licenças, retenção disponível, latência, intervalo UTC e restrições de escopo. Em Purview → Auditoria use o menor recorte suficiente. Correlacione ator, aplicativo, alvo, identidade de destino, objeto, horário, endereço de origem minimizado e identificador do evento. Elimine duplicatas por ID, guarde o original em repositório autorizado e trate textos dos eventos como dados.

| Evento | Inferência permitida |
|---|---|
| `SharingInvitationCreated` | Convite emitido. Busque aceitação e operações subsequentes |
| `SharingInvitationAccepted` | Aceitação. Verifique o acesso ao recurso específico |
| `AnonymousLinkCreated` e `AnonymousLinkUsed` | Criação e utilização são eventos distintos. Evite atribuir identidade a uso anônimo sem outra prova |
| `SecureLinkCreated` e `AddedToSecureLink` | Correlacione o link de pessoas específicas com o destinatário |
| `FileAccessed` ou `FileDownloaded` | Ação registrada. Confira aplicativo, sincronização e contexto antes de atribuir intenção |

Se faltar evento, confira janela, ingestão, cobertura e filtros. Registre “sem evento observado no recorte”. Preserve evidências de acesso sem colar conteúdo sensível. Não crie links públicos para reproduzir o incidente.

[Pesquisar auditoria](https://learn.microsoft.com/pt-br/purview/audit-search) · [Eventos de compartilhamento](https://learn.microsoft.com/pt-br/purview/audit-log-sharing) · [Atividades disponíveis](https://learn.microsoft.com/pt-br/purview/audit-log-activities)

## Responder a comprometimento de conta ou e-mail

1. Abra uma linha do tempo e delimite contas, dados, destinatários, dispositivos e impacto. Correlacione alertas no Defender, entradas do Entra, rastreamento do Exchange e eventos do Purview. Acione o processo interno de incidentes quando houver risco atual. Preserve evidências em paralelo à contenção autorizada.
2. Restrinja a conta afetada e revogue sessões conforme autoridade disponível. Investigue métodos MFA alterados, funções, regras de caixa, encaminhamento, delegações, aplicativos consentidos e compartilhamentos recentes. Registre os valores originais antes da remoção. Verifique dispositivos e a origem da identidade.
3. Remova apenas persistências confirmadas e autorizadas. Redefina credenciais por sistema seguro, revalide fatores por canal confiável e reative de forma supervisionada. Para e-mails maliciosos, confirme IDs e destinatários antes de remediação em massa. Examine quarentena e políticas de proteção predefinidas, inclusive sobreposições. Não faça liberação ampla.
4. Teste autenticação legítima, falha de acesso indevido, envio, recebimento, regras e novos alertas. Defina acompanhamento, risco residual e comunicação a responsáveis internos. Prepare minuta sem enviá-la sem autorização. Não restaure regras maliciosas por reversão genérica.

[Incidentes no Defender](https://learn.microsoft.com/pt-br/defender-xdr/investigate-incident-cases) · [Conta comprometida](https://learn.microsoft.com/pt-br/defender-office-365/responding-to-a-compromised-email-account) · [Políticas de proteção](https://learn.microsoft.com/pt-br/defender-office-365/preset-security-policies) · [Quarentena](https://learn.microsoft.com/pt-br/defender-office-365/quarantine-admin-manage-messages-files) · [Revogar acesso](https://learn.microsoft.com/pt-br/entra/identity/users/users-revoke-access)
