# ZapVoice — instalação e uso no Windows

Este pacote instala o ZapVoice no seu computador: painel de atendimento, contatos, templates, campanhas, automações e CRM. Você acessa o sistema pelo navegador. O banco de dados e os arquivos recebidos ficam nos volumes locais do Docker Desktop.

Leia este arquivo primeiro. Os guias abaixo trazem as instruções completas, em português. Arquivos `.md` podem ser abertos com o Bloco de Notas: botão direito → **Abrir com → Bloco de Notas**.

## 1. O que você precisa

- Computador com Windows 11 de 64 bits, processador Intel ou AMD, virtualização habilitada e versão compatível com o Docker Desktop atual.
- Docker Desktop com WSL 2 e contêineres Linux. A preparação está no guia de instalação.
- Como referência de capacidade para esta aplicação: 8 GB de RAM no mínimo, preferencialmente 16 GB, e 20 GB livres inicialmente. O espaço necessário cresce com mensagens, anexos e backups.
- Internet para a primeira instalação e para enviar/receber mensagens pela Meta. O ZIP não contém as imagens Docker nem todos os pacotes Python; eles são baixados automaticamente na instalação.
- Suas próprias contas da Meta, um número habilitado na WhatsApp Business Platform e as credenciais descritas no guia da Meta.
- Para receber mensagens e confirmações: endereço HTTPS público estável e um túnel até o computador. O guia explica a opção com Cloudflare e domínio próprio.

O sistema não funciona como serviço de mensagens totalmente offline. Para automações contínuas, o computador precisa permanecer ligado, conectado à internet, com Docker e sistema em execução. Fechar o navegador não para o serviço; suspender ou desligar o computador interrompe a operação.

## 2. Ordem recomendada

1. Leia [Instalação no Windows](guias/01-INSTALACAO-WINDOWS.md).
2. Extraia **todo** o ZIP para uma pasta local, por exemplo `C:\ZapVoice`. Não execute os arquivos de dentro da janela do ZIP.
3. Abra o Docker Desktop e aguarde ficar pronto.
4. Execute `01-INSTALAR.cmd` com dois cliques.
5. Informe seu e-mail e guarde a senha inicial exibida. Aguarde a conclusão.
6. Acesse [o painel local](http://localhost:8000) e entre com o acesso criado.
7. Siga [Meta e recebimento de mensagens](guias/02-META-E-WEBHOOK.md).
8. Faça o teste completo de envio e resposta antes de criar uma campanha.
9. Consulte [Como usar](guias/03-COMO-USAR.md) e [Backup e manutenção](guias/04-BACKUP-E-MANUTENCAO.md).

## 3. Arquivos que você usará

| Arquivo | Quando usar |
| --- | --- |
| `01-INSTALAR.cmd` | Primeira instalação; monta a aplicação e inicia os serviços. Também pode concluir uma instalação interrompida, preservando o `.env` existente. |
| `02-INICIAR.cmd` | Iniciar novamente ou aplicar alterações feitas no `.env`. |
| `03-PARAR.cmd` | Parar os serviços, mantendo o banco e os arquivos. |
| `04-STATUS.cmd` | Conferir os serviços e identificar falhas de inicialização. |
| `05-BACKUP.cmd` | Criar uma cópia do banco, anexos, importações e configuração; interrompe brevemente o atendimento. |
| `06-RESTAURAR.cmd` | Restaurar um backup completo em uma instalação nova, sem volumes anteriores. |
| `.env` | Configuração privada, criada na instalação. Contém as senhas e chaves da sua instalação. |
| `.env.example` | Modelo de referência vazio. Não é o arquivo utilizado pelos serviços. |
| `integridade.json` | Lista de verificação dos arquivos originais; o instalador confere a integridade antes de montar a aplicação. |

As pastas `backend` e `runtime`, o `Dockerfile`, o `compose.yaml` e o `gerenciar.ps1` são componentes da instalação. Mantenha-os na estrutura recebida. A pasta `backups` será criada durante o uso. Os avisos legais das bibliotecas da interface estão em `LICENCAS-TERCEIROS.txt`.

## 4. Configuração inicial e acesso

O instalador gera senhas diferentes para cada instalação, cria o administrador com seu e-mail e prepara uma empresa inicial chamada **Minha Empresa**. Você pode personalizar os dados pelo painel. O acesso local padrão é `http://localhost:8000`.

O arquivo `.env` fica ao lado dos arquivos `.cmd`. Para abri-lo, use **Abrir com → Bloco de Notas**, ou abra o PowerShell na pasta e execute `notepad .env`. Não salve como `.env.txt`.

As credenciais do WhatsApp são cadastradas em **Configurações → WhatsApp / WhatsApp Cloud API (Meta)**, com a empresa correta selecionada. `PUBLIC_URL`, `META_APP_SECRET` e `TUNNEL_TOKEN` ficam no `.env`. O token de verificação é gerado pelo instalador. O guia da Meta explica cada valor e onde obtê-lo.

**Guarde o `.env` junto de seus backups em local protegido.** A chave `SECRET_KEY` participa da proteção dos tokens salvos; trocá-la sem um procedimento de migração pode impedir o uso das credenciais existentes. Não compartilhe o arquivo completo em pedidos de suporte.

## 5. Antes de atender clientes reais

- Confirme que a conta e o número da Meta são da sua empresa.
- Teste o token no painel e confirme que o webhook foi aceito pela Meta.
- Envie um template para um número de teste autorizado e responda pelo celular; confira a chegada da resposta no chat.
- Faça um teste com anexo depois de configurar o HTTPS público.
- Confira idioma, variáveis, destinatários e horário antes de confirmar qualquer campanha. Nesta instalação, os envios são reais quando há credenciais válidas.
- Faça um backup e guarde uma cópia fora deste computador.

O uso do WhatsApp depende das permissões, limites, aprovação de modelos e condições da sua conta Meta. A configuração local não substitui esses requisitos. Módulos de e-mail, IA, Instagram e plataformas externas dependem de contas e configurações próprias, e não são ativados automaticamente.

## 6. Guias completos

- [01 — Preparação do Windows, instalação, acesso e solução de problemas](guias/01-INSTALACAO-WINDOWS.md)
- [02 — Dados da Meta, número, token, HTTPS, webhook e teste completo](guias/02-META-E-WEBHOOK.md)
- [03 — Operação diária, contatos, campanhas, chat, funis e AppBarber](guias/03-COMO-USAR.md)
- [04 — Backup, restauração, atualização e cuidados com os dados](guias/04-BACKUP-E-MANUTENCAO.md)

Documentação preparada em 23 de novembro de 2026. Os nomes e a localização de telas dos fornecedores podem mudar; os guias incluem links oficiais para conferência.
