# 04 — Backup, restauração e manutenção

## 1. Onde ficam os dados

| Informação | Local |
| --- | --- |
| Contatos, conversas, configurações e agendamentos | Volume local do PostgreSQL administrado pelo Docker. |
| Anexos recebidos/enviados | Volume local `uploads`. |
| Arquivos privados de importação | Volume local `private_data`. |
| Fila operacional de mensagens | Volume local `queue`. |
| Logs | Volume local `logs` e logs dos contêineres. |
| Senhas e chaves de inicialização | Arquivo `.env` na pasta da instalação. |
| Cópias de segurança geradas | Pasta `backups` na instalação. |

Copiar apenas a pasta do programa não copia os volumes do Docker. Também não basta ter o banco sem as chaves do `.env`: essas chaves são necessárias para utilizar senhas e tokens protegidos.

## 2. Criar um backup

1. Aguarde o término das campanhas em execução e confira se há envios na fila. O backup não é uma cópia da fila temporária de mensagens.
2. Combine um breve período de indisponibilidade com a equipe.
3. Deixe o Docker e o sistema em execução.
4. Execute `05-BACKUP.cmd`.
5. Quando solicitado, digite `BACKUP`.
6. Aguarde a conclusão. A API, o worker e o túnel são temporariamente parados para copiar o banco e os arquivos; os serviços que estavam ativos são retomados ao final.
7. Abra a pasta `backups`. Será criada uma subpasta como `20261123-153000-a1b2c3`.
8. Confira se há o arquivo `CONCLUIDO.txt` e todos os arquivos listados abaixo.

| Arquivo do backup | Conteúdo |
| --- | --- |
| `banco.dump` | Cópia do PostgreSQL em formato de restauração. |
| `arquivos.tar.gz` | Anexos e arquivos privados de importação. |
| `.env` | Senhas e configuração daquela instalação. |
| `conteudo.json` | Identificação do formato do backup. |
| `hashes.json` | Hashes para verificar os arquivos na restauração. |
| `CONCLUIDO.txt` | Marcador de que todas as etapas de cópia terminaram. |

Se a janela mostrar erro ou o marcador estiver ausente, trate a cópia como incompleta. Corrija a causa e gere um novo backup; não apague a única cópia anterior que você tem.

Depois de gerar a cópia, confira o acesso ao painel e o estado do túnel. Copie a subpasta **inteira** para um dispositivo ou serviço de armazenamento protegido, fora deste computador. Um backup mantido somente no mesmo disco não protege contra defeito ou perda desse disco.

## 3. O que o backup cobre e o que revisar

A cópia inclui o banco, anexos, arquivos privados de importação e `.env`. Ela não inclui o histórico de logs, as imagens Docker ou a fila operacional do RabbitMQ.

Por esse motivo, faça a cópia em um momento sem disparos pendentes sempre que possível. Depois de restaurar, confira agendamentos, campanhas e estados de mensagens antes de retomar envios. Não reenvie automaticamente todos os itens que aparecerem pendentes: alguns podem já ter sido entregues antes da interrupção.

Contas da Meta, configuração do domínio, regras do túnel e serviços externos não são recriados por esse backup. Preserve o acesso às suas próprias contas. O token do túnel é guardado no `.env`, mas a configuração da rota permanece no provedor.

## 4. Restaurar em outro computador Windows

O comando de restauração foi feito para uma instalação **nova**, sem volumes do ZapVoice anteriores. Ele recusa executar quando detecta volumes existentes, para evitar sobreposição de dados.

1. Prepare o Windows e o Docker no novo computador seguindo o guia de instalação.
2. Extraia a mesma versão do ZIP usada para criar o backup.
3. **Não execute `01-INSTALAR.cmd` nessa nova pasta antes de restaurar.** A restauração utilizará o `.env` do backup.
4. Dentro da pasta nova, crie `backups` e copie para ela a subpasta completa do backup, mantendo o nome.
5. Pare o sistema no computador antigo. Isso evita dois processadores e dois conectores operando sobre a mesma conta ao mesmo tempo.
6. Abra o Docker Desktop no computador novo.
7. Execute `06-RESTAURAR.cmd`.
8. Informe apenas o nome da subpasta, por exemplo `20261123-153000-a1b2c3`.
9. Confira o aviso e digite `RESTAURAR` para continuar.
10. Aguarde a verificação dos arquivos, montagem da aplicação e restauração do banco e dos anexos. A API, o worker e o túnel permanecem parados ao terminar.
11. Planeje a retomada: agendamentos vencidos podem executar assim que o sistema iniciar. Em uma migração planejada, suspenda previamente as campanhas/agendamentos na origem antes de gerar o backup que será transferido.
12. Quando estiver pronto para retomar, execute `02-INICIAR.cmd` e entre usando o e-mail e a senha do backup.
13. Confira contatos, conversas, anexos, templates e configurações; revise campanhas e agendamentos.
14. Confira o túnel no provedor e faça novamente um teste autorizado de envio e resposta.

