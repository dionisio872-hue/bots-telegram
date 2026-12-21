# bots-telegram

Serviço webhook dos bots de IA do Telegram **@LosHombresIA_bot** e
**@JontattomassoIA_bot** — Python (biblioteca padrão; a única dependência
opcional é `cryptography`, só para a agenda real) — feito para rodar como
**Web Service no Render (plano Free)** em um repositório próprio, sem
tocar no site Los Hombres.

## Rotas

| Rota | Bot |
|---|---|
| `POST /telegram/loshombres` | @LosHombresIA_bot |
| `POST /telegram/jontattomasso` | @JontattomassoIA_bot |
| `GET /healthz` | health check + estado da IA por bot (abaixo) |

Cada rota valida o header `X-Telegram-Bot-Api-Secret-Token` com um secret
próprio por bot; sem o secret correto, responde 403.

## Como o bot decide a resposta

Ordem do roteamento (`BotService.reply`), do mais específico ao mais geral:

1. `/start` e `/help` — saudação (com aviso do horário humano) e menu de assuntos.
2. **Fluxo de reserva em andamento** (Fase C, só Los Hombres com agenda ativa).
3. **FAQ de segurança** (determinística, antes de tudo): 18+, limites,
   emergência (Los Hombres), golpe/perfil falso e vazamento.
4. **Handoff** — encaminhamentos operacionais (remarcar, atraso, reclamação,
   suporte de assinatura etc.) ao canal oficial da marca.
5. **Início do fluxo de reserva** (se a agenda real estiver ativa).
6. **FAQ geral** — preços, horários, endereço, links por técnica, cashback,
   indicação, plataformas oficiais, direcionamentos entre as marcas.
7. **Agenda por semana padrão** (sugestão de datas, sem agenda real).
8. **IA** com a base de conhecimento da organização — e, se a IA falhar,
   um **fallback** com o canal oficial (o bot nunca fica em silêncio).

## Híbrido e alerta de IA indisponível (21/12/2026)

- **Conversa básica é determinística**: saudação seca ("oi", "hello",
  "こんにちは"...), agradecimento e despedida são FAQ fixa nos 30
  idiomas — não chamam a IA. O padronizado (preços, endereço, horários,
  políticas, suporte básico) também responde antes da IA.
- **IA fora do ar**: a resposta de conversa livre vira o fallback COM o
  **menu de contingência** — botões de conteúdo (`menu:tecnicas`,
  `menu:agendar`, `menu:endereco`, `menu:vip`) que respondem o
  padronizado por callback, sem IA, mais os destinos oficiais em URL.
- **Detecção**: cada chamada de IA registra sucesso/falha com a classe
  do erro (401/429/5xx/timeout/outro). IA indisponível = 1 falha dura
  (401/429) ou 2 seguidas. O bot avisa o Jonathan no Telegram 1x por
  episódio (máx. 1/hora) e 1x na restauração.
- **`/healthz`** devolve `{"ok": true, "ai": {"los_hombres": {...},
  "jontattomasso": {...}}}`; por bot: `status`
  (`ok`|`indisponivel`), `last_error_class`, `last_failure_at`,
  `last_success_at`, `down_since` (ISO-8601) e `consecutive_failures`.
  É essa seção que a vigia do Muse lê para o alerta de WhatsApp.
- Prova: `tests/test_sem_ia.py` roda as baterias com a IA desligada
  (stub que levanta 429) — relatório em
  `~/workspace/telegram-plano/bateria-sem-ia-2026-12-21.md`.

Mensagens **sem texto** (foto, áudio, vídeo, sticker, documento) recebem
resposta padrão por tipo: comprovante orienta pro WhatsApp oficial, áudio
pede texto, e assim por diante. Legenda de foto conta como texto.

Nos casos críticos (reclamação, emergência, golpe, perfil falso,
vazamento, profissional não apareceu, nova solicitação de reserva), o bot
também **avisa o Jonathan** no Telegram dele (`JONATHAN_CHAT_ID`), com a
categoria e o chat de origem — falhando em silêncio se o aviso der erro.

## Agenda real e reserva (Fase C) — DESLIGADA por padrão

Com `AGENDA_ATIVA=1` e o adaptador Google Calendar configurado, o bot da
Los Hombres lê a agenda comum (service account, calendários
compartilhados), cruza com a semana padrão e a grade de funcionamento e
conduz a reserva em etapas: unidade → técnica → horários livres reais →
nome → telefone → revisão → cria o evento **"SOLICITAÇÃO LH — técnica —
nome"** na agenda e avisa o Jonathan. O bot confirma sozinho só a
*solicitação* — a confirmação da reserva é do estúdio, pelo WhatsApp.

Sem as variáveis (ou sem a biblioteca `cryptography`), o serviço sobe
normalmente e a agenda fica como antes: sugestão por semana padrão +
agendador/WhatsApp. O estado do fluxo é guardado em arquivo JSON
(`BOT_STATE_FILE`) quando definido; sem ele, fica em memória.

## Como rodar

```bash
python main.py   # escuta em 0.0.0.0:$PORT (Render injeta PORT; padrão 10000)
```

## Variáveis de ambiente (Render → Environment)

Valores reais **nunca** vão para o repo — só no dashboard do Render.
Mapa completo em `.env.example`:

`BOT_TOKEN_LH` · `BOT_TOKEN_JTM` · `OPENAI_API_KEY` · `OPENAI_MODEL` ·
`WEBHOOK_SECRET_LH` · `WEBHOOK_SECRET_JTM` · `PUBLIC_BASE_URL` ·
`JONATHAN_CHAT_ID` · `AGENDA_ATIVA` · `GOOGLE_SA_FILE` ·
`GOOGLE_CALENDAR_IDS` · `BOT_STATE_FILE`

## Testes

```bash
python3 -m unittest discover -s tests -v   # 105 testes, sem rede, sem token real
```

Suítes: webhook/secret, FAQ determinística, handoffs e notificação,
mídia sem texto, catálogo de links, estado persistente, fluxo de reserva
e adaptador Google Calendar (JWT com signer falso).

## Estrutura

- `main.py` — servidor HTTP (stdlib) e entrypoint do serviço
- `webhook.py` — dispatcher dos webhooks (validação de secret, resposta 200 rápida)
- `src/bots/service.py` — roteamento da conversa (ordem acima)
- `src/bots/faq.py` — FAQ determinística (respostas literais das bases)
- `src/bots/handoff.py` — gatilhos de encaminhamento por organização
- `src/bots/notify.py` — alerta interno ao Jonathan nos casos críticos
- `src/bots/links.py` — catálogo de links por técnica (`knowledge/los_hombres_links.json`)
- `src/bots/agenda.py` — semana padrão, grade de horários e geração de slots
- `src/bots/google_calendar.py` — adaptador Google Calendar via service account
- `src/bots/booking.py` — fluxo de reserva em etapas (Fase C)
- `src/bots/state.py` — estado de conversa persistente em JSON (F-7)
- `knowledge/` — bases de conhecimento de cada organização
- `render.yaml` — Blueprint do Render (plano Free; segredos com `sync: false`)

> Plano Free do Render dorme após ~15 min sem tráfego; a primeira mensagem
> depois da dormência pode demorar ~1 min (o Telegram reenvia o update).
