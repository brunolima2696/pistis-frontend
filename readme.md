<div align="center" id="topo">

# <code><strong>PoC Pistis · Frontend<br>XRP Ledger · Lending Protocol</strong></code>

![Python](https://img.shields.io/badge/Python_build-3.13-blue?style=for-the-badge&logo=python)
![Netlify](https://img.shields.io/badge/Netlify-site_estático-00C7B7?style=for-the-badge&logo=netlify)
![XRP Ledger](https://img.shields.io/badge/XRP_Ledger-PistisLending-23292F?style=for-the-badge&logo=xrp)
![Status](https://img.shields.io/badge/Status-PoC_distribuída-yellow?style=for-the-badge)

</div>

Interface web da Prova de Conceito (PoC) do Pistis, publicada no Netlify. Oferece áreas para Originador, Depositante, Tomador, Emissor de Credenciais e Verificador, além da visão do fluxo e da documentação.

O frontend é um site estático em HTML, CSS e JavaScript, gerado por um build Python. Chama por HTTPS as APIs dos papéis; o backend e os nós da rede privada XRPL são executados em instâncias EC2 da AWS. O navegador não acessa os nós diretamente, não recebe seeds ou chaves privadas e não assina transações.

O backend utiliza Vault privado com políticas independentes de Depositantes e Tomadores. O Emissor entrega a VC cifrada ao titular; o Verificador recebe uma VP e registra a Credential no ledger, com referência a um recibo público. O Tomador apresenta também sua VC ao Originador. A extensão `PistisLending` exige a atestação na originação e registra o par emissor–tipo no Loan.

---

# 📑 Índice

- [📁 Estrutura do Projeto](#-estrutura-do-projeto)
- [🧬 Dependências do Projeto](#-dependências-do-projeto)
- [🚀 Instalação](#-instalação)
- [▶ Como Executar](#-como-executar)
- [🖥 Interface](#-interface)
- [🧪 Exemplos de Uso](#-exemplos-de-uso)
- [📄 Código-fonte](#-código-fonte)

---

# 📁 Estrutura do Projeto

```text
pistis-frontend/
├── frontend/
│   ├── routes/                   # Definição das páginas, campos e operações
│   ├── templates/                # Templates HTML
│   ├── static/                   # CSS, JavaScript e Mermaid
│   ├── build.py                  # Geração do site e configuração pública
│   ├── render.py                 # Renderização das páginas
│   ├── requirements.txt          # Dependências do build
│   ├── .env.example              # Exemplo das URLs de API
│   └── dist/                     # Site gerado; não versionado
├── docs/diagrams/                # Quatro diagramas do fluxo
├── netlify.toml                  # Build e diretório publicado pelo Netlify
└── readme.md                     # Documentação exibida também na interface
```

As contas, as políticas, as VCs, os pedidos, as propostas, os documentos publicados e os logs são mantidos pelo backend, não neste repositório.

[⬆ Voltar ao topo](#topo)

---

# 🧬 Dependências do Projeto

| Tecnologia | Uso |
|---|---|
| Python 3.13 | Geração do site no build do Netlify |
| `markdown2` | Renderização deste README na página Documentação |
| `python-dotenv` | Leitura de `frontend/.env` quando o build é executado por Python |
| HTML, CSS e JavaScript | Telas e comunicação do navegador com as APIs |
| Mermaid | Renderização dos diagramas na Visão do Fluxo |

As bibliotecas Python estão fixadas em [frontend/requirements.txt](https://github.com/brunolima2696/pistis-frontend/blob/main/frontend/requirements.txt). Elas são usadas durante o build; não há servidor Python no Netlify. Docker, GNU Make e `xrpl-py` não são necessários para publicar ou acessar este frontend.

[⬆ Voltar ao topo](#topo)

---

# 🚀 Instalação

## Pré-requisitos

- Repositório conectado ao Netlify.
- APIs dos cinco papéis disponíveis por HTTPS.
- Origem do site autorizada em `PISTIS_CORS_ORIGINS` em cada serviço do backend.
- Contas e rede XRPL preparadas pelos responsáveis pelo backend.

## Configurar as APIs

Cadastre as seguintes variáveis no Netlify, disponíveis durante o build:

| Variável | Exemplo |
|---|---|
| `PISTIS_LOAN_BROKER_API_URL` | `https://loan-broker.<dominio>` |
| `PISTIS_DEPOSITANTE_API_URL` | `https://depositante.<dominio>` |
| `PISTIS_TOMADOR_API_URL` | `https://tomador.<dominio>` |
| `PISTIS_EMISSOR_DE_CREDENCIAIS_API_URL` | `https://emissor-de-credenciais.<dominio>` |
| `PISTIS_VERIFICADOR_API_URL` | `https://verificador.<dominio>` |

Use a origem HTTPS de cada serviço, sem `/poc-pistis/api/`, caminhos ou parâmetros. As cinco URLs são necessárias para a implantação com um serviço por papel.

`PISTIS_API_URL` é uma alternativa para uma API única ou gateway que encaminhe todas as operações, inclusive `context?role=...`, ao serviço correto. Uma variável específica do papel prevalece sobre essa URL comum; apontar a URL comum para apenas um dos cinco serviços não substitui os demais.

Essas URLs são públicas e incorporadas ao JavaScript durante o build. Não cadastre seeds, chaves privadas ou tokens no frontend. Mudanças nas variáveis exigem novo build e deploy.

No backend, autorize a origem exata da interface, por exemplo `https://pistis-frontend.netlify.app`. Deploy previews têm origens próprias e precisam ser autorizados separadamente. A configuração de CORS pertence ao backend.

[⬆ Voltar ao topo](#topo)

---

# ▶ Como Executar

## Publicar no Netlify

1. Importe o repositório `brunolima2696/pistis-frontend` e selecione a branch de publicação.
2. Mantenha a base na raiz do repositório. O `netlify.toml` define o build e a pasta publicada.
3. Cadastre as cinco URLs de API nas variáveis de ambiente do build.
4. Execute o deploy e acesse `https://<site>.netlify.app/poc-pistis/`.

Configuração versionada:

```toml
[build]
  command = "python -m pip install -r frontend/requirements.txt && python -m frontend.build"
  publish = "frontend/dist"

[build.environment]
  PYTHON_VERSION = "3.13"
```

O build gera as páginas, copia os assets e os diagramas e grava as URLs públicas em `static/config.js`. Também gera os cabeçalhos de segurança e o redirecionamento da raiz para `/poc-pistis/`. Não inicia APIs ou nós XRPL.

## Atualizar a publicação

Com a integração Git habilitada, pushes na branch de publicação disparam novos deploys. Para aplicar mudanças somente nas variáveis de ambiente, solicite um novo deploy com build no painel do Netlify. Compartilhe a URL `https://<site>.netlify.app/poc-pistis/` com os usuários.

Uma atualização apenas do frontend não exige recriar os nós ou apagar o estado do backend.

## Acesso às APIs

O navegador utiliza `GET /poc-pistis/api/context?role=<papel>` para obter o contexto e `POST /poc-pistis/api/<papel>/<operacao>` para executar operações. O frontend não recebe URL JSON-RPC.

Erros de contexto ou operação devem ser conferidos nas URLs configuradas, no HTTPS e no CORS do serviço correspondente. A rota `/poc-pistis/health` indica apenas que a API responde, não a saúde da rede XRPL.

[⬆ Voltar ao topo](#topo)

---

# 🖥 Interface

A página inicial permite escolher o papel. Todas as áreas oferecem **Atualizar contexto** para recarregar IDs e regras. Ao abrir **Logs**, os registros de operações do backend são carregados para o papel atual. Na aba **DID**, cada botão abre uma janela com os campos específicos; use **Confirmar** para executar ou **Fechar** para sair sem executar.

| Página | Função |
|---|---|
| **Visão geral** | Acesso às áreas dos cinco papéis. |
| **Visão do Fluxo** | Exibe os quatro diagramas do fluxo pela interface. |
| **Documentação** | Exibe o README do projeto. |

## DID e Identidade

**Publicar DID** gera o documento DID a partir da conta do papel (ou valida um JSON enviado) e o grava inteiro no ledger (`DIDSet`, campo `DIDDocument`, até 1024 bytes com o `PistisLending`; 256 no protocolo original). **Consultar DID** lê o objeto e o documento no ledger; **Baixar DID** salva uma cópia no armazenamento do serviço e oferece download pelo navegador. **Consultar e baixar DID e metodologia do Emissor** baixa o catálogo do endereço do serviço de metodologia e confere o hash.

O documento gerado usa `@context` `["https://www.w3.org/ns/did/v1", "https://w3id.org/security/multikey/v1"]` e um `verificationMethod` `#key-1` do tipo `Multikey`, com `publicKeyMultibase` = `z` + base58btc(`0xed01` + chave pública Ed25519 da conta), referenciado em `authentication` e `assertionMethod`. Depositante e Tomador têm também `#key-x25519` (prefixo `0xec01`) em `keyAgreement`; o Emissor, os `service` de metodologia e de lista de status (`#status-list`, após **Publicar lista de status**); o Verificador, o `service` `#politica`, que aponta para a política publicada na aba **Política** do Verificador. Na resolução, a aplicação confere que `#key-1` deriva o endereço da conta do DID.

## Originador

Rota: `/poc-pistis/loan-broker`.

| Tela | Operações |
|---|---|
| **DID** | Publicar e registrar seu DID; consultar e baixar DIDs e a metodologia do Emissor. |
| **Política** | Adicionar/remover emissores on-chain (o Verificador), editar os tipos de Depositantes e Tomadores e salvar o `rules.json` da aplicação. |
| **Domínios** | Criar o domínio do Depositante ou do Tomador, escolhendo na janela de seleção de 1 a 10 pares emissor/tipo do catálogo; o emissor dos pares é o Verificador. |
| **Vault** | Criar o Vault privado com `DomainID`, `BorrowerDomainID` e limite em XRP. |
| **LoanBroker** | Registrar o LoanBroker associado ao Vault e definir seu limite total de crédito. |
| **Cobertura** | Depositar ou retirar cobertura de primeiras perdas. |
| **Verificação do Tomador** | **Gerar desafio** para o Tomador; em **Verificações recebidas**, listar as VPs recebidas e verificar a selecionada. |
| **Originação** | Criar e assinar uma proposta; consultar propostas recebidas/enviadas, aceitar uma recebida ou descartar uma enviada. |
| **Consulta** | Consultar os objetos Vault e Domain no ledger. |
| **Exclusão** | Excluir LoanBroker, Vault ou domínio selecionado. |
| **Logs** | Carregar os registros das operações deste papel na interface. |

Em **Criar Proposta**, informe os IDs, a contraparte, o valor, as parcelas, o intervalo em `DD:HH:MM` (dias, horas e minutos) e os juros. O intervalo é convertido automaticamente para segundos. O primeiro clique abre o formulário; **Preparar e assinar proposta** assina e entrega a proposta ao serviço da contraparte, fora do ledger. Em **Consultar Propostas**, a contraparte revisa os termos e aceita, adicionando sua assinatura e submetendo `LoanSet`.

Cada conta pode iniciar uma proposta pendente por vez. Não execute outras transações dessa conta, inclusive por scripts, até o aceite ou descarte: a assinatura depende de sua sequência.

Salvar `rules.json` altera o catálogo do Originador no backend, não as regras dos domínios já criados.

A verificação da VP exige, todas: prova `eddsa-jcs-2022` da VP pela chave de `authentication` do DID do Tomador; desafio emitido por este Originador, não usado e não expirado (é consumido); `domain` igual ao DID do Originador; prova da VC pela `assertionMethod` do DID do Emissor; `credentialSubject.id` igual ao `holder`; `validFrom ≤ agora ≤ validUntil`; status da VC na lista do Emissor; `Credential` aceita e não expirada no ledger, emitida por um Verificador aceito pelo domínio `BorrowerDomainID` do Vault, com o mesmo titular e `CredentialType`, cujo recibo de atestação atesta exatamente a VC apresentada. Ao assinar como Originador, criar ou aceitar proposta é recusado sem verificação válida recente do Tomador, ou se o principal exceder `recommendedLimit` ou o prazo (parcelas × intervalo) exceder `maxTermDays`. A verificação pode ser reutilizada por até 3.600 segundos por padrão; o backend reconfere o status e a atestação antes de assinar.

## Verificador

Rota: `/poc-pistis/verificador`.

| Tela | Operações |
|---|---|
| **DID** | Publicar e registrar o DID do Verificador, com o serviço `#politica`; consultar e baixar DIDs e a metodologia do Emissor. Avisa se o Verificador usa a mesma conta do Originador. |
| **Política** | Consultar e publicar a política do Verificador (pares Emissor/tipo atestados). |
| **Credenciais** | Em **Pedidos de atestação**, verificar a VP selecionada e criar a `Credential` (`CredentialCreate`); em **Credentials emitidas**, revogar a selecionada (`CredentialDelete`); **Sincronizar com o Emissor** apaga as `Credential` de VCs revogadas ou expiradas; revogação manual por conta e tipo. |
| **Logs** | Carregar os registros das operações deste papel na interface. |

A página chama a API do papel `verificador` (`PISTIS_VERIFICADOR_API_URL`). O Verificador deve ter conta própria (`VERIFICADOR_SEED`): com a conta do Originador, quem origina também atesta as credenciais, e o **Publicar DID** da página do Originador substitui o DID do Verificador por um documento sem `#politica`.

## Depositante

Rota: `/poc-pistis/depositante`.

| Tela | Operações |
|---|---|
| **DID** | Publicar e registrar seu DID; consultar e baixar DIDs e a metodologia do Emissor. |
| **Solicitar VC** | Selecionar o tipo e pedir a VC ao Emissor de Credenciais; opcionalmente anexar uma VP JSON. |
| **VCs recebidas** | Listar as VCs entregues pelo Emissor; **Solicitar atestação ao Verificador** apresenta a selecionada a ele, e **Baixar VC cifrada** recupera o envelope sem decifrá-lo. |
| **Credenciais Pendentes** | Listar as `Credential` criadas pelo Verificador para a conta, ainda não aceitas e não expiradas, com a URI do recibo de atestação; selecionar e aceitar uma delas. |
| **Verificar Credenciais** | Listar as `Credential` aceitas e não expiradas, com a URI do recibo de atestação. |
| **Depósito** | Informar `VaultID` e valor em XRP; submeter `VaultDeposit`. |
| **Saque** | Informar `VaultID` e valor em XRP; submeter `VaultWithdraw`. |
| **Consultar Vault** | Resolver as regras dos dois domínios associados ao Vault no ledger. |
| **Consultar carteira** | Consultar as políticas, os Emissores e metodologias e os empréstimos do Originador, com o par registrado e o recibo disponível na Credential atual. Requer `VaultID` e `LoanBrokerID`, informados ou preenchidos pelo contexto. |
| **Logs** | Carregar os registros das operações deste papel na interface. |

A VP ao Emissor é opcional e serve só de evidência para a avaliação dele. A emissão da VC, a atestação pelo Verificador e o aceite da `Credential` no ledger são operações separadas.

A consulta de carteira não reconstitui a atestação histórica do empréstimo: após excluir uma Credential, seu recibo não é recuperado por essa consulta; após substituí-la, o recibo atual pode corresponder a uma VC posterior à originação.

## Tomador

Rota: `/poc-pistis/tomador`.

| Tela | Operações |
|---|---|
| **DID** | Publicar e registrar seu DID; consultar e baixar DIDs e a metodologia do Emissor. |
| **Solicitar VC** | Selecionar o tipo e pedir a VC ao Emissor de Credenciais; opcionalmente anexar uma VP JSON. |
| **VCs recebidas** | Listar as VCs entregues pelo Emissor; **Solicitar atestação ao Verificador** apresenta a selecionada a ele, e **Baixar VC cifrada** recupera o envelope sem decifrá-lo. |
| **Credenciais Pendentes** | Listar as `Credential` criadas pelo Verificador para a conta, ainda não aceitas e não expiradas, com a URI do recibo de atestação; selecionar e aceitar uma delas. |
| **Verificar Credenciais** | Listar as `Credential` aceitas e não expiradas, com a URI do recibo de atestação. |
| **Apresentar Credencial** | Decifrar a VC recebida do Emissor (`vc_id`; vazio = a mais recente) com a chave X25519, montar a VP com o desafio do Originador (`domain` = DID do Originador), assiná-la e entregá-la. O Originador confere a `Credential` do Verificador que atesta essa VC. |
| **Originação** | Criar proposta para o Originador ou consultar e aceitar uma proposta recebida; descartar uma proposta enviada. |
| **Pagamento** | Informar `LoanID` e valor em XRP; submeter `LoanPay`. |
| **Consultar Empréstimo** | Consultar o Loan, seus campos de credenciamento e o estado após pagamento. |
| **Consultar Vault** | Consultar as regras de credenciamento associadas ao Vault. |
| **Encerramento** | Excluir o objeto Loan quitado com `LoanDelete`. |
| **Logs** | Carregar os registros das operações deste papel na interface. |

A VP opcional ao Emissor contém evidências para a avaliação. A apresentação ao Verificador permite obter a Credential no ledger; a apresentação em **Apresentar Credencial** destina-se ao Originador e antecede sua decisão sobre os termos do empréstimo. As VPs são preparadas e entregues pelos serviços do backend.

Em **Criar Proposta**, informe os IDs, a contraparte, o valor, as parcelas, o intervalo em `DD:HH:MM` (dias, horas e minutos) e os juros. O intervalo é convertido automaticamente para segundos. O primeiro clique abre o formulário; **Preparar e assinar proposta** assina e entrega a proposta ao serviço da contraparte, fora do ledger. Em **Consultar Propostas**, a contraparte revisa os termos e aceita, adicionando sua assinatura e submetendo `LoanSet`.

Cada conta pode iniciar uma proposta pendente por vez. Não execute outras transações dessa conta, inclusive por scripts, até o aceite ou descarte: a assinatura depende de sua sequência.

## Emissor de Credenciais

Rota: `/poc-pistis/emissor-de-credenciais`.

| Tela | Operações |
|---|---|
| **DID** | Publicar a metodologia, a lista de status e o DID (no ledger), consultar e baixar DIDs. |
| **Verificar Pedidos** | Listar pedidos pendentes destinados à conta do Emissor; selecionar um, consultar a VP ao lado, usar **Baixar VP** ou usar o pedido na emissão. |
| **Emitir VC** | Conferir o pedido selecionado, informar a expiração e, para Tomador, a avaliação fictícia (limite recomendado em XRP, prazo máximo, data); emitir a VC e entregá-la ao titular, sem transação no ledger. |
| **Revogar VC** | Selecionar uma VC emitida, ou informar papel, conta e tipo, e revogá-la na lista de status (o DID do Emissor é republicado). A `Credential` correspondente é apagada pelo Verificador ao sincronizar. |
| **Consulta** | Filtrar por Depositante ou Tomador e listar as VCs emitidas com situação (ativa, revogada, expirada), validade e índice na lista de status; revogar a selecionada. |
| **Logs** | Carregar os registros das operações deste papel na interface. |


**Publicar metodologia** publica o catálogo e as regras de cada tipo, e **Publicar lista de status** publica a lista de revogação do Emissor. Faça os dois antes de **Publicar DID**: o DID gerado referencia a metodologia e a lista salvas no estado, e a emissão exige a lista (num JSON enviado, os placeholders `URL_METODOLOGIA` e `URL_LISTA_DE_STATUS` são substituídos). O catálogo e as regras padrão pertencem ao backend; não é necessário navegar até esses arquivos para publicá-los pela interface. Ao republicar a metodologia, publique o DID novamente para atualizar sua referência. A publicação da lista de status atualiza automaticamente um DID já existente.

**Baixar VP** salva a VP opcional do pedido no armazenamento do serviço do Emissor e oferece download pelo navegador. Ela permanece privada do Emissor, não é publicada nem enviada ao Originador e não passa pela verificação criptográfica usada na atestação.

Ao emitir, a aplicação gera a VC de resultado: `PistisCreditEligibilityCredential` para o Tomador (`credentialSubject` com `id`, `credentialType`, `riskClass`, `recommendedLimit` em XRP, `maxTermDays` e `assessmentDate`, mais `relatedResource` com o endereço e o hash das regras do tipo) ou `PistisDepositorCredential` para o Depositante (só `credentialType`); `validUntil` será a `Expiration` da `Credential` criada pelo Verificador. A VC é assinada com Data Integrity `eddsa-jcs-2022` (JCS, RFC 8785; SHA-256; Ed25519; `proofValue` em multibase base58btc), pela `assertionMethod` `#key-1` do Emissor, e cifrada com sealed box da libsodium (X25519-XSalsa20-Poly1305) para a chave `keyAgreement` do titular. O envelope `{"type": "PistisEncryptedVC", "version": 3, ...}` não é publicado: vai direto para o registro de VCs recebidas do titular. A `URI` da `Credential` aponta para o recibo de atestação do Verificador, não para a VC. As assinaturas e a cifragem são executadas pelo backend, não pelo navegador.

O pedido de credencial circula entre os serviços e a emissão não cria objeto no ledger: o titular apresenta a VC ao Verificador, que cria a `Credential`, e depois a aceita. A expiração é escolhida por data e hora no fuso local do navegador e convertida automaticamente; vazia, vale a validade do tipo na metodologia.

[⬆ Voltar ao topo](#topo)

---


# 🧪 Exemplos de Uso

## Fluxo pela interface

A página **Visão do Fluxo** apresenta as quatro etapas. Cada diagrama pode ser aberto em uma janela dedicada:

1. [Configuração de Identidade](docs/diagrams/configuracao-identidade.mermaid).
2. [Configuração do Lending Protocol](docs/diagrams/configuracao-lending-protocol.mermaid).
3. [Autorização e Consulta do Depositante](docs/diagrams/autorizacao-consulta-depositante.mermaid).
4. [Autorização do Tomador e Ciclo do Empréstimo](docs/diagrams/autorizacao-tomador-ciclo-emprestimo.mermaid).

## Roteiro de execução

O roteiro detalhado pelas telas e botões está documentado na seção **Como Executar** do repositório [xrpl-tcc](https://github.com/brunolima2696/xrpl-tcc#-como-executar). Ele inclui configuração de identidade, configuração do protocolo, autorização do Depositante e autorização do Tomador com originação, pagamento e encerramento do empréstimo.

A preparação dos serviços, o financiamento das contas, a persistência e a administração da rede pertencem ao backend.

[⬆ Voltar ao topo](#topo)

---

# 📄 Código-fonte

- [Interface Pistis / pistis-frontend](https://github.com/brunolima2696/pistis-frontend)
- [Backend Pistis / xrpl-tcc](https://github.com/brunolima2696/xrpl-tcc)
- [Fork do rippled / xrpl-module](https://github.com/brunolima2696/xrpl-module)

[⬆ Voltar ao topo](#topo)
