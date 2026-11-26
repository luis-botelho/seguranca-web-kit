# Checklist de testes autorizados

**Pré-condição obrigatória:** `termo-autorizacao-escopo.md` preenchido e assinado.
Se não houver autorização por escrito, **pare aqui**.

Substitua `<ALVO_AUTORIZADO>` pelo ativo constante do escopo assinado.

---

## Fase 0 — Preparação

- [ ] RoE assinado e dentro da janela de execução.
- [ ] Ambiente confirmado: staging preferencialmente; produção somente se autorizada.
- [ ] Contato de incidente identificado e disponível.
- [ ] Backups / plano de rollback confirmados pelo responsável.

## Fase 1 — Transporte e cabeçalhos (passivo)

- [ ] `curl -I -L http://<ALVO_AUTORIZADO>` — confirmar que a porta 80 responde
      apenas com `301`/`308` para `https://`, sem conteúdo antes do redirect.
- [ ] Verificar `Strict-Transport-Security` com `max-age` adequado.
- [ ] Verificar `Content-Security-Policy` (ausência de `unsafe-inline`/`*` em `script-src`).
      Se o site ainda não tem CSP, usar `Content-Security-Policy-Report-Only` primeiro.
- [ ] Verificar `X-Content-Type-Options: nosniff`.
- [ ] Verificar `frame-ancestors 'none'` na CSP ou `X-Frame-Options: DENY`.
- [ ] Verificar `Referrer-Policy: strict-origin-when-cross-origin`.
- [ ] Verificar `Cache-Control` restritivo em rotas autenticadas.
- [ ] Confirmar ausência de `http://` em recursos carregados (mixed content).
- [ ] Registrar `X-Powered-By` e outras divulgações de stack.

**Critério de pass:** todos os headers presentes e sem valores permissivos.

## Fase 2 — Reflexão de entrada

- [ ] Parâmetros de busca e filtro refletidos na página: conferir escaping em
      HTML, atributos e payloads serializados (RSC/JSON).
- [ ] Payload de prova: `<script>alert(1)</script>` — deve aparecer codificado
      (`&lt;script&gt;`, `\u003c`) em **todos** os pontos de reflexão.
- [ ] Conferir parâmetros de redirect (`?voltar=`, `?next=`, `?return=`) com valores
      externos: `https://example.com`, `//example.com`, `%2F%2Fexample.com`,
      `https:example.com`. O comportamento seguro é aceitar apenas caminhos
      relativos internos iniciados por uma única barra.

**Critério de pass:** nenhuma execução de script; redirects restritos a caminhos internos.

## Fase 3 — Autenticação e sessão

- [ ] Login inválido repetido (15–20 vezes): verificar bloqueio progressivo,
      CAPTCHA ou `429 Too Many Requests`.
- [ ] Redefinição de senha: token de uso único, expiração curta, resposta uniforme
      para e-mail existente e inexistente.
- [ ] Cookies de sessão: `HttpOnly`, `Secure`, `SameSite` e rotação após login.
- [ ] Logout invalida o token no servidor, não apenas no cliente.

## Fase 4 — Controle de acesso

- [ ] Requisições sem sessão para rotas protegidas: conferir status HTTP **e** corpo,
      inclusive payloads RSC/JSON — o servidor não deve entregar dados antes do redirect.
- [ ] IDOR/BOLA: duas contas (A e B), criar recurso na B com a A autenticada tentar
      ler/editar pelo identificador.
- [ ] Verificar se `robots.txt` está sendo usado como controle de acesso (não deve ser).

**Critério de pass:** 401/403 no servidor para qualquer acesso não autorizado.

## Fase 5 — Backend e dependências (com código-fonte)

- [ ] `npm audit` / `pnpm audit` na versão exata das dependências.
- [ ] Validação de esquema (Zod/Joi) em todas as rotas de API e Server Actions.
- [ ] Revisão de middleware e checagem de autorização por rota.
- [ ] Nenhuma consulta ao banco com interpolação direta de parâmetros.
- [ ] Requisições externas (search, webhooks) com allowlist e timeout.

## Fase 6 — Registro

- [ ] Cada achado com: ID, título, severidade, evidência, impacto, recomendação.
- [ ] Achados críticos comunicados ao contato de incidente imediatamente.
- [ ] Evidências descartadas conforme a regra 6 do RoE.
- [ ] Relatório entregue usando `exemplos/relatorio-modelo.md`.
