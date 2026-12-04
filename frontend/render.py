"""Render public HTML without loading backend settings, keys or operations."""

from html import escape
from pathlib import Path
from string import Template

from .routes import PAGES
from .routes.documentation import render_readme
from .routes.flow import DIAGRAMS
from .routes.forms import did_step, step

WEB_DIR = Path(__file__).resolve().parent
DIAGRAMS_DIR = WEB_DIR.parent / "docs" / "diagrams"
PREFIX = "/poc-pistis"
NAVIGATION = [
    ("", "Visão geral"),
    ("loan-broker", "Loan Broker"),
    ("depositante", "Depositante"),
    ("tomador", "Tomador"),
    ("emissor-de-credenciais", "Emissor de Credenciais"),
    ("documentation", "Documentação"),
]
# The Verifier has no page of its own: the Loan Broker page acts as the network's Verifier. The
# service-role keys are only read by visible(slug, role), for a per-service render that build.py does not do today.
ROLE_SLUGS = {"loan_broker": "loan-broker", "depositante": "depositante", "tomador": "tomador",
              "emissor_de_credenciais": "emissor-de-credenciais", "verificador": "loan-broker"}


def visible(slug, role=None):
    """In service mode the interface shows only this service's role, plus overview and documentation."""
    return not role or slug in ("", "flow", "documentation", ROLE_SLUGS[role])


def template(name, **values):
    return Template((WEB_DIR / "templates" / name).read_text(encoding="utf-8")).substitute(values)


def render_fields(fields, index, widget=""):
    inputs = []
    for field_index, spec in enumerate(fields):
        label, value = spec["label"], spec["value"]
        field_id = f"field-{index}-{field_index}"
        attrs = (f'id="{field_id}" name="{escape(spec["name"], quote=True)}" '
                 f'data-source="{escape(spec["source"], quote=True)}"')
        hint = spec.get("hint", "")
        if hint:
            attrs += f' aria-describedby="{field_id}-hint"'
        request_select = widget == "credential-request" and spec["name"] in ("issuer", "credential_type")
        issuer_picker = widget == "issuer-picker" and spec["name"] == "issuer"
        if spec["name"] in ("issuer", "credential_type") and not request_select and not issuer_picker:
            attrs += f' list="{field_id}-options"'
        if spec["readonly"]:
            attrs += " readonly"
        if request_select:
            control = f'<select {attrs} required><option value="">Carregando opções…</option></select>'
        elif spec["options"]:
            control = f'<select {attrs}>' + "".join(
                f'<option value="{escape(key, quote=True)}">{escape(option)}</option>' for key, option in spec["options"]
            ) + '</select>'
        else:
            input_type = escape(spec.get("input_type", "text"), quote=True)
            if input_type == "file":
                attrs += ' accept="application/json,.json"'
            if input_type == "number":
                attrs += ' min="0" step="1"'
            if spec.get("placeholder"):
                attrs += f' placeholder="{escape(spec["placeholder"], quote=True)}"'
            control = f'<input type="{input_type}" {attrs} value="{escape(value, quote=True)}" autocomplete="off">'
        if issuer_picker:
            control = ('<select data-issuer-suggestions aria-label="Selecionar emissor sugerido">'
                       '<option value="">Selecionar emissor sugerido…</option></select>' + control
                       + '<small class="field-hint">Selecione uma sugestão acima ou digite o endereço no campo.</small>')
        if spec["name"] in ("issuer", "credential_type") and not request_select and not issuer_picker:
            control += f'<datalist id="{field_id}-options"></datalist>'
        hint_html = f'<small class="field-hint" id="{field_id}-hint">{escape(hint)}</small>' if hint else ''
        inputs.append(f'<label for="{field_id}">{escape(label)}{hint_html}{control}</label>')
    return inputs


