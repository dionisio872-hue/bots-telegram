# bots-telegram

Serviço webhook dos bots de IA do Telegram **@LosHombresIA_bot** e
**@JontattomassoIA_bot** — Python puro (só biblioteca padrão, sem
dependências), feito para rodar como **Web Service no Render (plano Free)**
em um repositório próprio, sem tocar no site Los Hombres.

## Rotas

| Rota | Bot |
|---|---|
| `POST /telegram/loshombres` | @LosHombresIA_bot |
| `POST /telegram/jontattomasso` | @JontattomassoIA_bot |
| `GET /healthz` | health check (`{"ok": true}`) |

Cada rota valida o header `X-Telegram-Bot-Api-Secret-Token` com um secret
próprio por bot; sem o secret correto, responde 403.

## Como rodar

```bash
python main.py   # escuta em 0.0.0.0:$PORT (Render injeta PORT; padrão 10000)
```

## Variáveis de ambiente (Render → Environment)

Valores reais **nunca** vão para o repo — só no dashboard do Render.
Mapa completo em `.env.example`:

`BOT_TOKEN_LH` · `BOT_TOKEN_JTM` · `OPENAI_API_KEY` · `OPENAI_MODEL` ·
`WEBHOOK_SECRET_LH` · `WEBHOOK_SECRET_JTM` · `PUBLIC_BASE_URL`

## Testes

```bash
python3 -m unittest discover -s tests -v   # sem rede, sem token real
```

## Estrutura

- `main.py` — servidor HTTP (stdlib) e entrypoint do serviço
- `webhook.py` — dispatcher dos webhooks (validação de secret, resposta 200 rápida)
- `src/bots/` — lógica dos bots (prompt por organização, handoff, agenda, idioma, IA)
- `knowledge/` — bases de conhecimento de cada organização
- `render.yaml` — Blueprint do Render (plano Free; segredos com `sync: false`)

> Plano Free do Render dorme após ~15 min sem tráfego; a primeira mensagem
> depois da dormência pode demorar ~1 min (o Telegram reenvia o update).
