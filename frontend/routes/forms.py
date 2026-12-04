"""Declarative forms: stable parameter names, independent of visible labels."""


def field(name, label, value="", source="", readonly=False, options=None, input_type="text", placeholder="", hint=""):
    return {"name": name, "label": label, "value": value, "source": source,
            "readonly": readonly, "options": options, "input_type": input_type, "placeholder": placeholder, "hint": hint}


def step(title, description, fields, *buttons, widget="", role="", notice=""):
    """role: API role of the form (default: the page's); notice: data-notice slot filled by app.js."""
    return {"title": title, "description": description, "fields": fields, "buttons": buttons, "widget": widget,
            "role": role, "notice": notice}


def id_field(key, label):
    return field(key, label, source="state." + key)


def credential_fields():
    return [field("issuer", "Emissor de Credenciais", source="issuer"),
            field("credential_type", "CredentialType", source="credential_type")]


def subject_fields():
    return [field("subject_role", "Papel do titular", options=[("depositante", "Depositante"), ("tomador", "Tomador")]),
            field("subject_address", "Conta do titular", source="subject_address"),
            field("credential_type", "CredentialType", hint="Vazio = qualquer tipo.")]


def credential_steps():
    return [
        step("Solicitar VC", "Solicite ao Emissor de Credenciais uma VC do tipo aceito pela política. A VC é entregue a você, fora do ledger; a Credential no ledger é criada depois pelo Loan Broker (Verificador).",
             [*credential_fields(), field("vp_document", "VP do titular (JSON, opcional)", input_type="file",
                   hint="Evidências para a avaliação do Emissor. Não é exigida para a emissão.")],
             ("request_credential", "Solicitar VC"), widget="credential-request"),
        step("VCs recebidas", "Consulte as VCs entregues pelo Emissor. Apresente a VC selecionada ao Loan Broker (Verificador) para que ele a verifique e crie a Credential no ledger, ou baixe o envelope cifrado.", [],
             ("list_vcs", "Consultar VCs recebidas")),
        step("Credenciais Pendentes", "Consulte as Credentials criadas pelo Loan Broker (Verificador) para sua conta e aceite a selecionada. A URI aponta para o recibo de atestação da VC.", [],
             ("pending_credentials", "Consultar credenciais pendentes")),
        step("Verificar Credenciais", "Liste suas Credentials aceitas e não expiradas no ledger, com a URI do recibo de atestação.", [],
             ("active_credentials", "Verificar credenciais")),
    ]


def did_dialogs(role, buttons):
    """Dialog specs (title, description, fields) of the DID operations in buttons, for the API role."""
    downloads = f"data/{role.replace('-', '_')}/download/"
    fields = {
        "upload_did": [field("did_document", "Documento DID (JSON, opcional)", input_type="file",
                             hint="Vazio = gerar a partir da conta Ed25519 deste papel.")],
        "did_set": [field("uri", "URI · ipfs://<CID>", source="did_uri"),
                    field("data", "Data (opcional, texto UTF-8)"),
                    field("did_document_text", "DIDDocument (opcional, conteúdo UTF-8)",
                          hint="Prefira manter o documento completo no IPFS e registrar apenas a URI.")],
        "consult_did": [field("account", "Conta para consulta (vazio = conta deste papel)")],
        "download_did": [field("account", "Conta para download (vazio = conta deste papel)")],
        "upload_methodology": [field("methodology_document", "Catálogo de metodologia (JSON; vazio = catálogo do projeto)", input_type="file")],
        "publish_status_list": [],
        "consult_issuer": [field("issuer", "Emissor para consultar DID e metodologia", source="issuer")],
    }
    descriptions = {
        "upload_did": "Gera o documento DID (Multikey Ed25519 da conta; X25519 em keyAgreement para titulares; metodologia e lista de status para o Emissor), ou valida o JSON enviado, e o publica no IPFS. O registro no ledger é feito separadamente por XRPL DIDSet.",
        "did_set": "Registra ou atualiza o DID desta conta no XRPL. Prefira informar a URI ipfs://<CID> do documento publicado.",
        "consult_did": "Consulta o DID da conta no ledger e exibe o documento referenciado no IPFS, sem alterar seu registro.",
        "download_did": f"Recupera o documento DID do IPFS e salva uma cópia em {downloads}",
        "upload_methodology": "Publica no IPFS as regras de emissão de cada tipo e o catálogo que aponta para elas, e retorna o CID do catálogo, para referência no documento DID.",
        "publish_status_list": "Publica no IPFS a lista de status (W3C Bitstring Status List) assinada pelo Emissor, onde as VCs emitidas são revogadas. Se o Emissor já tem DID no ledger, o documento é republicado com o serviço #status-list apontando para a nova lista e registrado por DIDSet automaticamente; se ainda não tem, faça depois Upload DID e XRPL DIDSet. Necessário antes da primeira emissão.",
        "consult_issuer": f"Consulta o DID do Emissor e o catálogo de metodologias referenciado no IPFS. Salva os arquivos em {downloads}",
    }
    if role == "verificador":
        descriptions.update(
            upload_did="Gera o documento DID da conta do Verificador (Multikey Ed25519, que assina os recibos de atestação) com o serviço #politica, que aponta para a política publicada, e o publica no IPFS. Publique a política antes. O registro no ledger é feito por XRPL DIDSet do Verificador.",
            did_set="Registra ou atualiza o DID da conta do Verificador no XRPL. Prefira informar a URI ipfs://<CID> do documento publicado por Upload DID do Verificador.",
            consult_did="Consulta o DID no ledger (vazio = conta do Verificador) e exibe o documento referenciado no IPFS, sem alterar seu registro.")
    return {name: {"title": label, "description": descriptions[name], "fields": fields[name]} for name, label in buttons}