def render_page(slug, role=None):
    page = PAGES[slug]
    navigation = "".join(
        f'<a href="{PREFIX}/{path}"' + (' aria-current="page"' if path == slug else '')
        + f'>{label}</a>' for path, label in NAVIGATION if visible(path, role)
    )
    scripts = ""
    if slug == "flow":
        diagrams = []
        for index, (title, filename) in enumerate(DIAGRAMS, 1):
            source = (DIAGRAMS_DIR / filename).read_text(encoding="utf-8")
            diagrams.append(
                f'<section class="panel flow-part" aria-labelledby="flow-part-{index}" '
                'tabindex="0" aria-haspopup="dialog" aria-controls="flow-dialog" title="Abrir diagrama da etapa">'
                f'<span class="eyebrow">ETAPA / 0{index}</span>'
                f'<h2 id="flow-part-{index}">{escape(title)}</h2>'
                '<div class="flow-tools" aria-label="Zoom do diagrama">'
                '<button class="button" type="button" data-zoom="out" aria-label="Reduzir diagrama">−</button>'
                '<button class="button" type="button" data-zoom="reset" aria-label="Restaurar zoom">100%</button>'
                '<button class="button" type="button" data-zoom="in" aria-label="Ampliar diagrama">+</button>'
                '</div>'
                '<p class="flow-status" role="status">Carregando diagrama…</p>'
                '<div class="flow-viewport" tabindex="0" aria-label="Diagrama com rolagem">'
                f'<div class="flow-canvas"><pre class="mermaid">{escape(source)}</pre></div>'
                '</div></section>'
            )
        content = template(page["template"], diagrams="".join(diagrams))
        scripts = (f'<script src="{PREFIX}/static/vendor/mermaid.min.js" defer></script>'
                   f'<script src="{PREFIX}/static/flow.js" defer></script>')
    elif slug == "documentation":
        content = template(page["template"], readme=render_readme())
    elif not slug:
        cards = "".join(
            f'<a class="role-card" href="{PREFIX}/{path}">'
            f'<span class="role-number">PAPEL / 0{index}</span>'
            f'<h2>{escape(PAGES[path]["title"])}</h2>'
            f'<p>{escape(PAGES[path]["description"])}</p>'
            '<span class="enter">Explorar área &rarr;</span></a>'
            for index, (path, _) in enumerate((item for item in NAVIGATION if "steps" in PAGES[item[0]] and visible(item[0], role)), 1)
        )
        content = template(page["template"], cards=cards)
    else:
        tabs, forms = [], []
        steps = [did_step(slug), *page["steps"], step("Logs", "Registros das operações deste papel na interface.", [],
                 ("consult_logs", "Atualizar logs"), widget="logs")]
        for index, operation in enumerate(steps):
            title, description, fields = operation["title"], operation["description"], operation["fields"]
            tabs.append(
                f'<button type="button" role="tab" id="tab-{index}" '
                f'aria-controls="panel-{index}" aria-selected="{str(index == 0).lower()}" '
                f'tabindex="{0 if index == 0 else -1}">{escape(title)}</button>'
            )
            inputs = render_fields(fields, index, operation.get("widget", ""))
            widget = operation.get("widget", "")
            # A step may call another role's API (the Loan Broker acting as Verifier); DID dialogs of
            # that role are keyed "<role>:<operation>" so they do not clash with the page's own DID tab.
            api_role = operation.get("role") or slug
            dialogs = operation.get("dialogs", {})
            prefix = "" if api_role == slug else api_role + ":"
            notice = operation.get("notice", "")
            extra = '<div data-policy-editor></div>' if widget == "policy" else ''
            if widget == "logs":
                extra = '<pre data-log-content aria-live="polite">Selecione Atualizar logs.</pre>'
            forms.append(
                f'<section class="operation" role="tabpanel" id="panel-{index}" '
                f'aria-labelledby="tab-{index}"' + (' hidden' if index else '') + '>'
                f'<h3>{escape(title)}</h3><p>{escape(description)}</p>'
                + (f'<p class="notice" data-notice="{escape(notice, quote=True)}" role="status" hidden></p>' if notice else '')
                + f'<form data-role="{escape(api_role, quote=True)}" data-widget="{widget}">{extra}<div class="fields">'
                + ''.join(inputs) + '</div><div class="form-footer">'
                + ''.join(f'<button type="button" class="button primary" data-did-start="{escape(prefix + name, quote=True)}">{escape(label)}</button>'
                          if widget == "did" or name in dialogs else
                          f'<button type="submit" class="button primary" data-operation="{escape(name, quote=True)}">{escape(label)}</button>'
                          for name, label in operation["buttons"])
                + ('<button type="button" class="button" data-expand-logs>Expandir logs</button>'
                   if widget == "logs" else '')
                + '</div></form></section>'
            )
            for name, spec in dialogs.items():
                modal_fields = ''.join(render_fields(spec["fields"], "did-" + (prefix + name).replace(":", "-"),
                                                     "issuer-picker" if name == "consult_issuer" else ""))
                forms.append(
                    f'<template data-did-operation="{escape(prefix + name, quote=True)}" '
                    f'data-did-title="{escape(spec["title"], quote=True)}" '
                    f'data-did-description="{escape(spec["description"], quote=True)}">'
                    f'<form data-role="{escape(api_role, quote=True)}" data-did-modal>'
                    f'<div class="fields">{modal_fields}</div><div class="form-footer">'
                    f'<button type="submit" class="button primary" data-operation="{escape(name, quote=True)}">'
                    'Confirmar</button></div></form></template>'
                )
        role_content = template(
            "role.html", title=escape(page["title"]), description=escape(page["description"]),
            account=escape(page["account"]), tabs="".join(tabs), forms="".join(forms),
        )
        content = template(page["template"], role_content=role_content)
    return template("base.html", title=escape(page["title"]), navigation=navigation, content=content,
                    scripts=scripts, main_class="flow-main" if slug == "flow" else "")
