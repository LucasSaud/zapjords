# 02 — Conectar sua conta Meta e receber mensagens

## 1. Entender os dados necessários

O ZapVoice usa a **WhatsApp Cloud API**, oferecida pela Meta. Nesta instalação, o caminho recomendado é configurar manualmente as credenciais da sua própria conta.

| Dado | O que representa | Onde configurar no ZapVoice |
| --- | --- | --- |
| **Phone Number ID / ID do número de telefone** | Identificador técnico do número na Meta. Não é o telefone com DDD. | Configurações → WhatsApp → `WA_PHONE_NUMBER_ID`. |
| **WhatsApp Business Account ID / WABA ID** | Identificador da conta de mensagens vinculada ao WhatsApp. O painel da Meta também pode usar “Messaging account ID”. Não confunda com o ID do portfólio empresarial. | `WA_BUSINESS_ACCOUNT_ID`. |
| **Access Token / Token de acesso** | Autoriza o sistema a acessar a API em nome da sua empresa. | `WA_ACCESS_TOKEN`. |
| **App Secret / Chave secreta do aplicativo** | Permite verificar a assinatura das notificações enviadas pela Meta. | `META_APP_SECRET` no arquivo `.env`. |
| **Verify Token / Token de verificação** | Texto que a Meta compara ao verificar seu endereço de webhook. É diferente do token de acesso. | Já é gerado na instalação em `WHATSAPP_VERIFY_TOKEN`; copie para a Meta. |
| **Callback URL / URL de retorno** | Endereço público para entregar mensagens e mudanças de status ao sistema. | Copie a URL mostrada em Configurações → WhatsApp → Webhook e cole na Meta. |
| **PIN de verificação em duas etapas** | PIN de registro do seu número, quando exigido. Não é o código recebido por SMS. | Campo PIN de Registro, se o seu procedimento exigir. |

O **App ID** identifica o aplicativo. O **Business Portfolio ID** identifica o portfólio empresarial. Eles não substituem o Phone Number ID nem o WABA ID. O **Config ID** é usado em outros fluxos, como cadastro incorporado; não é necessário para o procedimento manual deste guia.

## 2. Criar o aplicativo e localizar os IDs