Não inicie simultaneamente a instalação antiga depois da mudança. Se o endereço público mudar, ajuste `PUBLIC_URL`, a rota do túnel e o callback na Meta. Links de mídia já enviados com o endereço antigo não são reescritos automaticamente.

### Se já houver uma instalação no destino

Não remova volumes para contornar a recusa. Faça um backup dos dados que existem no destino e peça ajuda para planejar a substituição. O comando fornecido não faz mesclagem de dois bancos.

Se uma restauração falhar depois de criar volumes, o comando também recusará uma segunda tentativa automática nesse destino. Preserve os arquivos e a mensagem de erro para uma recuperação orientada; não considere a cópia restaurada até terminar a conferência.

## 5. Atualizar o programa com um novo pacote

1. Leia as instruções de atualização fornecidas com a nova versão.
2. Faça um backup completo e confira a cópia externa.
3. Pare o sistema com `03-PARAR.cmd`.
4. Extraia a nova versão para uma pasta separada.
5. Copie o `.env` da instalação anterior para a nova pasta. Preserve também a pasta `backups`, ou mantenha-a guardada em outro local.
6. Não altere o nome do projeto Docker `zapvoice-cliente`. Ele é usado para localizar os volumes existentes.
7. Execute `01-INSTALAR.cmd` na nova pasta. O instalador preserva o `.env`, monta a nova imagem e usa os volumes existentes.
8. Confira login, contatos, anexos, conexão Meta, recebimento e agendamentos.

Não aplique uma versão incompatível com o banco sem as instruções correspondentes. Uma atualização de esquema pode impedir simplesmente voltar à imagem anterior; mantenha o ZIP e o backup anteriores juntos para um procedimento de recuperação.

## 6. Alterar a senha do administrador principal

O administrador principal é sincronizado com `SUPER_ADMIN_EMAIL` e `SUPER_ADMIN_PASSWORD` do `.env` durante a inicialização.

1. Faça uma cópia protegida do `.env` atual.
2. Abra `.env` no Bloco de Notas.
3. Altere somente `SUPER_ADMIN_PASSWORD`, mantendo o formato `SUPER_ADMIN_PASSWORD='sua-nova-senha'`.
4. Use uma senha única e forte, com pelo menos 12 caracteres, letras maiúsculas, minúsculas, números e símbolos. Para evitar erros de edição, não use aspas simples, quebras de linha ou espaços no início/fim.
5. Salve como `.env`, sem adicionar `.txt`.
6. Execute `02-INICIAR.cmd` e teste o novo acesso.

Não troque o e-mail do administrador principal sem revisar os usuários: a inicialização remove outros cadastros com o papel de superadministrador que não correspondam ao e-mail configurado. Para atendentes, use perfis apropriados pelo painel.

Não altere `SECRET_KEY`, `PASSWORD_PEPPER`, `DB_PASSWORD` e `QUEUE_PASSWORD` como se fossem senhas comuns de login. Banco, fila e dados protegidos dependem desses valores; sua rotação requer um procedimento próprio. Conserve esses valores nos backups.

## 7. Revogar e substituir credenciais externas

Se um token da Meta for revogado ou expirar, gere outro na conta da empresa e substitua o campo correspondente no painel. Se o App Secret for alterado, atualize `META_APP_SECRET` no `.env` e execute `02-INICIAR.cmd`.

Para trocar o conector Cloudflare, gere o token apropriado, atualize `TUNNEL_TOKEN` e execute `02-INICIAR.cmd`. Revise a rota no provedor e teste o webhook.

Para desativar o conector incluído, deixe `TUNNEL_TOKEN=''` e execute `02-INICIAR.cmd`. O conector anterior é parado; o painel local continua disponível. O recebimento externo ficará interrompido enquanto não houver outro caminho até a aplicação.

## 8. Rotina sugerida

- Diariamente: conferir conexões, pendências, espaço e erros de envio.
- Em frequência compatível com a operação: fazer backup e copiar para outro dispositivo protegido.
- Antes de atualizar: fazer uma cópia completa e preservar o pacote anterior.
- Periodicamente: testar uma restauração em ambiente separado e revisar os acessos da equipe.
- Ao desligar definitivamente uma instalação: guardar uma cópia verificada e revogar credenciais que não serão mais usadas.

Não use ferramentas de limpeza que apaguem indiscriminadamente volumes do Docker. `03-PARAR.cmd` interrompe o serviço preservando os dados; remover volumes ou resetar o Docker pode excluir o histórico permanentemente.
