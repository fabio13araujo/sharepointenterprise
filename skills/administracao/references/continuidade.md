# OneDrive, recuperação e migrações

## Diagnosticar o OneDrive

Compare a versão web com o cliente afetado. Confirme conta, biblioteca, pasta, cliente, sistema operacional, espaço local, cota, último sucesso e código de erro. Se o navegador falhar, investigue serviço, autorização, licença e bloqueios. Se a web funcionar, examine saúde de sincronização, caminhos e nomes, seleção de pastas, conflitos, arquivos sob demanda, política de dispositivo, proxy e mudanças recentes. Para pastas conhecidas do Windows, verifique redirecionamento anterior, escopo de políticas e proteção do conteúdo local antes de mover.

Proteja cópias locais não sincronizadas antes de desvincular, redefinir ou reinstalar o cliente. Em suspeita de criptografia maliciosa, interrompa a propagação pelo procedimento de incidente e preserve evidências. Valide ida e volta de um arquivo sintético e confira duplicações, permissões e versionamento.

Para pessoa desligada, registre separadamente data da exclusão no Entra, data da retirada de licença, estado do OneDrive, retenção configurada, delegação ao gestor, políticas e holds. Bloqueio de entrada e remoção de licença não iniciam a mesma limpeza que a exclusão da identidade. Contas sem licença têm regras próprias de leitura, arquivamento, eliminação e possível cobrança. Valide o relatório atual de contas sem licença, elegibilidade, datas e custo de reativação. Não habilite faturamento para contornar uma falha operacional.

