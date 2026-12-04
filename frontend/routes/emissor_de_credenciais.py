from .forms import field, step, subject_fields

PAGE = {
    "title": "Emissor de Credenciais",
    "description": "Avalie os pedidos, emita VCs para os titulares e revogue-as na lista de status. A Credential no ledger é criada pelo Loan Broker (Verificador).",
    "template": "emissor_de_credenciais/index.html", "account": "Emissor",
    "steps": [
        step("Verificar Pedidos", "Selecione um pedido pendente dirigido à sua conta.", [],
             ("list_requests", "Verificar pedidos")),
        step("Emitir VC", "Selecione o pedido e confira os dados do solicitante. A classe de risco é a do CredentialType, e os tetos vêm da metodologia publicada. A VC assinada e cifrada é entregue ao titular, sem transação no ledger; a Credential é criada pelo Loan Broker (Verificador) depois de verificar a VC. Publique a lista de status (aba DID) antes da primeira emissão.", [
            field("request_id", "Pedido selecionado", readonly=True),
            field("request_subject", "Solicitante", readonly=True),
            field("request_role", "Papel do solicitante", readonly=True),
            field("request_type", "CredentialType solicitado", readonly=True),
            field("expiration", "Data e hora de expiração (fuso local)", input_type="datetime-local",
                  hint="Vazio = validade do tipo na metodologia (A: 90 dias, B: 60, C: 30, Depositante: 180); não pode excedê-la."),
            field("recommended_limit", "Limite recomendado (XRP, Tomador)",
                  hint="Vazio = teto da classe (A: 1.000, B: 500, C: 100 XRP); não pode excedê-lo."),
            field("max_term_days", "Prazo máximo (dias, Tomador)",
                  hint="Vazio = teto da classe (A: 360, B: 180, C: 90 dias); não pode excedê-lo."),
            field("assessment_date", "Data da avaliação (Tomador; vazio = hoje)", input_type="date"),
        ], ("list_requests", "Selecionar pedido"), ("issue_credential", "Emitir VC")),
        step("Revogar VC", "Selecione uma VC emitida ou informe o papel, a conta (preenchida com a do titular configurado) e, se quiser, o tipo (vazio = qualquer) para revogar a última VC ativa correspondente. A revogação liga o bit da VC na lista de status e republica a lista e o DID do Emissor; a Credential no ledger é apagada pelo Loan Broker (Verificador) ao sincronizar.",
             subject_fields(), ("consult_credentials", "Selecionar VC emitida"), ("revoke_credential", "Revogar VC")),
        step("Consulta", "Filtre as VCs emitidas por papel do titular e confira situação, validade, URI e índice na lista de status.", [
            field("subject_role", "Papel do titular", options=[("depositante", "Depositante"), ("tomador", "Tomador")]),
        ], ("consult_credentials", "Consultar VCs emitidas")),
    ],
}
