#!/usr/bin/env python3
"""
audit_headers.py — auditor PASSIVO de cabeçalhos de segurança.

Faz uma unica requisicao GET (sem corpo) por URL e verifica a presenca de
cabecalhos de defesa em profundidade. NAO executa exploits, fuzzing, forca
bruta, varredura de portas nem qualquer teste de intrusao. NAO salva o corpo
da resposta.

Use somente em ativos que voce possui ou para os quais tenha autorizacao
por escrito. Consulte docs/termo-autorizacao-escopo.md.

Uso:
    python audit_headers.py https://exemplo-autorizado.example
    python audit_headers.py --json https://exemplo-autorizado.example
    python audit_headers.py --timeout 5 --max-redirects 5 <url> [<url> ...]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Dict, List, Optional, Tuple

USER_AGENT = "audit_headers.py/1.0 (auditoria passiva autorizada)"

# (chave, severidade, descricao do que verificamos)
CHECKS = (
    ("content-security-policy", "Media", "CSP ativo (defesa contra XSS/injecao)"),
    ("strict-transport-security", "Media", "HSTS (forca HTTPS apos primeira resposta)"),
    ("x-content-type-options", "Baixa", "nosniff (evita MIME sniffing)"),
    ("frame-ancestors", "Baixa", "protecao contra framing/clickjacking"),
    ("referrer-policy", "Baixa", "controle de vazamento de Referer"),
    ("cache-control", "Baixa", "cache restritivo"),
)

HSTS_MIN_AGE = 31536000


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Impede o redirect automatico para que a cadeia possa ser registrada."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _get(url: str, timeout: float, max_redirects: int) -> Tuple[List[dict], Optional[str]]:
    """Retorna (cadeia de respostas, erro). Nao le o corpo da resposta."""
    opener = urllib.request.build_opener(_NoRedirect)
    chain: List[dict] = []
    current = url

    for _ in range(max_redirects + 1):
        parsed = urllib.parse.urlsplit(current)
        if parsed.scheme not in ("http", "https"):
            return chain, f"schema nao suportado: {parsed.scheme!r}"

        request = urllib.request.Request(current, method="GET", headers={"User-Agent": USER_AGENT})
        try:
            response = opener.open(request, timeout=timeout)
            status = response.status
            headers = {k.lower(): v for k, v in response.headers.items()}
            response.close()
        except urllib.error.HTTPError as exc:
            status = exc.code
            headers = {k.lower(): v for k, v in exc.headers.items()}
            exc.close()
        except Exception as exc:  # network, TLS, timeout
            return chain, f"{type(exc).__name__}: {exc}"

        chain.append({"url": current, "status": status, "headers": headers})

        if status not in (301, 302, 303, 307, 308):
            return chain, None

        location = headers.get("location")
        if not location:
            return chain, "redirect sem header Location"
        current = urllib.parse.urljoin(current, location)

    return chain, f"excedeu {max_redirects} redirects"


def _header_map(chain: List[dict]) -> Dict[str, str]:
    """Ultima resposta da cadeia, com todos os nomes em minusculas."""
    return dict(chain[-1]["headers"]) if chain else {}


def _hsts_ok(value: Optional[str]) -> bool:
    if not value:
        return False
    match = re.search(r"max-age\s*=\s*(\d+)", value, re.IGNORECASE)
    return bool(match and int(match.group(1)) >= HSTS_MIN_AGE)


def _frame_ok(headers: Dict[str, str]) -> bool:
    csp = headers.get("content-security-policy", "")
    if "frame-ancestors" in csp.lower():
        return True
    xfo = headers.get("x-frame-options", "")
    return xfo.strip().lower() in ("deny", "sameorigin")


def analyze(url: str, timeout: float, max_redirects: int) -> dict:
    chain, error = _get(url, timeout, max_redirects)
    headers = _header_map(chain)

    csp = headers.get("content-security-policy")
    csp_report = headers.get("content-security-policy-report-only")
    if csp:
        csp_status = "presente"
    elif csp_report:
        csp_status = "apenas report-only"
    else:
        csp_status = "ausente"

    results = []
    for key, severity, description in CHECKS:
        if key == "content-security-policy":
            present = bool(csp or csp_report)
            detail = csp_status
        elif key == "strict-transport-security":
            present = _hsts_ok(headers.get(key))
            detail = "presente com max-age adequado" if present else (
                "presente, mas max-age baixo" if headers.get(key) else "ausente"
            )
        elif key == "frame-ancestors":
            present = _frame_ok(headers)
            detail = "presente" if present else "ausente"
        elif key == "cache-control":
            value = headers.get(key, "")
            present = bool(value) and "no-store" in value.lower()
            detail = "no-store presente" if present else (
                "presente sem no-store" if value else "ausente"
            )
        else:
            present = bool(headers.get(key))
            detail = "presente" if present else "ausente"

        results.append({
            "header": key,
            "severidade": severity,
            "descricao": description,
            "status": "ok" if present else "ausente",
            "detalhe": detail,
        })

    present_count = sum(1 for r in results if r["status"] == "ok")
    powered_by = headers.get("x-powered-by")

    return {
        "url_solicitada": url,
        "erro": error,
        "cadeia": [
            {"url": item["url"], "status": item["status"]}
            for item in chain
        ],
        "resultados": results,
        "score": f"{present_count}/{len(results)}",
        "divulgacoes": {"x-powered-by": powered_by} if powered_by else {},
        "aviso": "Auditoria passiva. Nenhum payload foi enviado e nenhum corpo foi salvo.",
    }


def _print_text(report: dict) -> None:
    print(f"\nAlvo: {report['url_solicitada']}")
    if report["erro"]:
        print(f"Erro: {report['erro']}")
    if report["cadeia"]:
        print("Cadeia de redirects:")
        for hop in report["cadeia"]:
            print(f"  {hop['status']}  {hop['url']}")
    print(f"Score: {report['score']}")
    print("-" * 68)
    for item in report["resultados"]:
        mark = "[OK]" if item["status"] == "ok" else "[--]"
        print(f"{mark} {item['header']:<30} {item['detalhe']}")
    if report["divulgacoes"]:
        print("-" * 68)
        print("Divulgacoes:")
        for key, value in report["divulgacoes"].items():
            print(f"  {key}: {value}")
    print(report["aviso"])


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Auditor passivo de cabecalhos de seguranca (uso autorizado)."
    )
    parser.add_argument("urls", nargs="+", help="URL(es) autorizada(s)")
    parser.add_argument("--timeout", type=float, default=10.0, help="timeout em segundos")
    parser.add_argument("--max-redirects", type=int, default=5, help="maximo de redirects")
    parser.add_argument("--json", action="store_true", help="saida em JSON")
    args = parser.parse_args(argv)

    reports = [analyze(u, args.timeout, args.max_redirects) for u in args.urls]

    if args.json:
        print(json.dumps(reports, indent=2, ensure_ascii=False))
    else:
        print("AVISO: use somente em ativos proprios ou com autorizacao por escrito.")
        for report in reports:
            _print_text(report)

    return 0


if __name__ == "__main__":
    sys.exit(main())