[Saúde de sincronização](https://learn.microsoft.com/pt-br/onedrive/sync-health) · [Pastas conhecidas](https://learn.microsoft.com/pt-br/sharepoint/redirect-known-folders) · [Retenção e exclusão](https://learn.microsoft.com/pt-br/sharepoint/retention-and-deletion) · [Contas sem licença](https://learn.microsoft.com/pt-br/sharepoint/unlicensed-onedrive-accounts)

## Recuperar com o menor impacto

Defina o último estado íntegro, período do incidente, perda tolerável de dados (RPO), tempo tolerável de recuperação (RTO), destino e autoridade para restaurar. Fixe uma referência UTC. Confirme escopo protegido, ponto disponível e o conteúdo posterior que pode ser perdido. Verifique o prazo vigente e o prazo remanescente real antes de prometer recuperação.

| Objeto | Sequência de verificação | Risco a controlar |
|---|---|---|
| Arquivo ou pasta | Versões, lixeiras de primeiro e segundo estágios, restauração disponível e backup | Conflitos de nome, alterações legítimas posteriores e permissões herdadas |
| Site do SharePoint | Sites excluídos, tipo de site e grupo vinculado, restauração nativa ou backup | A documentação indica 93 dias para o site e 30 para outros recursos do grupo. Não prometa a volta de todo o conjunto |
| OneDrive excluído | Estado da conta, retenção, `Get-SPODeletedSite -Identity $url` e, com autorização, `Restore-SPODeletedSite -Identity $url` quando elegível | Não confundir excluído, sem licença e arquivado. Revise a delegação temporária |
| Caixa do Exchange | Estado do usuário e caixa, exclusão reversível, caixa inativa, retenção e backup | Evite criar outra identidade conflitante ou retirar proteção |
| Incidente amplo | Contenção, ponto limpo, piloto em destino separado quando suportado, ondas por criticidade | Uma restauração no local original pode substituir todo o estado coberto |

O Microsoft 365 Backup requer proteção prévia e pode gerar cobrança por consumo. Verifique disponibilidade por objeto e destino. Para arquivo ou pasta restaurado, confira permissões herdadas do destino e valide se concessões no item foram recuperadas. Para restauração completa, preserve alterações posteriores antes de sobrescrever. Registre ID da tarefa e status final, reconcilie totais, amostra de conteúdo e metadados, teste acesso positivo e negativo, links, Teams e fluxos. Meça RPO e RTO observados. Se a janela estiver no limite ou a recuperação nativa falhar, escale com evidência mínima. Não esvazie lixeira para resolver conflito de URL.

[Sites excluídos](https://learn.microsoft.com/pt-br/sharepoint/restore-deleted-site-collection) · [OneDrive excluído](https://learn.microsoft.com/pt-br/onedrive/restore-deleted-onedrive) · [Versões](https://learn.microsoft.com/pt-br/sharepoint/document-library-version-history-limits) · [Caixas inativas](https://learn.microsoft.com/pt-br/purview/inactive-mailboxes-in-office-365) · [Backup](https://learn.microsoft.com/pt-br/microsoft-365/backup/backup-overview?view=o365-worldwide) · [Efeitos da restauração](https://learn.microsoft.com/pt-br/microsoft-365/backup/backup-restore-data?view=o365-worldwide)

## Escolher a rota de migração

| Origem | Rota a verificar | Condição crítica |
|---|---|---|
| Servidor de arquivos | Migration Manager com agentes ou SPMT | Rede, leitura na origem, destino e mapeamento de identidades |
| SharePoint Server suportado | SharePoint Migration Tool (SPMT) | Versão, customizações, formulários, fluxos e conteúdo não suportado |
| Google Workspace, Box ou Dropbox | Migration Manager para a origem aplicável | Credenciais organizacionais, mapeamento e cobertura por tipo de arquivo |
| Outro locatário SharePoint ou OneDrive | Fluxo nativo específico do serviço, se elegível | Confiança, licenciamento, mapeamento, restrições de origem e destino. Na movimentação nativa documentada não pré-crie o site de destino nem conte com passagem incremental |
| Correio eletrônico | Fluxo de migração do Exchange para a origem | Identidade, coexistência, conectores, lote, DNS e método suportado |

Para mudança entre locatários, confirme a disponibilidade atual na página específica do serviço, inclusive exigências contratuais, grupos do destino, bloqueios, chaves, holds e recursos não movimentados. Para a rota nativa de SharePoint e OneDrive, mantenha a origem em leitura e gravação antes da migração. Coordene uma pausa de edição com as pessoas sem bloquear tecnicamente a origem como somente leitura. Se o destino já existir, preserve-o e resolva o conflito em vez de excluí-lo para tentar novamente. Confirme as condições de cancelamento por estado do trabalho. Em sites conectados a grupos, siga o método próprio de preparação do grupo sem provisionar o site antecipadamente. Não trate mover o SharePoint como migração integral do Teams ou Planner.

[Rotas para o Microsoft 365](https://learn.microsoft.com/pt-br/sharepointmigration/migrate-to-sharepoint-online) · [Migration Manager](https://learn.microsoft.com/pt-br/sharepointmigration/mm-get-started) · [SPMT](https://learn.microsoft.com/pt-br/sharepointmigration/introducing-the-sharepoint-migration-tool) · [SharePoint entre locatários](https://learn.microsoft.com/pt-br/microsoft-365/enterprise/cross-tenant-sharepoint-migration?view=o365-worldwide) · [OneDrive entre locatários](https://learn.microsoft.com/pt-br/microsoft-365/migration/cross-tenant-onedrive-migration?view=o365-worldwide) · [Migração de correio](https://learn.microsoft.com/pt-br/exchange/mailbox-migration/decide-on-a-migration-path)

## Executar em ondas

1. Faça descoberta e pré-análise. Registre bytes, objetos, versões, maiores arquivos, caminhos, permissões únicas, identidades sem correspondência, aplicações, dados sensíveis e itens bloqueados. Defina escopo excluído, critérios de equivalência e destino para cada origem. Não converta automaticamente toda ACL legada em permissão ampla.
2. Selecione piloto representativo, incluindo arquivos difíceis e destinatários externos autorizados. Confira taxa observada, interrupções e relatórios. Estime duração usando volume dividido pela taxa sustentável do piloto, com margem explícita para falhas, validação e corte.
3. Registre decisão de prosseguir. Exija que não haja ampliação indevida nem perda crítica pendente. Defina janela, comunicação, responsabilidade, congelamento e origem de verdade. Use sincronização incremental apenas quando suportada. Para movimentação sem retorno simples, defina o ponto de não retorno e um plano de recuperação viável antes de iniciar.
4. Reconcilie por IDs e caminhos, quantidades, bytes comparáveis, versões, datas, metadados, amostra de hashes quando adequados e acessos autorizados e negados. Diferencie itens migrados, ignorados com motivo, falhos e pendentes sem dupla contagem. Teste URLs, pesquisa após indexação, Teams, sincronização, fluxos e compartilhamento.
5. Se o piloto falhar, suspenda novas ondas. Reabra a origem apenas se ainda for íntegra e a rota permitir, conciliando gravações concorrentes. Para movimentação nativa concluída, use o processo de recuperação documentado ou suporte. Evite prometer desfazer com um comando. Mantenha evidências, aceite do responsável e plano separado de desativação.
