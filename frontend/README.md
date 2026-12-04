# Interface Pistis

HTML, CSS, JavaScript e definições das telas ficam nesta pasta. O build gera um site estático em `frontend/dist/`, sem importar a aplicação, acessar XRPL/IPFS ou copiar seeds, estado e arquivos de `data/`.

## Configuração

Copie `frontend/.env.example` para `frontend/.env`. Configure `PISTIS_API_URL` com a origem HTTPS de uma API única ou gateway, sem `/poc-pistis/api`. Se houver uma API por papel, configure as cinco variáveis `PISTIS_*_API_URL`; elas prevalecem sobre a URL comum. A do Verificador (`PISTIS_VERIFICADOR_API_URL`) é usada pelas abas **Verificador** e **Credenciais** da página do Loan Broker, que atua como Verificador da rede.

Essas URLs são públicas e incluídas no JavaScript durante o build. Não coloque seeds, chaves ou tokens nesse arquivo. O frontend não recebe endereços RPC nem a API administrativa do IPFS. Mudar uma variável exige novo build/deploy.

## Netlify

1. Importe o repositório, mantendo a base na raiz. O `netlify.toml` define o build e publica somente `frontend/dist/`.
2. Cadastre `PISTIS_API_URL` ou as cinco URLs por papel nas variáveis de ambiente do Netlify, disponíveis no build. Para os cinco serviços da vps, use uma origem por papel (tabela abaixo); uma URL única exige gateway que encaminhe também `/context?role=...` ao serviço correspondente.
3. Execute o deploy. A interface fica em `/poc-pistis/`.
4. Configure cada API para aceitar o domínio da interface, conforme abaixo. Para previews, autorize a origem exata; não use curingas.

Nenhum serviço Python, nó XRPL ou Kubo é iniciado pelo build do frontend.

## API externa

O backend fica no repositório [xrpl-tcc](https://github.com/brunolima2696/xrpl-tcc), um serviço por papel na vps (ver `deploy/services/README.md` de lá):

| Variável do Netlify | Valor |
|---|---|
| `PISTIS_LOAN_BROKER_API_URL` | `https://loan-broker.76-13-164-141.sslip.io` |
| `PISTIS_DEPOSITANTE_API_URL` | `https://depositante.76-13-164-141.sslip.io` |
| `PISTIS_TOMADOR_API_URL` | `https://tomador.76-13-164-141.sslip.io` |
| `PISTIS_EMISSOR_DE_CREDENCIAIS_API_URL` | `https://emissor-de-credenciais.76-13-164-141.sslip.io` |
| `PISTIS_VERIFICADOR_API_URL` | `https://verificador.76-13-164-141.sslip.io` |

O Emissor de Credenciais emite e revoga só a VC (lista de status). A `Credential` no ledger é criada e apagada pelo serviço do Verificador, operado na página do Loan Broker; no backend, `VERIFICADOR_ADDRESS` pode ser a mesma conta do Loan Broker. Um site do Netlify configurado só com as quatro URLs anteriores falha no build até receber `PISTIS_VERIFICADOR_API_URL`, e o serviço do Verificador também precisa da origem da interface em `PISTIS_CORS_ORIGINS`; sem isso, as abas Verificador e Credenciais falham no navegador.

No backend, `PISTIS_CORS_ORIGINS` lista as origens aceitas pelo navegador (hoje `https://pistis-frontend.netlify.app`); uma origem nova, como a de um deploy preview, precisa ser incluída lá. `GET /poc-pistis/health` verifica o processo HTTP, não a saúde dos nós.

A API da demo é aberta: o CORS impede que outro site a use pelo navegador, mas não autentica quem chama. Se o backend definir `PISTIS_API_TOKEN`, toda chamada passa a exigir `Authorization: Bearer <token>`, o que este frontend ainda não envia.

RPC, IPFS, chaves, comunicação entre papéis e volumes ficam exclusivamente no backend.

## Conferência local

Na raiz do repositório:

```bash
python -m pip install -r frontend/requirements.txt
# Em frontend/.env, use PISTIS_API_URL=http://127.0.0.1:8080 (a API de `make run` no xrpl-tcc).
python -m frontend.build
python -m http.server 8085 --directory frontend/dist
```

No `.env` do xrpl-tcc, configure `PISTIS_CORS_ORIGINS=http://127.0.0.1:8085` e rode `make run`. Abra `http://127.0.0.1:8085/poc-pistis/`. O backend não serve mais telas: a interface só existe por este build.
