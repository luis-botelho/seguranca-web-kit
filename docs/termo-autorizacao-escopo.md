# Termo de Autorização e Regras de Engajamento (RoE)

> Preencha, assine e anexe ao processo antes de **qualquer** teste ativo.
> Substitua todos os campos entre `< >`.

## 1. Identificação

| Campo | Valor |
|---|---|
| Projeto | `<NOME_DO_PROJETO>` |
| Data de emissão | `<DD/MM/AAAA>` |
| Responsável pelo sistema (contratante) | `<NOME / ÁREA / EMPRESA>` |
| Equipe executora | `<NOME DOS TESTADORES>` |
| Aprovado por | `<NOME E CARGO COM PODER SOBRE O DOMÍNIO>` |

## 2. Autorização

Eu, `<NOME DO RESPONSÁVEL>`, na qualidade de `<CARGO>`, autorizo a equipe executora
a realizar avaliações de segurança nos ativos listados na seção 3, observando
integralmente as regras deste documento.

Assinatura: ____________________________________  Data: ____/____/______

## 3. Escopo

### Domínios e ambientes autorizados

| Ativo | Ambiente | Tipo de teste permitido |
|---|---|---|
| `<https://exemplo.example>` | `<staging>` | Passivo + ativo |
| `<api.exemplo.example>` | `<staging>` | Passivo + ativo |
| `<domínio de produção>` | `<produção>` | **Somente passivo**, se autorizado abaixo |

### Explicitamente fora de escopo

- `<domains de terceiros, fornecedores, CDNs>`;
- `<rotas, endpoints ou fluxos proibidos>`;
- `<testes que alterem dados reais de clientes>`;
- `<testes de disponibilidade / carga / DoS>`.

## 4. Janela de execução

- Início: `<DD/MM/AAAA HH:MM>` — Fim: `<DD/MM/AAAA HH:MM>`
- Fuso horário: `<TZ>`
- Testes fora da janela exigem nova autorização.

## 5. Regras de engajamento

1. **Não destrutividade.** Não excluir, alterar ou criar dados reais de clientes.
   Em staging, usar somente dados sintéticos.
2. **Sem DoS.** Não executar testes de carga, flood ou qualquer ação que degrade
   a disponibilidade do serviço.
3. **Sem engenharia social** contra pessoas, a menos que autorizado em item separado.
4. **Sem pivot.** Não usar o ativo autorizado para atacar sistemas de terceiros.
5. **Dados sensíveis.** Se encontrar credenciais ou dados pessoais reais, interromper,
   não copiar e notificar o contato de incidente em até `<1 hora>`.
6. **Evidências.** Capturas devem ser armazenadas localmente e descartadas ao final,
   conforme a política de retenção do contratante.
7. **Comunicação.** Reportar achados críticos imediatamente; os demais no relatório final.

## 6. Contatos

| Função | Nome | E-mail | Telefone |
|---|---|---|---|
| Responsável pelo sistema | `<...>` | `<...>` | `<...>` |
| Contato de incidente 24/7 | `<...>` | `<...>` | `<...>` |
| Líder da equipe executora | `<...>` | `<...>` | `<...>` |

## 7. Encerramento

Ao final, a equipe executora entrega relatório com achados, evidências, severidade e
recomendações, e descarta as evidências conforme a regra 6.
