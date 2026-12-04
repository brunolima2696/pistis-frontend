from .forms import credentials_step, policy_step

PAGE = {
    "title": "Verificador",
    "description": "Confira as VCs apresentadas pelos titulares, crie as Credentials no ledger e apague-as quando o Emissor revogar a VC.",
    "template": "verificador/index.html", "account": "Verificador",
    "steps": [
        policy_step(),
        credentials_step(),
    ],
}
