# Operação do locatário e gestão de mudanças

## Montar a avaliação inicial

Registre objetivo, locatário por identificador reduzido, nuvem, geografia, serviços contratados, modelo de identidade, domínios, populações, obrigações internas e janela UTC. Separe visão executiva de evidência restrita. Para análise ampla, percorra primeiro os controles abaixo, depois aprofunde as áreas de maior impacto.

| Domínio | Evidência inicial | Pergunta para decisão |
|---|---|---|
| Continuidade administrativa | Contas de emergência, testes, alertas e titulares privilegiados | Existe uma via de recuperação independente e testada? |
| Identidades e aplicações | Papéis ativos, MFA, políticas, exceções, credenciais próximas do vencimento e consentimentos | Quem pode alterar o locatário e por quanto tempo? |
| SharePoint, OneDrive e Teams | Sites, associação a grupos e canais, usuários externos, capacidade e vínculos reais | Que conteúdo sensível está acessível além do público aprovado? |
| Exchange e Defender | Domínios, fluxo, autenticação de e-mail, políticas efetivas, delegações e alertas | Há encaminhamento ou rota sem responsável? |
| Purview e recuperação | Retenção, DLP, auditoria, casos, cobertura e exercícios de restauração | O que pode ser preservado ou restaurado e em quanto tempo? |
| Custos e adoção | SKUs, erros, uso, armazenamento e cobrança por consumo | Quais são os gargalos e as economias que podem ser confirmadas? |
| Mudanças e suporte | Incidentes, Centro de mensagens e atualizações de clientes | O que exige ação antes da próxima janela? |

Para cada achado declare observado, declarado, inferido ou não verificado. Classifique impacto, alcance, urgência, confiança, risco residual e custo de correção. Use a matriz da organização. Se ausente, priorize contenção de exposição ativa e indisponibilidade crítica, depois falhas de controle relevantes, depois eficiência. Não converta a Pontuação de Segurança da Microsoft em certificado de conformidade. Se faltar referência interna, proponha uma política identificada como recomendação, sem imputar violação.

[Painel de integridade](https://learn.microsoft.com/pt-br/microsoft-365/admin/manage/health-dashboard-overview?view=o365-worldwide) · [Pontuação de Segurança](https://learn.microsoft.com/pt-br/defender-xdr/microsoft-secure-score) · [Governança de colaboração](https://learn.microsoft.com/pt-br/microsoft-365/solutions/collaboration-governance-overview?view=o365-worldwide) · [Opções de planos](https://learn.microsoft.com/pt-br/office365/servicedescriptions/office-365-platform-service-description/office-365-plan-options)

## Investigar incidente de serviço

1. Registre início, último sucesso, horário UTC e local, ID de correlação, código, aplicativo, canal e geografia. Meça afetados sobre população conhecida. Preserve exemplos sanitizados, sem dados de autenticação ou conteúdo de mensagens.
2. No centro Microsoft 365, verifique Integridade → Integridade do serviço. Compare incidente/advisory, ID, serviços afetados, escopo e próximo comunicado com o sintoma. Confira Centro de mensagens para mudança planejada. Não deduza falha global de uma notícia pública ou de um só usuário.
3. Compare duas identidades autorizadas, web e cliente, duas redes, regiões ou dispositivos quando disponíveis. Correlacione entrada no Entra, política, licença, permissões, DNS, rede, capacidade e mudança recente. Não altere várias camadas ao mesmo tempo.
4. Se houver incidente correspondente, acompanhe a orientação publicada, defina alternativa aprovada e horário da próxima atualização. Caso contrário, isole a menor mudança reversível ou abra minuta de chamado. Envie ao suporte somente com autorização e arquivos revisados e sem dados sensíveis.
5. Valide recuperação com teste funcional e telemetria após o retorno do serviço. Registre causa confirmada ou hipótese, duração, impacto, riscos e ação preventiva com responsável. Não declare resolução de todos os usuários com base apenas no painel central.

[Integridade do serviço](https://learn.microsoft.com/pt-br/microsoft-365/enterprise/view-service-health?view=o365-worldwide) · [Centro de mensagens](https://learn.microsoft.com/pt-br/microsoft-365/admin/manage/message-center?view=o365-worldwide) · [Suporte a empresas](https://learn.microsoft.com/pt-br/microsoft-365/admin/get-help-support?view=o365-worldwide) · [Rede](https://learn.microsoft.com/pt-br/microsoft-365/enterprise/microsoft-365-network-connectivity-principles?view=o365-worldwide)

## Planejar e executar mudança controlada

- Descreva a diferença entre estado atual e alvo. Liste objetos incluídos, exclusões, efeitos indiretos, dependências, autoridade, janela, comunicação, responsável técnico e dono de negócio. Obtenha exportação anterior verificável. Um inventário de configuração não equivale a backup dos dados.
- Se houver autorização para executar, confirme o contexto ativo contra o escopo. Antes de cada lote confira se a condição inicial continua válida. Pule objetos já conformes. Separe piloto, expansão e encerramento. Onde faltar uma decisão necessária, continue as partes independentes e peça somente a decisão faltante.
- Defina previamente critérios verificáveis de avanço, interrupção e recuperação. Como proposta conservadora, interrompa diante de acesso indevido, perda de dados, risco de bloqueio administrativo ou indisponibilidade crítica. Para outros erros use o limite acordado. Se houver falha parcial, registre sucessos, falhas, ignorados e desconhecidos antes de retomar.
- Para fechar, releia configurações, confirme a experiência do usuário, faça teste negativo e verifique telemetria após propagação. Diferencie envio, aceite pelo serviço, processamento pendente e efeito comprovado. Registre evidências minimizadas, reversão executada ou disponível, exceções e próxima revisão.

## Cadência sugerida e indicadores

Adapte estas frequências ao risco e ao contrato da organização. Não crie agendamentos sem solicitação.

| Frequência proposta | Atividade | Resultado |
|---|---|---|
| Diária | Saúde, alertas críticos, falhas de identidade, licenciamento e capacidade | Fila com impacto e responsável |
| Semanal | Mensagens de mudança, convidados, links de alto risco, controles e incidentes recorrentes | Ações com data de implementação e piloto |
| Mensal | Consumo, licenças, propriedade, políticas, crescimento, clientes desatualizados e alterações não previstas | Tendência e plano priorizado |
| Trimestral ou após mudança importante | Revisão de funções e consentimentos, acesso de emergência, teste de restauração e exceções | Evidência de teste e risco residual |

Calcule cobertura como objetos avaliados sobre elegíveis, desvio como objetos acima da política sobre avaliados com política conhecida e restauração bem-sucedida como testes aprovados sobre executados. Mostre números absolutos, data, denominadores e casos desconhecidos. Para denominador zero use “não aplicável”. Para denominador desconhecido use “não mensurável”. Não some populações sobrepostas.