1. Entre em [Meta for Developers — Aplicativos](https://developers.facebook.com/apps/) com uma conta autorizada a administrar o negócio. Conclua o cadastro de desenvolvedor se for solicitado.
2. Crie um aplicativo e selecione o caso de uso para conectar a empresa aos clientes pelo WhatsApp.
3. Vincule o portfólio empresarial da sua empresa.
4. Abra a área do WhatsApp, normalmente **Casos de uso → Personalizar → Configuração da API**, ou **WhatsApp → Configuração da API**.
5. Selecione ou crie a conta de mensagens/WhatsApp Business e selecione o número a utilizar.
6. Copie separadamente o **Phone Number ID** e o **WABA/Messaging account ID** exibidos.
7. Para os primeiros testes, use o número de teste oferecido pela Meta e cadastre um destinatário autorizado no painel. O token temporário serve para esse teste inicial e precisará ser substituído.

Os nomes das telas variam conforme o tipo de aplicativo. Consulte o [passo a passo oficial da Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started) para localizar a configuração correspondente à sua conta.

## 3. Preparar o número da empresa

No WhatsApp Manager ou no fluxo de configuração da API, adicione o número comercial e conclua os passos solicitados pela Meta, incluindo a comprovação de posse por SMS ou ligação quando oferecida. Confira o nome de exibição, o estado do número e os requisitos apresentados para sua conta.

Se o número já está sendo usado no WhatsApp comum ou WhatsApp Business do celular, **não apague a conta apenas para seguir um tutorial**. Verifique primeiro se o seu cenário exige migração ou se há um fluxo elegível de coexistência. O preenchimento manual das credenciais no ZapVoice não realiza uma migração ou habilita coexistência automaticamente.

Consulte [números comerciais da WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers) e, se aplicável, [integração com usuários do WhatsApp Business app](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).

Antes do uso comercial, conclua os requisitos de publicação, verificação, acesso e faturamento exibidos na sua conta. Mensagens podem ter cobrança e limites definidos pela Meta. Não considere o sucesso com um número de teste como liberação automática para todos os destinatários.

## 4. Gerar um token de usuário do sistema

1. Abra [Configurações do negócio](https://business.facebook.com/settings/) e selecione o portfólio correto.
2. Entre em **Usuários → Usuários do sistema** e crie um usuário para a integração.
3. Atribua os ativos necessários: o aplicativo, a conta do WhatsApp e a conta de mensagens correspondente. Verifique as permissões de gerenciamento dos ativos.
4. Na opção de gerar token, escolha o aplicativo correto.
5. Conceda `whatsapp_business_messaging` e `whatsapp_business_management`. Conceda `business_management` quando exigida pelo fluxo de gerenciamento de ativos da Meta.
6. Selecione a validade adequada entre as opções disponibilizadas e copie o token para um local protegido.
7. Substitua o token temporário no campo `WA_ACCESS_TOKEN` do ZapVoice e salve.

Um token de longa duração pode ser revogado ou perder acesso quando permissões e ativos mudam. “Permanente” não significa que nunca será necessário gerar outro. Não envie esse token por mensagens ou capturas de tela.

Referência: [guia oficial de tokens e usuários do sistema](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens).

## 5. Obter o App Secret

No painel do aplicativo, abra **Configurações do aplicativo → Básico** e localize **Chave secreta do aplicativo / App Secret**. Use a opção de exibir e conclua a confirmação de identidade, se solicitada. Copie o valor do mesmo aplicativo responsável pelo webhook.

Abra o `.env` da instalação e preencha, mantendo as aspas simples:

```dotenv
META_APP_SECRET='COLE_A_CHAVE_SECRETA_DO_SEU_APLICATIVO'
```

Não copie o App Secret para `WA_ACCESS_TOKEN` ou `WHATSAPP_VERIFY_TOKEN`. Não coloque segredos em arquivos da interface. O sistema usa o App Secret no servidor para conferir `X-Hub-Signature-256`. Consulte a [explicação oficial da verificação dos webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/create-webhook-endpoint).

## 6. Cadastrar os dados no painel

1. Entre em `http://localhost:8000`.
2. Selecione **Minha Empresa**, ou a empresa que você criou, no seletor **Cliente Ativo**.
3. Abra **Configurações → WhatsApp / WhatsApp Cloud API (Meta)**.
4. Preencha ID do telefone, ID da conta e token de acesso.
5. Salve. Quando os campos estiverem mascarados, use o botão de revelar para conferir o valor antes de testar, se necessário.
6. Use **Testar Token** e confirme a resposta de sucesso.

Se houver erro, confira se o token pertence ao mesmo aplicativo/negócio dos IDs e se o usuário do sistema tem acesso aos ativos. Um teste de token bem-sucedido confirma a chamada de API; o recebimento depende também do webhook abaixo.

Não ative o cadastro incorporado apenas para seguir este guia. Deixe configurações de Embedded Signup sem preenchimento e use os campos manuais.

### Número ainda não registrado na API

Verificar a posse do telefone por SMS e registrá-lo na Cloud API são etapas distintas. Se o número precisar de registro, configure seu PIN de seis dígitos em **PIN de Registro**, salve e confira o perfil do WhatsApp. Quando o nome estiver aprovado e a opção estiver disponível, use **Ativar Certificado**. O sistema faz a solicitação de registro e mostra o resultado. Não utilize um PIN de exemplo: use o PIN definido para o seu número. Se a opção estiver indisponível ou houver erro, conclua os requisitos pendentes no painel Meta e consulte o procedimento oficial de números comerciais.

## 7. Dar à Meta um endereço HTTPS público

`http://localhost:8000` funciona somente no seu computador. A Meta precisa de uma URL pública com certificado válido para entregar eventos. O túnel conecta essa URL à aplicação local. O computador e o conector precisam permanecer funcionando.

### Opção incluída: Cloudflare Tunnel com domínio próprio

Prepare uma conta Cloudflare e um domínio seu adicionado e ativo nessa conta. Se o domínio ainda não estiver configurado, conclua primeiro a ativação de DNS no painel Cloudflare.

1. Abra [Cloudflare](https://dash.cloudflare.com/) e localize **Networking → Tunnels**. Em algumas contas a área aparece em Cloudflare One/Zero Trust, dentro de Networks/Connectors.
2. Crie um túnel e dê um nome, como `zapvoice-local`.
3. Na instalação do conector, escolha Docker e copie **somente o token** exibido no comando. Não cole o comando inteiro no `.env`; este pacote já tem o conector.
4. Preencha no `.env`:

```dotenv
PUBLIC_URL='https://atendimento.seudominio.com.br'
META_APP_SECRET='COLE_A_CHAVE_SECRETA_DO_SEU_APLICATIVO'
TUNNEL_TOKEN='COLE_SOMENTE_O_TOKEN_DO_TUNEL'
```

5. Troque o domínio de exemplo pelo seu. A URL deve começar com `https://`, sem `/api`, sem caminho e sem barra final.
6. Execute `02-INICIAR.cmd`.
7. No túnel, adicione uma rota de aplicação publicada com o subdomínio e domínio escolhidos. Selecione tipo **HTTP** e serviço **`api:8000`**.
8. Salve e confira o estado **Healthy**.

Referência: [criar túnel pelo painel Cloudflare](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/get-started/create-remote-tunnel/).

**Use `api:8000` como destino neste pacote.** O conector roda dentro de um contêiner; `localhost:8000` apontaria para o próprio conector, e não para a aplicação.

Abra a URL HTTPS em uma janela privada e confira se a tela de login aparece. Faça outro teste pelo celular usando a rede móvel, sem o Wi-Fi da empresa. Não coloque uma tela de login adicional do provedor, CAPTCHA ou desafio de navegador sobre o caminho do webhook: a Meta precisa acessá-lo diretamente.

O hostname publicado permite chegar à aplicação pela internet. Use a senha forte gerada, mantenha o Windows e Docker atualizados e restrinja o compartilhamento do acesso. O banco e a fila continuam sem portas publicadas.

Um túnel temporário com endereço que muda não é apropriado para a configuração permanente. Se optar por outro provedor, providencie um endereço HTTPS estável, direcione-o para a aplicação local e mantenha `PUBLIC_URL` coerente; o `TUNNEL_TOKEN` pode ficar vazio nesse caso.

## 8. Cadastrar e assinar o webhook

Depois que o endereço HTTPS funcionar:

1. Reabra o painel e, em **Configurações → WhatsApp**, localize **Configuração de Webhook (Meta)**.
2. Para uma única empresa, pode usar a URL padrão `https://SEU-DOMINIO/api/meta`.
3. Para mais de uma empresa, marque **Usar Webhook Exclusivo por Cliente**, salve e copie a URL exata exibida, incluindo o slug. A empresa precisa ter sido salva antes da verificação.
4. Copie o **Token de Verificação** exibido. Ele corresponde ao valor gerado em `WHATSAPP_VERIFY_TOKEN` no `.env`.
5. No aplicativo Meta, abra a área de configuração de webhooks do WhatsApp.
6. Cole a URL no campo **Callback URL** e o token no campo **Verify token**.
7. Use **Verificar e salvar**.
8. Assine o campo **`messages`**. Confira também que o aplicativo está associado/inscrito na conta de WhatsApp que você usa; se o painel oferecer essa etapa, conclua-a.

Receber a resposta de verificação não basta se o campo `messages` não estiver assinado. Os eventos desse campo incluem mensagens recebidas e mudanças de status. Veja [campos e permissões dos webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview).

Ao abrir `/api/meta` diretamente no navegador, sem os parâmetros de verificação enviados pela Meta, uma resposta 403 pode ser esperada. O teste correto é a verificação no painel Meta seguida de uma mensagem real de teste.

### Confirmar a inscrição do aplicativo na conta

Além de assinar `messages`, o aplicativo precisa estar inscrito na WABA. Quando essa associação não tiver sido feita pelo fluxo do painel, a [coleção oficial da Meta](https://www.postman.com/meta/whatsapp-business-platform/documentation/wlk6lh4/whatsapp-cloud-api?entity=request-13382743-eb9a6721-1056-4db2-b00a-2290e04b5b5d) documenta a chamada `POST /{WABA-ID}/subscribed_apps`.

Você pode executá-la no PowerShell do Windows. Digite a versão da Graph API exibida na configuração do seu aplicativo (no formato `vNN.0`), o WABA ID e seu token válido. O token é solicitado de forma oculta e não é escrito no comando:

```powershell
$versaoMeta = Read-Host 'Versao da Graph API exibida no aplicativo, incluindo o v'
$contaMeta = Read-Host 'WABA ID / Messaging account ID'
if ($versaoMeta -notmatch '^v[0-9]+\.0$' -or $contaMeta -notmatch '^[0-9]+$') {
    throw 'Confira a versao da API e o identificador numerico da conta.'
}
$segredoMeta = Read-Host 'Token de acesso da Meta' -AsSecureString
$ponteiroMeta = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($segredoMeta)
try {
    $tokenMeta = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ponteiroMeta)
    $cabecalhoMeta = @{ Authorization = "Bearer $tokenMeta" }
    $urlMeta = "https://graph.facebook.com/$versaoMeta/$contaMeta/subscribed_apps"
    Invoke-RestMethod -Method Post -Uri $urlMeta -Headers $cabecalhoMeta
    Invoke-RestMethod -Method Get -Uri $urlMeta -Headers $cabecalhoMeta
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ponteiroMeta)
    Remove-Variable tokenMeta,cabecalhoMeta,segredoMeta -ErrorAction SilentlyContinue
}
```

O POST deve indicar sucesso, e a consulta seguinte deve listar o aplicativo esperado. Se houver erro de permissão, confira `whatsapp_business_management` e a atribuição da conta ao usuário do sistema. Se já existir outra integração nesse número, revise com o responsável os efeitos de acrescentar este aplicativo antes de executar.

## 9. Testar o ciclo completo

Faça os testes com um telefone seu ou autorizado, antes de usar uma lista de contatos:

1. Confira `04-STATUS.cmd`: `api`, `worker`, `db` e `rabbit` devem estar em execução; o túnel deve estar Healthy no provedor.
2. No ZapVoice, abra **Templates**, sincronize a lista e selecione um modelo aprovado. Se estiver usando a conta de teste, utilize um modelo e destinatário permitidos naquele ambiente.
3. Envie para o telefone de teste e confira o recebimento no celular.
4. Responda pelo celular. Abra **Chat/Atendimento** e confira a conversa e a mensagem.
5. Responda pelo chat enquanto a janela de atendimento estiver aberta.
6. Teste um anexo e confira se o destinatário consegue abri-lo. Configure a URL pública antes de criar anexos de produção; anexos antigos com `localhost` podem precisar ser reenviados.
7. Confira os estados de envio e a ausência de erros na interface.

Se o envio funciona e a resposta não aparece, priorize a revisão do túnel, webhook, assinatura `messages`, App Secret e empresa selecionada. Se nem o envio funciona, revise token, IDs, estado do número e permissões.

## 10. Mensagens livres, templates e autorização

Uma mensagem recebida do cliente abre a janela de atendimento de 24 horas da plataforma. Dentro dela, podem ser usadas mensagens livres de atendimento conforme as regras aplicáveis. Para iniciar contato fora dessa janela, use um template aprovado e adequado ao propósito. Verifique o [guia oficial de envio de mensagens](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages).

Crie modelos em **Templates**, preencha idioma, categoria, texto e exemplos de variáveis, envie para análise e aguarde aprovação. Modelos rejeitados, pausados ou ainda em análise não devem ser tratados como prontos para campanha. Consulte [templates da Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview).

Trabalhe com contatos que autorizaram o recebimento, respeite pedidos de parada e acompanhe a qualidade da conta. Consulte os limites e custos no painel da própria Meta; este pacote não inclui saldo de mensagens.

## 11. Problemas mais frequentes

| Problema | Verificação recomendada |
| --- | --- |
| Token expirado ou inválido | Gere um token válido, confira permissões e ativos, atualize no painel e salve. |
| ID incorreto | O Phone Number ID não é o telefone. O WABA ID não é o ID do portfólio empresarial. |
| Erro 403 ao verificar webhook | Confira a igualdade do Verify Token, a URL e, se houver, o slug da empresa. |
| Verifica, mas não recebe | Confira assinatura `messages`, associação do app à conta, conector, worker e se o teste foi feito no número correto. |
| Logs mostram assinatura inválida | Confira `META_APP_SECRET` do aplicativo responsável; execute `02-INICIAR.cmd` após corrigir o `.env`. |
| Erro 502 no endereço público | Confira o destino HTTP `api:8000` e se a API está saudável. |
| Túnel desconectado | Confira internet, token, firewall e estado do conector na Cloudflare. |
| Número pendente | Conclua as etapas de número/registro no painel Meta. Não repita exclusões ou migrações sem conferir o procedimento correto. |
| Modelo não aparece | Confira WABA, sincronização, aprovação, idioma e permissões do token. |
| Anexo não abre no celular | Confira se a URL foi gerada com o domínio HTTPS público, se o arquivo existe e se o túnel está ativo. |

Nunca compartilhe o token de acesso, App Secret, token do túnel ou o conteúdo integral do `.env` ao pedir ajuda.
