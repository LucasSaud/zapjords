# 03 — Como utilizar o sistema

## 1. Rotina de abertura

1. Ligue o computador, entre no Windows e abra o Docker Desktop.
2. Execute `02-INICIAR.cmd` e aguarde a inicialização.
3. Entre no painel com seu e-mail e senha.
4. Confira a empresa em **Cliente Ativo**. Contatos, configurações e operações devem ser feitos na empresa correta.
5. Se houver atendimento por WhatsApp, confira a conexão da Meta e o túnel.
6. Revise mensagens não respondidas, campanhas em andamento e agendamentos do dia.

O nome de algumas opções pode variar conforme permissões do usuário e o modo de interface ativado. A conta criada na instalação é administradora; use contas individuais para os atendentes.

## 2. Configurar a empresa e os usuários

Em **Configurações**, personalize o nome e a identidade visual quando desejar. Evite alterar campos de integrações que você ainda não usa.

O seletor **Cliente Ativo** permite alternar entre empresas cadastradas. A opção **Criar Novo Cliente** é destinada a outra empresa/unidade quando esse isolamento fizer parte da sua operação. Não é o cadastro de uma pessoa que conversa pelo WhatsApp; essas pessoas são cadastradas como contatos.

Em **Usuários**, crie um usuário por pessoa, defina o perfil e associe a empresa correspondente. Confira as permissões com o próprio usuário antes de iniciar o atendimento. Não distribua a senha do administrador principal para toda a equipe.

O acesso de outro computador exige configuração de rede/endereço de acesso apropriada. Digitar `localhost` em outro computador não acessa esta instalação; esse nome sempre aponta para a própria máquina de quem está navegando. O endereço HTTPS configurado no túnel pode ser utilizado conforme as permissões de acesso que você definiu.

## 3. Cadastrar e importar contatos

Abra **Contatos**, **Contatos/Webhook Leads** ou a opção equivalente do menu.

### Cadastro individual

1. Escolha adicionar contato.
2. Preencha o nome e o telefone completo com código do país e DDD.
3. Confira se o número corresponde à pessoa certa antes de salvar.
4. Adicione informações e etiquetas úteis à operação, sem registrar informações desnecessárias.

Para contatos brasileiros, use código do país `55`, DDD e número. Não coloque ramais, textos ou dois telefones na mesma célula. Se a importação pedir um DDD padrão, só informe um valor se souber que ele se aplica aos registros sem DDD.

### Importação de planilha

1. Prepare um arquivo CSV ou XLSX com uma linha de cabeçalho.
2. Mantenha uma linha por contato e confira duplicidades, números e nomes.
3. Clique em **Importar** e selecione o arquivo.
4. Mapeie as colunas de nome, telefone, e-mail e demais campos disponíveis.
5. Confira as opções de etiquetas e atualização. Elas podem afetar contatos que já existem.
6. Revise a prévia dos telefones e confirme a importação.
7. Abra o histórico de importações e verifique registros concluídos, ignorados e com erro.
8. Corrija os registros com erro antes de reimportar; não repita uma importação inteira sem conferir o resultado anterior.

Comece com uma planilha pequena de teste. CSV pode ter separador e codificação diferentes conforme a origem; se a prévia ficar em uma única coluna ou mostrar caracteres incorretos, reexporte em UTF-8 ou use XLSX.

## 4. Organizar com etiquetas e filtros

Crie etiquetas que tenham um significado claro para a equipe, como `novo-contato`, `aguardando-retorno` e `cliente-ativo`. Use os filtros para localizar os contatos desejados e confira a quantidade selecionada antes de uma ação em massa.

Etiquetas podem ser usadas em campanhas e automações. Alterá-las pode mudar quem entra em uma seleção futura. Evite reutilizar a mesma etiqueta com sentidos diferentes.

Se um contato pedir para não receber mensagens, use a função de bloqueio disponível e confira se ele foi removido das seleções e campanhas relevantes.

## 5. Atender pelo chat

1. Abra **Chat / Atendimento**.
2. Selecione a conversa e confira nome, telefone e empresa.
3. Leia as últimas mensagens antes de responder.
4. Confira o indicador da janela de atendimento. Quando a janela estiver encerrada, use um template aprovado para retomar o contato.
5. Digite a resposta e envie. Verifique o estado de envio e possíveis erros.
6. Para mídia, use o botão de anexo, aguarde o upload e confira a prévia antes de enviar.
7. Atualize etiquetas, responsável e informações do contato conforme o atendimento.

Use notas internas para registrar contexto da equipe. Antes de enviar, confira se está escrevendo uma mensagem ao cliente ou uma nota interna; elas têm finalidades diferentes.

As respostas recebidas dependem do webhook e do worker. Se uma pessoa disser que respondeu e a mensagem não aparecer, consulte o [guia da Meta](02-META-E-WEBHOOK.md), confira a empresa selecionada e teste o recebimento com um número autorizado.

## 6. Criar e utilizar templates

1. Abra **Templates** e sincronize os modelos existentes da sua conta.
2. Para um novo modelo, defina nome, idioma e categoria adequados.
3. Escreva o texto e adicione as variáveis necessárias.
4. Se houver cabeçalho de mídia ou botões, confira todos os campos e exemplos.
5. Envie para análise e acompanhe o status.
6. Use somente modelos aprovados e disponíveis.

No envio, cada variável precisa receber o dado correspondente. Se `{{1}}` representa o nome, confira se ela será preenchida com o nome, e não com telefone, e-mail ou um valor vazio. Verifique também o idioma selecionado; versões em idiomas diferentes são modelos distintos para a API.

Envie primeiro para um telefone de teste autorizado e leia a mensagem recebida completa. Confira links, valores, datas, botões e anexos.

