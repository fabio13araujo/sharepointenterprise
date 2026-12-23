# Identidade, licenciamento e ciclo de vida de pessoas

## Escolher o menor privilégio suficiente

Confirme a ação exata na tabela de funções por tarefa, incluindo usuários privilegiados, unidade administrativa e origem da identidade. Diferencie função do Entra, papel no serviço, acesso ao recurso e escopo OAuth. Verifique atribuição ativa, elevação temporária, sincronização e propagação. Não use Administrador Global como solução de diagnóstico.

| Ação | Ponto de partida para verificar |
|---|---|
| Ler relatórios de uso detalhados | Leitor de Relatórios, observando ocultação de identificadores |
| Atribuir licença ou ajustar local de uso | Administrador de Licenças |
| Criar usuário comum e gerenciar perfil | Administrador de Usuários no escopo correto |
| Administrar sites ou compartilhamento | Administrador do SharePoint. Delegue gestão local ao responsável pelo site |
| Gerenciar política de Acesso Condicional | Administrador de Acesso Condicional |
| Administrar funções privilegiadas | Administrador de Funções com Privilégios e PIM, se disponível |
| Ler logs de auditoria do Purview | Função de logs de auditoria somente exibição na interface apropriada |
| Gerenciar destinatários ou políticas do Teams | RBAC específico do Exchange ou função especializada do Teams |

Para governança, extraia titulares permanentes, elegíveis, ativos e atribuições por grupo. Registre escopo, motivo, responsável pela aprovação, expiração e última revisão. Priorize contas administrativas separadas, elevação temporária, revisão de acessos e alertas de ativações. Em automação, registre responsável pelo aplicativo, credencial, vencimento e consentimentos delegados ou de aplicativo. Não inclua credenciais no inventário.

