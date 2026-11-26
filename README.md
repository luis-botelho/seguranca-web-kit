# Kit de Segurança Web — hardening + testes autorizados

Conjunto de documentos e uma ferramenta **passiva** para apoiar avaliações de segurança
em aplicações web das quais você é responsável ou possui autorização por escrito.

## ⚠️ Uso restrito

- **Não** use este kit contra domínios de terceiros sem autorização formal.
- Todo teste ativo descrito em `docs/` exige o documento de `docs/termo-autorizacao-escopo.md`
  preenchido e assinado antes da execução.
- A ferramenta em `tools/` apenas faz uma requisição e lê cabeçalhos. **Não** contém
  exploit, fuzzing, força bruta, bypass de autenticação ou qualquer código de intrusão.
- Prefira sempre um ambiente de **staging** com dados sintéticos.

## Conteúdo

| Arquivo | Finalidade |
|---|---|
| `docs/termo-autorizacao-escopo.md` | Modelo de autorização e regras de engajamento (RoE) |
| `docs/checklist-testes-autorizados.md` | Roteiro de testes com pré-condições e critérios de pass/fail |
| `docs/guia-hardening-headers.md` | Como configurar os headers de defesa em profundidade |
| `exemplos/relatorio-modelo.md` | Modelo de relatório para apresentar ao time de dev |
| `tools/audit_headers.py` | Auditor passivo de cabeçalhos (somente leitura) |

## Uso rápido da ferramenta

```bash
python tools/audit_headers.py https://exemplo-autorizado.example
python tools/audit_headers.py --json https://exemplo-autorizado.example
```

Saída: presença/ausência dos headers de segurança, status HTTP final e um score
orientativo. Não há varredura de portas, não há envio de payloads e não há gravação
de corpo de resposta.

## Auditoria de código-fonte

A auditoria estática depende do repositório da aplicação. Este kit não a realiza sem o
código. Quando o repo estiver disponível, o escopo típico é:

- `npm audit` / `pnpm audit` para CVEs conhecidas das dependências;
- validação de esquema (Zod, Joi ou equivalente) em rotas de API e Server Actions;
- revisão de middleware e checagem de autorização por rota;
- tratamento de tokens de sessão e expiração de links de redefinição.

## Licença

MIT. Ver `LICENSE`.