## 7. Preparar uma campanha/disparo em massa

1. Abra **Disparo em Massa / Campanhas**.
2. Escolha o modelo e o idioma.
3. Selecione destinatários por contatos, etiquetas, lista ou arquivo, conforme o formulário.
4. Configure as variáveis e as opções de envio.
5. Revise a lista final, exclua contatos sem autorização e confira bloqueados e duplicidades.
6. Faça um teste com poucos destinatários autorizados.
7. Confirme o disparo somente depois de revisar o conteúdo e o público.
8. Acompanhe o histórico e os erros apresentados.

O sistema está configurado para envio real. Não use uma lista de clientes como se fosse uma simulação.

Não reenfileire uma campanha inteira apenas porque alguns estados ainda não foram atualizados. Uma falha de atualização de status pode ocorrer mesmo quando a mensagem foi entregue; confira o histórico e o destino antes de repetir o envio.

## 8. Agendamentos, recorrências e follow-ups

Use a tela de agendamentos para selecionar quando enviar. Em recorrências, confira periodicidade, horário, filtros e etiquetas. Confira no painel o horário efetivamente exibido antes de salvar; a instalação usa o fuso `America/Sao_Paulo` nos serviços.

O computador precisa estar ligado no horário previsto. Após uma interrupção, revise tarefas pendentes antes de retomar uma operação extensa. Não pressuponha que desligar o computador cancelou um agendamento ou uma mensagem já enfileirada.

Se configurar follow-up, defina condições de interrupção quando houver resposta, bloqueio ou outra ação do contato. Faça um teste completo, incluindo a resposta do destinatário, antes de ativar uma sequência para a base inteira.

## 9. Montar funis e automações

1. Abra **Funis de Mensagens** e crie um funil.
2. Comece por uma sequência simples, com início, mensagem e encerramento.
3. Ligue os blocos na ordem desejada.
4. Adicione condições, atrasos, botões ou mídia conforme a necessidade.
5. Confira se todas as saídas têm destino e se os tempos fazem sentido.
6. Salve e teste com um contato autorizado.
7. Associe o funil ao gatilho, campanha ou integração desejada.

Uma automação pode executar sem o navegador aberto. Mantenha nomes claros e revise quem pode editar funis e gatilhos. Recursos que usam IA ou outras plataformas só funcionam após a configuração específica dessas integrações.

## 10. Integrações externas e API Keys

Em **Integrações**, selecione a plataforma, crie a integração, configure o mapeamento dos dados e copie a URL de recebimento exibida. Use seu domínio HTTPS público e faça um teste no ambiente apropriado da plataforma externa.

Confirme no histórico que o evento foi recebido, que o contato foi identificado corretamente e que o gatilho disparou somente na condição desejada. Uma integração de vendas pode receber mais de um evento para a mesma compra; teste esses cenários antes de ativar mensagens.

Em **API Keys**, gere chaves apenas para serviços que você realmente usa. Guarde o valor exibido em local seguro, atribua um nome descritivo e revogue a chave quando encerrar a integração. Não use a senha do administrador como chave de integração.

## 11. CRM e Kanban

Cadastre produtos e pipelines que representem seu processo. Crie etapas claras, mova oportunidades conforme o avanço real e mantenha valores e responsáveis atualizados.

Antes de uma alteração em massa, confira o pipeline, os filtros e os cards selecionados. Automações por etapa podem executar quando um card é movido; teste regras de avanço e follow-up com poucos registros.

## 12. Modo barbearia e AppBarber

O pacote inclui o recurso de operação de barbearia. Para exibir esse menu, altere no `.env`:

```dotenv
BARBERSHOP_MODE='true'
```

Execute `02-INICIAR.cmd` e recarregue a página. Para voltar ao menu completo, use `false`.

### Importar a base

No formulário de importação, selecione o perfil **AppBarber — clientes da barbearia** e envie CSV ou XLSX. Confira o mapeamento dos cinco campos:

| Campo | Conteúdo esperado |
| --- | --- |
| Nome | Nome do cliente. |
| Telefone | Telefone do cliente com país e DDD corretamente identificados. |
| Último atendimento | Data do atendimento mais recente. |
| Serviço | Serviço realizado. |
| Profissional | Profissional responsável pelo atendimento. |

Confira as datas e a prévia da importação. Arquivos incompletos ou desatualizados produzem seleções imprecisas.

### Recuperação de clientes

1. Abra a área de recuperação de clientes do AppBarber.
2. Defina o período sem atendimento e os filtros disponíveis.
3. Revise os candidatos.
4. Confira manualmente a agenda futura no AppBarber e a autorização de contato.
5. Marque a confirmação dessa revisão antes de preparar a campanha.
6. Envie um template aprovado e acompanhe as respostas no atendimento.

### Pedidos de agendamento

O chat permite registrar pedidos de agendamento, remarcação ou cancelamento. **A agenda continua no AppBarber.** A recepção deve consultar horários e executar a operação no AppBarber; depois, confirmar a conclusão no contexto do contato e responder ao cliente.

A integração disponível é por planilha e conferência humana. Não há sincronização automática da agenda nem reserva automática de horários neste pacote.

## 13. Encerrar o expediente

1. Confira pendências e mensagens que precisam de resposta.
2. Revise campanhas e agendamentos antes de desligar o computador.
3. Faça o backup conforme sua rotina.
4. Se for interromper o serviço, execute `03-PARAR.cmd`.
5. Só depois feche o Docker ou desligue o Windows.

Para manter automações e recebimento durante a noite, deixe o computador, Docker, sistema e túnel funcionando. O navegador pode ser fechado.
