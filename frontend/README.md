# Interface Pistis

HTML, CSS, JavaScript e definições das telas ficam nesta pasta. O build gera um site estático em `frontend/dist/`, sem importar a aplicação, acessar XRPL/IPFS ou copiar seeds, estado e arquivos de `data/`.

## Configuração

Copie `frontend/.env.example` para `frontend/.env`. Configure `PISTIS_API_URL` com a origem HTTPS de uma API única ou gateway, sem `/poc-pistis/api`. Se houver uma API por papel, configure as quatro variáveis `PISTIS_*_API_URL`; elas prevalecem sobre a URL comum.

Essas URLs são públicas e incluídas no JavaScript durante o build. Não coloque seeds, chaves ou tokens nesse arquivo. O frontend não recebe endereços RPC nem a API administrativa do IPFS. Mudar uma variável exige novo build/deploy.

## Netlify

1. Importe o repositório, mantendo a base na raiz. O `netlify.toml` define o build e publica somente `frontend/dist/`.
2. Cadastre `PISTIS_API_URL` ou as quatro URLs por papel nas variáveis de ambiente do Netlify, disponíveis no build. Para os quatro serviços existentes, use uma origem por papel (por exemplo, `https://broker-api.example.com` e `https://tomador-api.example.com`); uma URL única exige gateway que encaminhe também `/context?role=...` ao serviço correspondente.
3. Execute o deploy. A interface fica em `/poc-pistis/`.
4. Configure cada API para aceitar o domínio da interface, conforme abaixo. Para previews, autorize a origem exata; não use curingas.

Nenhum serviço Python, nó XRPL ou Kubo é iniciado pelo build do frontend.

## API externa

Mantenha o backend Python em servidor/container próprio. Em cada serviço por papel:

```dotenv
PISTIS_API_ONLY=1
PISTIS_BIND=0.0.0.0
PISTIS_ALLOWED_HOSTS=api.example.com
PISTIS_ALLOWED_ORIGINS=https://pistis.example.com
```

Use um proxy reverso HTTPS que encaminhe para a porta da API e preserve o `Host` configurado. A API aceita preflight CORS somente das origens declaradas. `GET /poc-pistis/api/health` verifica o processo HTTP, não a saúde dos nós. A porta de peers continua privada.

RPC (`PISTIS_JSON_RPC_URL`), IPFS (`IPFS_API`), chaves, comunicação entre papéis e volumes continuam configurados exclusivamente no backend. Preserve um serviço por papel no modo distribuído. Se os serviços estiverem em redes distintas, configure conectividade privada e os endereços de peers correspondentes.

**Antes de exposição pública:** restrinja o acesso com autenticação/autorização no gateway ou no backend. CORS, a seleção de papel e `X-Pistis-Request` não autenticam usuários. Esta reorganização não implementa autenticação. Não publique as portas administrativas do XRPL/IPFS ou a API de peers.

## Conferência local

Na raiz do repositório:

```bash
python -m pip install -r frontend/requirements.txt
# Em frontend/.env, use PISTIS_API_URL=http://127.0.0.1:8080 para teste local.
python -m frontend.build
python -m http.server 8085 --directory frontend/dist
```

Na API local, configure `PISTIS_ALLOWED_ORIGINS=http://127.0.0.1:8085`. Abra `http://127.0.0.1:8085/poc-pistis/`; a API deve estar em execução separadamente. Para desenvolvimento integrado, `python -m src.pistis.web.app` continua servindo as mesmas telas, sem exigir build estático. Os arquivos de apresentação são reutilizados de `frontend/`.
