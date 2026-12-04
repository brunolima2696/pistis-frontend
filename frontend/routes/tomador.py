from .forms import credential_steps, field, id_field, origination_step, step

PAGE = {
    "title": "Tomador",
    "description": "Solicite VCs ao Emissor, obtenha a Credential do Verificador, origine empréstimos e acompanhe o pagamento.",
    "template": "tomador/index.html", "account": "Tomador",
    "steps": [
        *credential_steps(),
        step("Apresentar Credencial", "Decifra a VC recebida do Emissor, assina uma VP com o desafio do Loan Broker e a entrega a ele. Na verificação, o Loan Broker confere também a Credential do Verificador cujo recibo atesta essa VC.", [
            field("vc_id", "VC (urn:uuid; vazio = última VC recebida)"),
            field("challenge", "Desafio (vazio = último desafio aberto do Loan Broker)"),
            field("domain", "Domain (vazio = DID do Loan Broker)"),
        ], ("present_credential", "Apresentar credencial")),
        origination_step("tomador"),
        step("Pagamento", "Selecione o empréstimo e informe o valor do pagamento.", [
            id_field("loan_id", "LoanID"), field("amount", "Valor do pagamento (XRP)", "100"),
        ], ("pay_loan", "Pagar empréstimo")),
        step("Consultar Empréstimo", "Consulte o empréstimo antes e depois do pagamento.", [
            id_field("loan_id", "LoanID"),
        ], ("consult_loan", "Consultar empréstimo")),
        step("Consultar Vault", "Consulte as regras de credenciamento efetivamente associadas ao Vault.", [
            id_field("vault_id", "VaultID"),
        ], ("consult_vault", "Consultar Vault")),
        step("Encerramento", "Exclua o objeto Loan após sua quitação.", [
            id_field("loan_id", "LoanID"),
        ], ("delete_loan", "Encerrar empréstimo")),
    ],
}
