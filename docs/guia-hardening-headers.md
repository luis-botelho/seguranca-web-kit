# Guia de hardening de headers

Aplicável a qualquer aplicação web. Ajuste os valores ao seu ambiente antes de aplicar.

## 1. Content-Security-Policy (CSP)

Comece em `Report-Only` e observe o console por alguns dias. Depois ative.

```
Content-Security-Policy-Report-Only: default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'; img-src 'self' https://cdn-fornecedor.example; report-uri /csp-report
```

Em Next.js, use nonces gerados por request em vez de `unsafe-inline`. Em Caddy:

```
header {
    Content-Security-Policy "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'"
}
```

Atenção: `frame-ancestors` substitui `X-Frame-Options` em navegadores modernos.

## 2. Strict-Transport-Security (HSTS)

```
Strict-Transport-Security: max-age=31536000; includeSubDomains
```

Só inclua `includeSubDomains` e `preload` depois de confirmar que **todos** os
subdomínios suportam HTTPS. HSTS é confiado pelo navegador após a primeira resposta
HTTPS — não protege a muito primeira requisição HTTP, por isso o redirect 301/308
na porta 80 continua sendo necessário.

## 3. X-Content-Type-Options

```
X-Content-Type-Options: nosniff
```

Especialmente relevante se houver upload de arquivos. Além do header, valide o MIME
no servidor e sirva uploads de um domínio separado, sem cookies.

## 4. Proteção contra framing

```
X-Frame-Options: DENY
```

Ou, de forma preferencial, `frame-ancestors 'none'` dentro da CSP.

## 5. Referrer-Policy

```
Referrer-Policy: strict-origin-when-cross-origin
```

Evita que a URL completa — incluindo query strings — seja enviada a domínios de
terceiros. Nunca coloque tokens, e-mails ou IDs sensíveis na URL.

## 6. X-Powered-By

No Next.js:

```js
// next.config.js
module.exports = { poweredByHeader: false }
```

Em Caddy:

```
header -X-Powered-By
```

## 7. robots.txt

`robots.txt` é público por design e **não** é controle de acesso. Se ele lista rotas
sensíveis, garanta que a proteção real esteja no servidor:

- rotas administrativas exigem autenticação e autorização no servidor;
- APIs validam sessão antes de qualquer leitura de dados;
- redirecionamentos de página não devem ser a única barreira.

## 8. Cache em páginas autenticadas

```
Cache-Control: private, no-cache, no-store, max-age=0, must-revalidate
```

Mantenha isso em rotas de conta, checkout e APIs que retornam dados do usuário.

## Ordem recomendada de implantação

1. Corrigir redirect HTTP → HTTPS.
2. Adicionar `nosniff`, `Referrer-Policy`, `X-Frame-Options`.
3. Adicionar HSTS.
4. Ligar CSP em `Report-Only`, corrigir violações, só então ativar.
5. Remover `X-Powered-By`.
6. Validar autorização server-side nas rotas listadas no `robots.txt`.