[Papéis no Microsoft 365](https://learn.microsoft.com/pt-br/microsoft-365/admin/add-users/about-admin-roles?view=o365-worldwide) · [Funções por tarefa](https://learn.microsoft.com/pt-br/entra/identity/role-based-access-control/delegate-by-task) · [Boas práticas](https://learn.microsoft.com/pt-br/entra/identity/role-based-access-control/best-practices) · [PIM](https://learn.microsoft.com/pt-br/entra/id-governance/privileged-identity-management/pim-configure) · [Revisões de acesso](https://learn.microsoft.com/pt-br/entra/id-governance/access-reviews-overview) · [Consentimentos](https://learn.microsoft.com/pt-br/entra/identity/enterprise-apps/manage-consent-requests)

## Admitir, mover ou desligar

**Admissão.** Confirme identificação inequívoca, vínculo, sistema mestre, gestor, localização de uso, domínio verificado, UPN e endereços exclusivos. Para ambiente sincronizado, faça a alteração de atributos na origem apropriada e confira o resultado no Entra. Atribua grupos funcionais e licenças previstos. Registre métodos de autenticação por canal protegido. Teste login, serviços provisionados, acesso de trabalho e recurso que precisa ficar bloqueado.

**Movimentação.** Compare direitos atuais e necessários. Avalie segregação de funções, grupos dinâmicos, convidados, caixas delegadas, sites e vínculos de Teams. Planeje a troca sem acúmulo indevido de acesso nem perda de serviço. Antes de retirar o grupo de origem, valide dependências de licenças e quais concessões diretas continuarão ativas. Reconfirme depois da sincronização.

**Desligamento.** Separe contenção de acesso e destino dos dados. Registre horário de corte, autorização e custodiante. Em caso de risco ativo priorize contenção autorizada e preservação simultânea.

1. Bloqueie entrada na origem pertinente, revogue sessões conforme escopo e trate sessões próprias de aplicativos, dispositivos e credenciais delegadas. Não garanta encerramento instantâneo de todos os tokens. Verifique tentativas posteriores e sincronização.
2. Inventarie funções, grupos, sites, equipes, fluxos, aplicativos, aprovações e dependências. Transfira propriedade funcional antes de retirar o único titular. Remova privilégios e acessos fora da finalidade.
3. Verifique retenção, eDiscovery, proteção de dados, caixas e OneDrive. Autorize apenas acesso temporário do custodiante, com expiração e registro. Migre documentos coletivos para área institucional e reconcilie permissões. Não encaminhe toda a caixa ou exponha conteúdo pessoal por padrão.
4. Se o plano exigir caixa compartilhada, converta com licença válida e valide tipo, limites, arquivo, hold e acesso de delegados antes de qualquer retirada de plano. Mantenha a conta âncora bloqueada. Para caixa inativa sob preservação, siga o procedimento específico vigente do Purview.
5. Só então avalie desatribuição de licenças e eventual exclusão separada. Registre prazos, responsável pela recuperação, resultado da transferência e exceções. Reativação de identidade não desfaz automaticamente alterações em dados e delegações.

[Identidade híbrida](https://learn.microsoft.com/pt-br/entra/identity/hybrid/connect/whatis-azure-ad-connect) · [Desligamento](https://learn.microsoft.com/pt-br/microsoft-365/admin/add-users/remove-former-employee?view=o365-worldwide) · [Revogar acesso](https://learn.microsoft.com/pt-br/entra/identity/users/users-revoke-access) · [Conversão de caixa](https://learn.microsoft.com/pt-br/microsoft-365/admin/email/convert-user-mailbox-to-shared-mailbox?view=o365-worldwide) · [Ciclo do OneDrive](https://learn.microsoft.com/pt-br/sharepoint/retention-and-deletion) · [OneDrive sem licença](https://learn.microsoft.com/pt-br/sharepoint/unlicensed-onedrive-accounts)

## Resolver falhas de licenciamento

1. No centro Microsoft 365 compare assinatura, SKU, planos de serviço, região, local de uso, saldo, elegibilidade e origem da atribuição. Não deduza produtos de um nome comercial abreviado. Confirme variantes com ou sem Teams e complementos para Entra, Purview, Defender, Intune, Copilot e gestão avançada.
2. Em Cobrança → Licenças → produto examine erros de atribuição, escopo e usuários afetados. Para licenciamento baseado em grupo, confirme associação direta ou regra dinâmica avaliada. Associação por grupo aninhado não basta. Investigue unidades insuficientes, planos conflitantes, dependências, endereços duplicados e múltiplos produtos no mesmo grupo.
3. Corrija na origem que atribui o direito. Não retire atribuição direta até validar a alternativa e os planos habilitados. Uma mudança no grupo pode afetar todos os membros. Reprocesse somente o subconjunto necessário, releia o estado do usuário e teste o serviço carregado.
4. Em otimização, separe capacidade contratada, habilitada, atribuída, efetivamente usada e elegível para devolução contratual. Diferencie ausência de telemetria de ociosidade. Valide sazonalidade, afastamentos e retenção. Calcule economia apenas com preço, moeda, prazo e condição de redução confirmados.

[Comparação de planos](https://learn.microsoft.com/pt-br/office365/servicedescriptions/office-365-platform-service-description/office-365-plan-options) · [Atribuição de licenças](https://learn.microsoft.com/pt-br/microsoft-365/admin/manage/assign-licenses-to-users?view=o365-worldwide) · [Erros de licenciamento por grupo](https://learn.microsoft.com/pt-br/entra/fundamentals/licensing-groups-resolve-problems) · [Dados de assinatura](https://learn.microsoft.com/pt-br/graph/api/resources/subscribedsku?view=graph-rest-1.0)

## Implantar MFA e Acesso Condicional sem bloqueio coletivo

- Confira licenciamento e política atual, inclusive padrões de segurança. Planeje transição com proteções equivalentes e sem lacunas. Mapeie perfis privilegiados, convidados, clientes móveis, contas de serviço, cargas de trabalho e dispositivos. Métodos resistentes a phishing exigem preparação e registro antes da imposição.
- Verifique pelo menos duas contas de emergência somente na nuvem, independentes de federação e sincronização, com autenticação forte independente, custódia separada, função de Administrador Global ativa permanente conforme orientação de emergência da Microsoft e alertas de uso. Teste-as em processo controlado. Exclua-as das políticas que possam impedir o acesso de emergência. Essa configuração excepcional não se aplica às contas administrativas cotidianas.
- Registre o estado inicial. Use simulação What If para cenários e Somente relatório quando suportado. Analise logs de entradas reais e políticas simultâneas. Simulação não cobre todos os casos e pode gerar prompts de certificado. Teste sucesso e negação, registro de método, convidados e dependências de Teams, Exchange e SharePoint.
- Comece por grupo piloto representativo. Pare diante de bloqueio administrativo, perda de canal de recuperação ou falha crítica inesperada. Reverta somente a política alterada para seu estado anterior pelo caminho administrativo já testado. Não desative MFA globalmente. Em expansão por ondas, monitore falhas por aplicativo e plataforma e expire exceções.

[Planejamento do Acesso Condicional](https://learn.microsoft.com/pt-br/entra/identity/conditional-access/plan-conditional-access) · [Contas de emergência](https://learn.microsoft.com/pt-br/entra/identity/role-based-access-control/security-emergency-access) · [Somente relatório](https://learn.microsoft.com/pt-br/entra/identity/conditional-access/concept-conditional-access-report-only) · [MFA resistente a phishing](https://learn.microsoft.com/pt-br/entra/identity/conditional-access/policy-admin-phish-resistant-mfa)
