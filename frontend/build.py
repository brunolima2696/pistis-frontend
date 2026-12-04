"""Build public static pages; never import application settings or account keys."""

import json
import os
import shutil
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

from .render import DIAGRAMS_DIR, WEB_DIR, render_page
from .routes import PAGES

ROLE_VARIABLES = {
    "loan-broker": "PISTIS_LOAN_BROKER_API_URL",
    "depositante": "PISTIS_DEPOSITANTE_API_URL",
    "tomador": "PISTIS_TOMADOR_API_URL",
    "emissor-de-credenciais": "PISTIS_EMISSOR_DE_CREDENCIAIS_API_URL",
    # Forms of the Loan Broker page that act as the network's Verifier.
    "verificador": "PISTIS_VERIFICADOR_API_URL",
}


def public_url(value):
    value = value.strip().rstrip("/")
    if not value:
        return ""
    parsed = urlsplit(value)
    local = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if (not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment
            or parsed.path or (parsed.scheme != "https" and not (local and parsed.scheme == "http"))):
        raise ValueError("Use a origem HTTPS da API, sem caminho, credenciais ou parâmetros (HTTP apenas em localhost).")
    return value


def configuration(environ):
    default = public_url(environ.get("PISTIS_API_URL", ""))
    roles = {role: public_url(environ.get(variable, "")) for role, variable in ROLE_VARIABLES.items()}
    if not default and any(not value for value in roles.values()):
        raise ValueError("Configure PISTIS_API_URL ou as cinco URLs de API por papel.")
    return {"apiUrl": default, "roles": roles}


def headers(config):
    origins = sorted({value for value in [config["apiUrl"], *config["roles"].values()] if value})
    policy = ("default-src 'self'; connect-src 'self' " + " ".join(origins)
              + "; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'")
    result = "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n"
    # Exact paths avoid overlapping CSP headers (multiple policies are cumulative).
    for slug in PAGES:
        page_policy = policy
        if slug == "flow":
            page_policy += "; style-src 'self' 'unsafe-inline'"
        if slug == "documentation":
            page_policy += "; img-src 'self' https://img.shields.io"
        path = "/poc-pistis" + ("/" + slug if slug else "")
        for variant in (path, path + "/", path + "/index.html"):
            result += variant + "\n  Content-Security-Policy: " + page_policy + "\n"
    return result + "/poc-pistis/static/config.js\n  Cache-Control: no-store\n"


def build(output=None, environ=None):
    config = configuration(os.environ if environ is None else environ)
    output = Path(output) if output is not None else WEB_DIR / "dist"
    public = output / "poc-pistis"
    public.mkdir(parents=True, exist_ok=True)
    shutil.copytree(WEB_DIR / "static", public / "static", dirs_exist_ok=True)
    shutil.copytree(DIAGRAMS_DIR, public / "diagrams", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.pyc", "__pycache__"))
    (public / "static" / "config.js").write_text(
        "window.PISTIS_CONFIG = " + json.dumps(config, ensure_ascii=True) + ";\n", encoding="utf-8")
    for slug in PAGES:
        page = public / slug / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(render_page(slug), encoding="utf-8")
    (output / "index.html").write_text(
        '<!doctype html><html lang="pt-BR"><meta charset="utf-8">'
        '<meta http-equiv="refresh" content="0;url=/poc-pistis/">'
        '<title>Pistis</title><a href="/poc-pistis/">Abrir Pistis</a></html>', encoding="utf-8")
    (output / "_redirects").write_text("/ /poc-pistis/ 302\n", encoding="utf-8")
    (output / "_headers").write_text(headers(config), encoding="utf-8")
    return output


if __name__ == "__main__":
    # Only frontend/.env is read; the root .env belongs exclusively to the backend.
    load_dotenv(WEB_DIR / ".env")
    try:
        print(f"Frontend: {build()}")
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
