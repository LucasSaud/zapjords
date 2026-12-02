# 01 — Instalação detalhada no Windows

## 1. Preparar o computador

Use Windows 11 de 64 bits em computador Intel/AMD. Esta entrega foi preparada para contêineres Linux no Docker Desktop. Windows Server e computadores ARM não fazem parte deste procedimento de instalação.

Antes de instalar, salve seus documentos: a preparação do Windows pode exigir reinicialização. Em equipamento da empresa, peça ao responsável de TI para habilitar a virtualização e instalar os componentes quando sua conta não tiver permissão.

Abra o **Gerenciador de Tarefas → Desempenho → CPU** e procure **Virtualização: Habilitado**. Se estiver desabilitada, o fabricante ou a equipe de TI deve habilitá-la no firmware do computador.

Os requisitos de versão do Windows e do WSL mudam com o Docker Desktop. Confira a [página oficial de instalação para Windows](https://docs.docker.com/desktop/setup/install/windows-install/) antes de baixar o instalador. Verifique também as condições de licença do Docker Desktop aplicáveis à sua empresa.

## 2. Instalar ou atualizar o WSL 2

O WSL permite executar os componentes Linux usados pelo sistema dentro do Windows. Você não precisa administrar uma instalação Linux para usar o ZapVoice.

1. Abra o menu Iniciar e pesquise **PowerShell**.
2. Clique com o botão direito e escolha **Executar como administrador**.
3. Se o WSL ainda não estiver instalado, execute:

```powershell
wsl --install
```

4. Aguarde e reinicie o Windows quando solicitado.
5. Se a distribuição Linux abrir pela primeira vez, conclua a criação do usuário e da senha solicitados por ela. Esse acesso é separado do acesso ao ZapVoice.
6. Em uma nova janela do PowerShell, confira e atualize:

```powershell
wsl --update
wsl --version
wsl --status
```

Se o comando de instalação apresentar apenas ajuda ou ocorrer erro, siga a [orientação oficial da Microsoft em português](https://learn.microsoft.com/pt-br/windows/wsl/install). Em redes administradas, downloads e habilitação de recursos podem depender da equipe de TI.

## 3. Instalar e abrir o Docker Desktop

1. Baixe o instalador pela [documentação oficial do Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/).
2. Execute o instalador e selecione o backend **WSL 2**, quando essa opção for oferecida.
3. Reinicie ou encerre a sessão se o instalador solicitar.
4. Abra **Docker Desktop** pelo menu Iniciar e aguarde o mecanismo ficar em execução.
5. Nas configurações, confira que está usando WSL 2 e contêineres **Linux**. Se aparecer **Switch to Linux containers** no menu, use essa opção.
6. Abra uma nova janela do PowerShell e execute:

```powershell
docker version
docker compose version
```

O primeiro comando deve mostrar informações de **Client** e **Server**, sem erro de conexão. O segundo deve mostrar a versão do Compose. Se `docker` não for reconhecido, feche o terminal, reabra e confira se a instalação foi concluída.

## 4. Extrair o pacote

1. Localize o ZIP recebido em Downloads.
2. Clique com o botão direito → **Extrair Tudo**.
3. Escolha uma pasta local curta, como `C:\ZapVoice`, na qual seu usuário tenha permissão de escrita.
4. Abra a pasta que contém `README.md`, `compose.yaml` e `01-INSTALAR.cmd`. Se a extração tiver criado uma pasta adicional `ZapVoice-Windows`, os arquivos estarão dentro dela.

Evite executar em pastas temporárias, de rede ou sincronizadas com OneDrive. Não execute de dentro do ZIP. A pasta é utilizada novamente para iniciar, parar e manter o sistema.

No Explorador, habilite **Exibir → Mostrar → Extensões de nomes de arquivos**. Isso ajuda a identificar os `.cmd` e evita salvar a configuração com extensão errada.

## 5. Executar a instalação

1. Confirme que o Docker Desktop está aberto.
2. Dê dois cliques em `01-INSTALAR.cmd`.
3. Informe o e-mail que deseja usar como administrador.
4. A janela exibirá uma senha inicial aleatória. Guarde-a em local protegido.
5. Aguarde os downloads, a montagem da aplicação e a inicialização dos serviços. A primeira execução pode levar vários minutos, conforme a conexão e o computador.
6. Ao concluir, o navegador abrirá `http://localhost:8000`.

O instalador cria um `.env` privado e baixa dependências públicas. Ele verifica o banco, a página da aplicação e a existência do administrador antes de iniciar o processamento de mensagens. Em uma nova tentativa, o `.env` existente é preservado.

Se houver erro, a janela ficará aberta para leitura. Resolva a causa e execute `01-INSTALAR.cmd` novamente. Uma mensagem de erro não significa que você deve excluir dados ou reinstalar o Docker.

### Alternativa pelo PowerShell

Se a pasta utilizada for `C:\ZapVoice\ZapVoice-Windows`, execute:

```powershell
Set-Location 'C:\ZapVoice\ZapVoice-Windows'
.\01-INSTALAR.cmd
```

Ajuste o caminho para a pasta real. Use aspas em caminhos com espaços.

Os arquivos `.cmd` executam o script PowerShell com a política de execução ajustada **somente para aquele processo**. Não é necessário alterar permanentemente a política do Windows. Caso a política corporativa bloqueie a execução, solicite à TI a liberação do pacote recebido; o script não contorna políticas corporativas.

## 6. Primeiro acesso

1. Abra [o painel local](http://localhost:8000).
2. Informe o e-mail cadastrado e a senha exibida pelo instalador.
3. Selecione **Minha Empresa** no seletor **Cliente Ativo**, caso ainda não esteja selecionada.
4. Abra **Configurações** e personalize a identificação da empresa.
5. Continue no [guia da Meta](02-META-E-WEBHOOK.md).

Se esquecer a senha inicial, abra o `.env` e consulte `SUPER_ADMIN_PASSWORD`. O administrador principal é sincronizado com esse arquivo a cada inicialização. Para alterar a senha dele, siga o guia de manutenção; alterar apenas o cadastro no painel pode ser revertido na próxima inicialização.

## 7. Uso diário

- Iniciar: abra o Docker Desktop e execute `02-INICIAR.cmd`.
- Acessar: abra `http://localhost:8000` no mesmo computador.
- Parar: execute `03-PARAR.cmd` antes de uma parada planejada.
- Conferir: execute `04-STATUS.cmd`.
- Depois de editar `.env`: execute `02-INICIAR.cmd` para aplicar os valores. Um simples comando `restart` não aplica todas as alterações de configuração.

Os serviços usam reinicialização automática enquanto o Docker estiver em execução, mas ainda é necessário iniciar o Docker após entrar no Windows. Configure a inicialização do Docker com a sessão do usuário, se desejar, e confirme o funcionamento após reiniciar o computador.

Para funcionamento contínuo, configure **Configurações do Windows → Sistema → Energia** para evitar suspensão durante o expediente. Considere alimentação estável e internet confiável. Não feche a tampa do notebook se isso suspender o equipamento.

## 8. Dados e rede

O banco e os arquivos ficam em volumes locais administrados pelo Docker. A pasta de instalação contém o programa e sua configuração; copiar somente essa pasta não copia o banco.

O painel fica vinculado à interface local `127.0.0.1:8000`. Isso permite acesso pelo próprio computador. O banco e a fila não publicam portas no Windows. Para receber eventos da Meta, configure o túnel HTTPS conforme o guia seguinte. Não é necessário abrir portas no roteador.

O armazenamento de anexos usa o disco local. Um indicador de S3 ou armazenamento externo como “offline” é esperado enquanto nenhum armazenamento externo estiver configurado; não significa, por si só, falha nos anexos locais.

## 9. Solução de problemas

| Sintoma | O que verificar |
| --- | --- |
| `docker` não reconhecido | Instale o Docker Desktop, reabra o terminal e confirme `docker version`. |
| Não conecta ao Docker | Abra o Docker Desktop; aguarde o mecanismo iniciar; confira WSL e contêineres Linux. |
| Erro de virtualização ou WSL | Confira a virtualização, execute `wsl --update`, reinicie e consulte a documentação oficial. |
| Porta 8000 já ocupada | Outro programa pode estar usando a porta. Identifique-o com `Get-NetTCPConnection -LocalPort 8000`; pare o programa correto ou peça ajuda à TI. Não encerre processos desconhecidos. |
| Falha ao baixar imagens ou pacotes | Confira internet, VPN, proxy, firewall, data/hora do Windows e espaço em disco. Tente a instalação novamente após corrigir a conexão. |
| `api` não fica saudável | Consulte os logs; verifique `.env`, espaço, banco e integridade dos arquivos. Não apague volumes. |
| Instalação acusa arquivo alterado | Use uma nova extração do ZIP original. Preserve `.env` e backups de uma instalação já utilizada. |
| Tela branca | Confirme `04-STATUS.cmd`, recarregue com `Ctrl+F5` e tente uma janela privada. Confira se o endereço é `http://localhost:8000`. |
| Acesso recusado no login | Use o e-mail e a senha do `.env`. Confira se não há espaços copiados e execute `02-INICIAR.cmd` após uma alteração. |
| Mensagens não chegam | Veja túnel, assinatura do webhook, token e empresa selecionada no guia da Meta. |
| Campanhas ficam pendentes | Confira se `worker` e `rabbit` estão em execução, as datas, as credenciais e as falhas registradas. |
| Pouco espaço | Faça backup em outro dispositivo e peça ajuda para revisar anexos e retenção. Não use limpeza de volumes do Docker indiscriminadamente. |

### Consultar logs

Abra o PowerShell na pasta de instalação:

```powershell
docker compose ps -a
docker compose logs --tail 100 api worker
docker compose logs --tail 100 db rabbit
```

Para acompanhar em tempo real:

```powershell
docker compose logs --follow --tail 50 api worker
```

`Ctrl+C` encerra apenas a visualização dos logs. Os serviços continuam rodando. Os logs podem conter telefones, mensagens e outros dados de atendimento; remova esses dados antes de compartilhar trechos com suporte.

**Nunca execute `docker compose down -v`, `docker volume prune` ou a opção de apagar dados/resetar o Docker para resolver um problema sem um backup conferido. Essas ações podem apagar seus dados.**