def did_step(role):
    buttons = [("upload_did", "Upload DID"), ("did_set", "XRPL DIDSet"),
               ("consult_did", "Consultar DID"), ("download_did", "Baixar DID")]
    if role == "emissor-de-credenciais":
        buttons += [("upload_methodology", "Publicar metodologia"), ("publish_status_list", "Publicar lista de status")]
    else:
        buttons.append(("consult_issuer", "Consultar e baixar DID e metodologia do Emissor"))
    result = step("DID", "Escolha uma operação para preencher os campos e confirmar sua execução.", [],
                  *buttons, widget="did", notice="verifier" if role == "loan-broker" else "")
    result["dialogs"] = did_dialogs(role, buttons)
    return result


def verifier_step():
    """Loan Broker acting as the network's Verifier: its policy and its DID (with the #politica service)."""
    dids = [("upload_did", "Upload DID do Verificador"), ("did_set", "XRPL DIDSet do Verificador"),
            ("consult_did", "Consultar DID do Verificador")]
    result = step("Verificador", "O Loan Broker atua como Verificador: confere as VCs apresentadas e cria as Credentials no ledger. A política lista os pares Emissor de Credenciais/CredentialType que ele atesta. Publique a política e, em seguida, o DID do Verificador (Upload DID e XRPL DIDSet), que deve conter o serviço #politica.", [],
                  ("consult_policy", "Consultar política"), ("publish_policy", "Publicar política"), *dids,
                  role="verificador", notice="verifier")
    result["dialogs"] = did_dialogs("verificador", dids)
    return result


def credentials_step():
    """Create and revoke the XLS-70 Credentials as Verifier; the VC itself is revoked by the Issuer."""
    return step("Credenciais", "Verifique as VCs apresentadas pelos titulares e crie a Credential no ledger, ou revogue Credentials emitidas. A VC é revogada pelo Emissor; Sincronizar com o Emissor apaga as Credentials de VCs revogadas ou expiradas. Para revogar sem selecionar, informe a conta e o tipo.", [
        field("subject_address", "Conta do titular (revogação manual)"),
        field("credential_type", "CredentialType (revogação manual)"),
    ], ("list_presentations", "Pedidos de atestação"), ("list_attestations", "Credentials emitidas"),
        ("sync_attestations", "Sincronizar com o Emissor"), ("revoke_attestation", "Revogar Credential"),
        role="verificador", notice="verifier")


def origination_step(role):
    other = field("tomador_address", "Tomador", source="tomador_address") if role == "loan_broker" else field("broker_address", "Loan Broker", source="broker_address")
    return step("Originação", "Consulte propostas recebidas ou crie uma proposta para a contraparte.", [
        id_field("loan_broker_id", "LoanBrokerID"), other,
        field("principal", "Valor do empréstimo (XRP)", "100"), field("payment_total", "Número de parcelas", "1"),
        field("payment_interval", "Intervalo entre parcelas (DIAS:HORAS:MINUTOS)", "01:00:00", placeholder="DD:HH:MM",
              hint="Define o vencimento se o número de parcelas for 1"),
        field("interest_rate", "Juros (%)", "0"),
    ], ("list_proposals", "Consultar Propostas"), ("prepare_loan", "Criar Proposta"), widget="origination")
