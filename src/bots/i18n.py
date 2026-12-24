"""Templates determinísticos nos 30 idiomas do plugin.

Regra (plano de idiomas v2): resposta pronta NUNCA sai em pt-BR para
quem não fala pt-BR. Cada template central (handoff, 18+, emergência,
horários, preço, /help, /start, mídia sem texto, agenda) tem texto nos
30 idiomas; onde um template não existir num idioma, o fallback é o
inglês — e as FAQs informativas sem template localizado nem disparam
(a IA responde no idioma, a partir da base).

Placeholders entre chaves ({label}, {url}, {target}, {bot}, {plans},
{alt}, {unit}, {marker}, {date}, {units}, {note}, {titles}, {name})
são preenchidos por quem chama; URLs, preços e nomes próprios nunca
mudam com o idioma.
"""
from __future__ import annotations

from .language import LANGUAGE_CODES

DEFAULT_LANG = "pt-BR"
FALLBACK_LANG = "en"

# Prompt do seletor: é o próprio seletor, então é trilíngue fixo.
# A 2ª linha avisa da busca por nome (22/12/2026): com 30 idiomas em
# 2 páginas, quem não acha o seu toca em Buscar e digita o nome.
SELECTOR_PROMPT = (
    "🌐 Escolha seu idioma / Choose your language / Elige tu idioma:\n"
    "🔎 Não achou? Toque em Buscar idioma e digite o nome / "
    "Can't find it? Tap Language search and type the name / "
    "¿No lo encuentras? Toca Buscar idioma y escribe el nombre"
)

_PT: dict[str, str] = {
    "lang_chosen": "✅ Perfeito! A partir de agora te atendo em {name}. Para trocar de idioma, é só mandar /idioma.",
    "faq_parcerias_jtm": "Parcerias de divulgação são com a JG Multisserviços — e são duas frentes diferentes:\n\n📣 ME CONTRATE — sua marca ou empresa contrata o Jonathan como divulgador. Vitrine com perfis, formatos e alcance: https://jontattomasso.com/parcerias/me-contrate/ · Valores sob consulta · Permuta é aceita · Propostas: agenciajontattomasso@gmail.com\n\n📝 CADASTRE SEU CANAL — você tem um canal ou perfil e quer ser contratado pra divulgar as marcas dele? Cadastre seu canal com links, nicho, audiência, métricas e sua tabela de preços: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · A equipe analisa e chama se houver encaixe — cadastrar não garante contratação nem prazo.\n\nPágina geral: https://jontattomasso.com/parcerias/\n\nCollab e gravação como modelo são outro assunto: é pelo formulário de modelo no site oficial.",
    "faq_parcerias_lh": "Parceria e divulgação de marcas é com a JG Multisserviços, não com o atendimento da massagem. É pela página oficial https://jontattomasso.com/parcerias/ — lá tem as duas frentes: contratar o Jonathan como divulgador ou cadastrar seu canal pra divulgar as marcas. Quem atende esse assunto é o bot @JontattomassoIA_bot. Por aqui, eu cuido só de técnicas, valores e agendamento do Los Hombres.",
    "handoff_parcerias_jtm": "Valores, negociação e fechamento de parceria são tratados direto pela equipe da JG Multisserviços — não por este bot. Manda sua proposta pelo e-mail oficial agenciajontattomasso@gmail.com ou pela página https://jontattomasso.com/parcerias/ — e já registrei seu contato com a equipe.",
    "faq_parc_contratar": "Quer o Jonathan divulgando a sua marca? A vitrine oficial é https://jontattomasso.com/parcerias/me-contrate/ — lá estão os perfis, os formatos de divulgação e o alcance da rede (3.882.023 seguidores somando os perfis). Os valores são SOB CONSULTA: quem trata é a equipe da JG Multisserviços, pelo e-mail agenciajontattomasso@gmail.com. Permuta também é aceita. Manda sua proposta por lá que a equipe avalia.",
    "faq_parc_cadastro": "Pra cadastrar seu canal pra divulgar as marcas do Jonathan, é no formulário oficial: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — o cadastro completo tem canal/perfil, links, nicho/segmento, audiência e métricas, sua tabela de preços e contato. O cadastro é passivo: a equipe analisa e chama se houver encaixe — cadastrar não garante contratação nem prazo.",
    "faq_parc_permuta": "Permuta é aceita, sim — está na vitrine oficial. Mas valores e condições da permuta são tratados direto pela equipe da JG Multisserviços: agenciajontattomasso@gmail.com ou pela página https://jontattomasso.com/parcerias/me-contrate/. Por aqui eu não fecho valores.",
    "faq_parc_formatos": "Os formatos de divulgação estão na vitrine: stories (avulso e sequência com link), Reels/TikTok/Shorts (publi dele ou conteúdo pronto seu), post fixo, combos, review/experiência, live/presença, UGC com direitos de uso e link na bio/destaque. Alcance total da rede: 3.882.023 seguidores. Detalhes: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Não tem prazo garantido: a equipe analisa cada proposta e cadastro e responde quando há encaixe. Pra agilizar, manda tudo completo (marca ou canal, nicho, números e objetivo) pro agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Depende da marca: Jontattomasso e produtos digitais são internacionais; Tauroo (tatuagem) e Dionisio (fotografia) atendem BH, Betim, Contagem e a região metropolitana; Los Hombres é local/regional. Marca de fora do Brasil é bem-vinda nas frentes digitais.",
    "faq_parc_modelos": "Os modelos de parceria são: paga, afiliado/comissão (nos produtos digitais, 50% via Kiwify), permuta, híbrido e embaixador. Qual se aplica ao seu caso é definido pela equipe na análise: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Digite o nome do idioma que você quer (ex.: Polski, Türkçe, 한국어, português):",
    "lang_search_choose": "Achei mais de um idioma com esse nome — toque no seu:",
    "lang_search_not_found": "🤔 Não encontrei esse idioma. Confere a lista abaixo ou toque em 🔎 Buscar idioma e tente outro nome:",
    "lang_search_did_you_mean": "🤔 Você quis dizer um destes idiomas? Toque no seu — ou em 🔎 Buscar idioma pra tentar outro nome:",
    "start_lh": (
        "Olá! Bem-vindo ao Los Hombres. Posso ajudar com técnicas, valores, "
        "unidades (Savassi e Betim) e agendamento. Como posso ajudar?\n\n"
        "Atendo por aqui 24h. A equipe do estúdio responde no WhatsApp em horário "
        "de atendimento: seg a sex, 9h–19h; sáb, 9h–15h."
    ),
    "start_jtm": (
        "Olá! Sou o atendimento virtual do Jontattomasso. Posso tirar dúvidas sobre "
        "assinatura VIP, conteúdos e tatuagem. Como posso ajudar?\n\n"
        "Atendo por aqui 24h — mas não sou o Jonathan respondendo pessoalmente. "
        "Assinatura e acesso ao VIP são pelo bot de vendas @Jontattomasso_bot."
    ),
    "help_lh": (
        "Posso te ajudar com:\n"
        "• Técnicas e valores — a tabela oficial e os links de cada técnica\n"
        "• Qual técnica combina com você — o teste em https://www.loshombres.com.br/quiz.html\n"
        "• Agendamento — horários e unidades (Savassi e Betim)\n"
        "• Formulário de preferências/anamnese — o link da sua técnica, no seu idioma\n"
        "• Cashback e indicação — regras e Área do Cliente\n"
        "• Falar com o estúdio — WhatsApp (31) 98324-4713, seg a sex 9h–19h e sáb 9h–15h\n"
        "É só me mandar sua dúvida por texto."
    ),
    "help_jtm": (
        "Posso te ajudar com:\n"
        "• Planos e conteúdo do VIP — me pergunta o valor ou o que tem no grupo\n"
        "• Conteúdo grátis e prévias — canal e perfis gratuitos oficiais\n"
        "• OnlyFans, Privacy, X e Bluesky — links oficiais\n"
        "• Tatuagem (Tauroo) — orçamento só pelo WhatsApp do estúdio (31) 99126-6270\n"
        "• Fotografia (Dionisio Fotografia) — ensaios, aniversários e casamentos\n"
        "• Massagem (Los Hombres) — bot @LosHombresIA_bot ou WhatsApp (31) 98324-4713\n"
        "• Gravar com o Jonathan, curso e parcerias — pelo site oficial\n"
        "• Suporte da assinatura (paguei e não recebi, acesso, reembolso) — @Jontattomasso_bot\n"
        "Site oficial: https://jontattomasso.com/"
    ),
    "handoff_generic": "Isso quem resolve é o canal oficial: {target}. Posso ajudar com mais alguma dúvida?",
    "handoff_support": (
        "Isso é suporte da sua assinatura — quem resolve é o bot oficial "
        "{label}: {url}. Por lá, usa o botão \"Já sou assinante\" e, se tiver, manda o comprovante do pagamento. "
        "Posso ajudar com mais alguma dúvida?"
    ),
    "handoff_hours_note": " A equipe responde no WhatsApp em horário de atendimento: seg a sex, 9h–19h; sáb, 9h–15h.",
    "faq_18_lh": (
        "O atendimento do Los Hombres é exclusivo para maiores de 18 anos. "
        "Se você é menor de idade, não posso te atender por aqui."
    ),
    "faq_18_jtm": (
        "O conteúdo e a assinatura do Jontattomasso são exclusivos para maiores de 18 anos. "
        "Se você é menor de idade, não posso te atender por aqui."
    ),
    "faq_limite_lh": (
        "O Los Hombres é um estúdio de massagem: trabalhamos com as técnicas do catálogo, "
        "com áreas de toque e limites combinados antes de cada sessão. Não é programa e não inclui sexo. "
        "Se quiser conhecer as técnicas, a tabela oficial é https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Encontros pessoais não fazem parte da oferta do Jontattomasso. O conteúdo dele é online "
        "(VIP no Telegram, OnlyFans e Privacy). Os serviços presenciais são os das marcas dele — "
        "tatuagem (Tauroo Tattoo), fotografia (Dionisio Fotografia) e massagem (Los Hombres) — "
        "cada um pelo seu canal oficial."
    ),
    "faq_emergencia_jtm": "Sinto muito que você esteja passando por isso. Se os sintomas forem fortes ou persistirem, procure atendimento médico ou uma urgência agora (SAMU: 192) — não espere resposta por aqui. Se precisar falar com a equipe, o canal oficial é o {label}: {url}. Já deixei seu aviso registrado com a equipe.",
    "faq_emergencia_lh": (
        "Sinto muito que você esteja passando por isso. Se os sintomas forem fortes ou "
        "persistirem, procure atendimento médico ou uma urgência agora (SAMU: 192) — "
        "não espere resposta por aqui. Avise também o estúdio pelo "
        "{label}: {url} para eles acompanharem o seu caso. "
        "Já deixei seu aviso registrado com a equipe."
    ),
    "faq_golpe_lh": (
        "Obrigado por avisar — isso é golpe: os únicos canais oficiais são "
        "o site oficial https://www.loshombres.com.br/ e o WhatsApp do estúdio ({url}). Nunca pague nada fora deles. Se puder, me manda o @ ou o link do perfil "
        "falso por aqui. Já registrei seu relato para a equipe."
    ),
    "faq_golpe_jtm": (
        "Obrigado por avisar — isso é golpe: os únicos canais oficiais são "
        "o site oficial https://jontattomasso.com/ e o bot de vendas @Jontattomasso_bot. Nunca pague nada fora deles. Se puder, me manda o @ ou o link do perfil "
        "falso por aqui. Já registrei seu relato para a equipe."
    ),
    "faq_vazamento_jtm": (
        "Obrigado por avisar. O conteúdo do VIP é exclusivo dos assinantes e o compartilhamento "
        "é proibido — quem vaza é removido. Me manda o link ou o @ de onde você viu, por favor. "
        "Já registrei a denúncia para a equipe."
    ),
    "faq_sinal_lh": (
        "Para reservar, o estúdio pede um sinal a partir de R$ 30,00 via Pix — o restante é "
        "pago no dia, no local. A chave Pix oficial aparece só dentro do fluxo de agendamento "
        "(nunca por aqui). Para fechar sua reserva, chama o "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Os planos do VIP são: {plans} (em dólar: {alt}). "
        "O trimestral e o semestral saem mais baratos por mês. Para assinar, é pelo bot de "
        "vendas {bot} — pagamento e entrada no grupo acontecem por lá."
    ),
    "faq_vip_jtm": (
        "O VIP é o grupo exclusivo do Jonathan no Telegram, com os vídeos e fotos completos "
        "dele — o conteúdo que não vai para os perfis gratuitos. "
        "Planos: {plans}. Para assinar, é pelo bot de vendas {bot}."
    ),
    "faq_horarios_lh": (
        "Nosso horário de atendimento é: segunda a sexta, das 9h às 19h; sábado, das 9h às 15h. "
        "Domingo não temos atendimento. O atendimento é só com hora marcada — você escolhe o "
        "horário no agendador: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Alguns valores do catálogo oficial: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "A tabela completa, com todas as técnicas, está em https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Sou o atendimento virtual do Los Hombres — um robô que responde 24h com as "
        "informações oficiais do estúdio. Não sou o Jonathan. Para falar com a equipe, "
        "é o {label}: {url} (horário de atendimento: "
        "seg a sex 9h–19h, sáb 9h–15h)."
    ),
    "faq_identidade_jtm": (
        "Sou o atendimento virtual da marca Jontattomasso — um robô que responde 24h. "
        "Não sou o Jonathan e ele não responde pessoalmente por aqui. Assinaturas e acesso "
        "ao VIP são pelo bot de vendas {bot}; o site oficial é https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Recebi seu arquivo. Se for o comprovante do sinal/pagamento, manda também "
        "pelo {label}: {url} — é por lá que o estúdio confirma. "
        "Se for outra coisa, me conta por texto o que você precisa."
    ),
    "media_lh_audio": (
        "Recebi seu áudio, mas por aqui eu ainda não consigo ouvir áudios. "
        "Pode me mandar por texto? Se for urgente, o WhatsApp do estúdio é {url}."
    ),
    "media_lh_video": (
        "Recebi seu vídeo, mas não consigo assistir vídeos por aqui. Me conta por "
        "texto o que você precisa — ou chama o estúdio no WhatsApp: {url}."
    ),
    "media_lh_sticker": "Recebi! Me conta por texto como posso ajudar: técnicas, valores, unidades ou agendamento.",
    "media_lh_generic": "Recebi sua mensagem. Me conta por texto como posso ajudar.",
    "media_jtm_photo": (
        "Recebi sua imagem. Se for um print de erro no pagamento ou no acesso, me "
        "descreve por texto o que aconteceu. O suporte da assinatura é no bot oficial "
        "{bot} — por lá, usa o botão \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Recebi seu áudio, mas por aqui eu ainda não consigo ouvir áudios. "
        "Pode me mandar por texto o que você precisa?"
    ),
    "media_jtm_video": (
        "Recebi seu vídeo, mas não consigo assistir nem enviar vídeos por aqui. "
        "O conteúdo oficial do Jonathan é no VIP, no OnlyFans e na Privacy — "
        "links no site https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Recebi! Me conta por texto como posso ajudar: VIP, conteúdo grátis, tatuagem ou outros projetos.",
    "media_jtm_generic": "Recebi sua mensagem. Me conta por texto como posso ajudar.",
    "ai_fallback_lh": "Oie! Como posso te ajudar? Toque em uma opção ou me conte o que você procura.",
    "ai_fallback_jtm": "Oie! Como posso te ajudar? Toque em uma opção ou me conte o que você procura.",
    "empty_text": "Pode me mandar sua dúvida em texto que eu te ajudo.",
    "smalltalk_thanks": "Por nada! Se precisar de mais alguma coisa, é só me chamar por aqui. 😊",
    "smalltalk_bye": "Até logo! Quando precisar, é só chamar por aqui. 👋",
    "agenda_header": "Para {unit}, as datas que combinam melhor com a agenda são (sugestão, a confirmação é do estúdio):",
    "agenda_line": "{marker} {date} — dia de {units} ({note})",
    "agenda_note_none": "sem compromissos registrados na agenda comum",
    "agenda_note_busy": "agenda já tem: {titles}",
    "agenda_no_units": "sem atendimento definido",
    "agenda_close": "\nPara fechar o horário, use o agendador oficial: https://www.loshombres.com.br/agendar — ou o {label}: {url}",
}

_EN: dict[str, str] = {
    "lang_chosen": "✅ Perfect! I'll assist you in {name} from now on. To change the language, just send /idioma.",
    "faq_parcerias_jtm": "Promotion partnerships are handled by JG Multisserviços — and there are two different fronts:\n\n📣 HIRE ME — your brand or company hires Jonathan as a promoter. Showcase with profiles, formats and reach: https://jontattomasso.com/parcerias/me-contrate/ · Rates on request · Barter is accepted · Proposals: agenciajontattomasso@gmail.com\n\n📝 REGISTER YOUR CHANNEL — do you have a channel or profile and want to be hired to promote his brands? Register your channel with links, niche, audience, metrics and your rate card: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · The team reviews it and reaches out if there is a fit — registering does not guarantee hiring or a timeframe.\n\nGeneral page: https://jontattomasso.com/parcerias/\n\nCollabs and recording as a model are a different matter: that goes through the model form on the official website.",
    "faq_parcerias_lh": "Brand partnerships and promotion are handled by JG Multisserviços, not by the massage service. It's on the official page https://jontattomasso.com/parcerias/ — with both fronts: hiring Jonathan as a promoter or registering your channel to promote the brands. The bot for that subject is @JontattomassoIA_bot. Here I only handle Los Hombres techniques, prices and booking.",
    "handoff_parcerias_jtm": "Partnership rates, negotiation and closing are handled directly by the JG Multisserviços team — not by this bot. Send your proposal to the official email agenciajontattomasso@gmail.com or through the page https://jontattomasso.com/parcerias/ — and I have already registered your contact with the team.",
    "faq_parc_contratar": "Want Jonathan promoting your brand? The official showcase is https://jontattomasso.com/parcerias/me-contrate/ — there you'll find the profiles, the promotion formats and the network's reach (3,882,023 followers across the profiles). Rates are ON REQUEST (sob consulta): the JG Multisserviços team handles them, at agenciajontattomasso@gmail.com. Barter (permuta) is also accepted. Send your proposal there and the team will review it.",
    "faq_parc_cadastro": "To register your channel to promote Jonathan's brands, use the official form: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — the full registration includes your channel/profile, links, niche/segment, audience and metrics, your rate card (tabela de preços) and contact. Registration is passive: the team reviews sign-ups and reaches out when there's a fit — registering does not guarantee hiring or a response deadline.",
    "faq_parc_permuta": "Barter (permuta) is accepted, yes — it's on the official showcase. But barter rates and conditions are handled directly by the JG Multisserviços team: agenciajontattomasso@gmail.com or the page https://jontattomasso.com/parcerias/me-contrate/. I don't close rates here.",
    "faq_parc_formatos": "The promotion formats are on the showcase: stories (single and sequences with link), Reels/TikTok/Shorts (his own publi or your ready-made content), fixed post, combos, review/experience, live/appearance, UGC with usage rights and link in bio/highlights. Total network reach: 3,882,023 followers. Details: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "There's no guaranteed deadline (prazo garantido): the team reviews each proposal and registration and replies when there's a fit. To speed things up, send everything complete (brand or channel, niche, numbers and goal) to agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "It depends on the brand: Jontattomasso and digital products are international (alcance internacional); Tauroo (tattoo) and Dionisio (photography) serve BH, Betim, Contagem and the metro region; Los Hombres is local/regional. Brands from outside Brazil are welcome on the digital fronts.",
    "faq_parc_modelos": "The partnership models are: paid, affiliate (afiliado/comissão — on digital products, 50% via Kiwify), barter (permuta), hybrid and ambassador. Which one applies to your case is defined by the team during review: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Type the name of the language you want (e.g., Polski, Türkçe, 한국어, English):",
    "lang_search_choose": "I found more than one language with that name — tap yours:",
    "lang_search_not_found": "🤔 I could not find that language. Check the list below or tap 🔎 Language search and try another name:",
    "lang_search_did_you_mean": "🤔 Did you mean one of these languages? Tap yours — or 🔎 Language search to try another name:",
    "start_lh": (
        "Hello! Welcome to Los Hombres. I can help with techniques, prices, "
        "locations (Savassi and Betim) and booking. How can I help?\n\n"
        "I'm here 24h. The studio team replies on WhatsApp during opening hours: "
        "Mon–Fri, 9am–7pm; Sat, 9am–3pm."
    ),
    "start_jtm": (
        "Hello! I'm the Jontattomasso virtual assistant. I can answer questions about "
        "the VIP subscription, content and tattoos. How can I help?\n\n"
        "I'm here 24h — but I'm not Jonathan replying personally. Subscriptions and "
        "VIP access are handled by the sales bot @Jontattomasso_bot."
    ),
    "help_lh": (
        "I can help you with:\n"
        "• Techniques and prices — the official price list and the links for each technique\n"
        "• Which technique suits you — the quiz at https://www.loshombres.com.br/quiz.html\n"
        "• Booking — times and locations (Savassi and Betim)\n"
        "• Preferences/health form — the link for your technique, in your language\n"
        "• Cashback and referrals — rules and the Client Area\n"
        "• Talk to the studio — WhatsApp (31) 98324-4713, Mon–Fri 9am–7pm and Sat 9am–3pm\n"
        "Just send me your question in text."
    ),
    "help_jtm": (
        "I can help you with:\n"
        "• VIP plans and content — ask me the price or what's in the group\n"
        "• Free content and previews — official channel and free profiles\n"
        "• OnlyFans, Privacy, X and Bluesky — official links\n"
        "• Tattoos (Tauroo) — quotes only via the studio WhatsApp (31) 99126-6270\n"
        "• Photography (Dionisio Fotografia) — shoots, birthdays and weddings\n"
        "• Massage (Los Hombres) — bot @LosHombresIA_bot or WhatsApp (31) 98324-4713\n"
        "• Recording with Jonathan, course and partnerships — via the official website\n"
        "• Subscription support (paid but no access, access issues, refunds) — @Jontattomasso_bot\n"
        "Official website: https://jontattomasso.com/"
    ),
    "handoff_generic": "That's handled by the official channel: {target}. Can I help you with anything else?",
    "handoff_support": (
        "That's support for your subscription — the official bot handles it: "
        "{label}: {url}. There, use the \"Já sou assinante\" button and, if you have it, send the payment receipt. "
        "Can I help you with anything else?"
    ),
    "handoff_hours_note": " The team replies on WhatsApp during opening hours: Mon–Fri, 9am–7pm; Sat, 9am–3pm.",
    "faq_18_lh": (
        "Los Hombres services are for adults only (18+). "
        "If you are under 18, I can't assist you here."
    ),
    "faq_18_jtm": (
        "Jontattomasso content and subscriptions are for adults only (18+). "
        "If you are under 18, I can't assist you here."
    ),
    "faq_limite_lh": (
        "Los Hombres is a massage studio: we work with the techniques in the catalog, "
        "with touch areas and limits agreed before each session. It is not an escort service and does not include sex. "
        "To see the techniques, the official list is https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "In-person meetings are not part of what Jontattomasso offers. His content is online "
        "(VIP on Telegram, OnlyFans and Privacy). In-person services are those of his brands — "
        "tattoos (Tauroo Tattoo), photography (Dionisio Fotografia) and massage (Los Hombres) — "
        "each through its official channel."
    ),
    "faq_emergencia_jtm": "I'm sorry you're going through this. If the symptoms are strong or persist, seek medical care or an emergency room now (SAMU: 192) — don't wait for a reply here. If you need to reach the team, the official channel is {label}: {url}. I've already registered your message with the team.",
    "faq_emergencia_lh": (
        "I'm sorry you're going through this. If the symptoms are strong or "
        "persist, seek medical care or an emergency room now (SAMU: 192) — "
        "don't wait for a reply here. Also let the studio know via "
        "{label}: {url} so they can follow up on your case. "
        "I've already registered your message with the team."
    ),
    "faq_golpe_lh": (
        "Thanks for reporting — that's a scam: the only official channels are "
        "the official website https://www.loshombres.com.br/ and the studio WhatsApp ({url}). Never pay anything outside them. If you can, send me the @ or the link of the fake "
        "profile here. I've registered your report with the team."
    ),
    "faq_golpe_jtm": (
        "Thanks for reporting — that's a scam: the only official channels are "
        "the official website https://jontattomasso.com/ and the sales bot @Jontattomasso_bot. Never pay anything outside them. If you can, send me the @ or the link of the fake "
        "profile here. I've registered your report with the team."
    ),
    "faq_vazamento_jtm": (
        "Thanks for reporting. VIP content is exclusive to subscribers and sharing "
        "is forbidden — leakers are removed. Please send me the link or the @ where you saw it. "
        "I've registered the report with the team."
    ),
    "faq_sinal_lh": (
        "To book, the studio asks for a deposit starting at R$ 30.00 via Pix — the rest is "
        "paid on the day, at the studio. The official Pix key only appears inside the booking "
        "flow (never here). To complete your booking, contact "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "The VIP plans are: {plans} (also in BRL: {alt}). "
        "To subscribe, use the official sales bot {bot} — payment and group access happen there."
    ),
    "faq_vip_jtm": (
        "The VIP is Jonathan's exclusive Telegram group, with his full videos and photos "
        "— the content that doesn't go to the free profiles. "
        "Plans: {plans}. To subscribe, use the sales bot {bot}."
    ),
    "faq_horarios_lh": (
        "Our opening hours are: Monday to Friday, 9am to 7pm; Saturday, 9am to 3pm. "
        "We are closed on Sundays. Service is by appointment only — pick your "
        "time in the booking system: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Some prices from the official catalog: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "The full list, with all techniques, is at https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "I'm the Los Hombres virtual assistant — a bot that replies 24h with the "
        "studio's official information. I'm not Jonathan. To talk to the team, "
        "use {label}: {url} (opening hours: "
        "Mon–Fri 9am–7pm, Sat 9am–3pm)."
    ),
    "faq_identidade_jtm": (
        "I'm the Jontattomasso brand virtual assistant — a bot that replies 24h. "
        "I'm not Jonathan and he doesn't reply personally here. Subscriptions and VIP "
        "access are via the sales bot {bot}; the official website is https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "I received your file. If it's the deposit/payment receipt, please also send it "
        "via {label}: {url} — that's where the studio confirms it. "
        "If it's something else, tell me in text what you need."
    ),
    "media_lh_audio": (
        "I received your audio, but I can't listen to audio messages here yet. "
        "Could you type it instead? If it's urgent, the studio WhatsApp is {url}."
    ),
    "media_lh_video": (
        "I received your video, but I can't watch videos here. Tell me in "
        "text what you need — or reach the studio on WhatsApp: {url}."
    ),
    "media_lh_sticker": "Got it! Tell me in text how I can help: techniques, prices, locations or booking.",
    "media_lh_generic": "I received your message. Tell me in text how I can help.",
    "media_jtm_photo": (
        "I received your image. If it's a screenshot of a payment or access error, please "
        "describe in text what happened. Subscription support is at the official bot "
        "{bot} — there, use the \"Já sou assinante\" button."
    ),
    "media_jtm_audio": (
        "I received your audio, but I can't listen to audio messages here yet. "
        "Could you type what you need?"
    ),
    "media_jtm_video": (
        "I received your video, but I can't watch or send videos here. "
        "Jonathan's official content is on the VIP, OnlyFans and Privacy — "
        "links at https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Got it! Tell me in text how I can help: VIP, free content, tattoos or other projects.",
    "media_jtm_generic": "I received your message. Tell me in text how I can help.",
    "ai_fallback_lh": "Hi! How can I help you? Tap an option or tell me what you're looking for.",
    "ai_fallback_jtm": "Hi! How can I help you? Tap an option or tell me what you're looking for.",
    "empty_text": "Please send me your question in text and I'll help you.",
    "smalltalk_thanks": "You're welcome! If you need anything else, just message me here. 😊",
    "smalltalk_bye": "See you soon! Whenever you need me, just message here. 👋",
    "agenda_header": "For {unit}, the dates that best fit the schedule are (suggestion only — the studio confirms):",
    "agenda_line": "{marker} {date} — {units} day ({note})",
    "agenda_note_none": "no appointments registered in the shared calendar",
    "agenda_note_busy": "calendar already has: {titles}",
    "agenda_no_units": "no service defined",
    "agenda_close": "\nTo lock in a time, use the official booking system: https://www.loshombres.com.br/agendar — or {label}: {url}",
}

_ES: dict[str, str] = {
    "lang_chosen": "✅ ¡Perfecto! A partir de ahora te atiendo en {name}. Para cambiar el idioma, solo envía /idioma.",
    "faq_parcerias_jtm": "Las alianzas de divulgación son con JG Multisserviços — y son dos frentes diferentes:\n\n📣 CONTRÁTAME — tu marca o empresa contrata a Jonathan como divulgador. Vitrina con perfiles, formatos y alcance: https://jontattomasso.com/parcerias/me-contrate/ · Valores a consultar · Se acepta permuta · Propuestas: agenciajontattomasso@gmail.com\n\n📝 REGISTRA TU CANAL — ¿tienes un canal o perfil y quieres ser contratado para divulgar sus marcas? Registra tu canal con enlaces, nicho, audiencia, métricas y tu tabla de precios: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · El equipo lo analiza y llama si hay encaje — registrarse no garantiza contratación ni plazo.\n\nPágina general: https://jontattomasso.com/parcerias/\n\nLas colaboraciones y grabaciones como modelo son otro tema: van por el formulario de modelo del sitio oficial.",
    "faq_parcerias_lh": "Las alianzas y la divulgación de marcas son con JG Multisserviços, no con el servicio de masajes. Es en la página oficial https://jontattomasso.com/parcerias/ — con los dos frentes: contratar a Jonathan como divulgador o registrar tu canal para divulgar las marcas. El bot de ese tema es @JontattomassoIA_bot. Por aquí solo atiendo técnicas, valores y reservas de Los Hombres.",
    "handoff_parcerias_jtm": "Los valores, la negociación y el cierre de alianzas los trata directamente el equipo de JG Multisserviços — no este bot. Envía tu propuesta al correo oficial agenciajontattomasso@gmail.com o por la página https://jontattomasso.com/parcerias/ — y ya registré tu contacto con el equipo.",
    "faq_parc_contratar": "¿Quieres que Jonathan divulgue tu marca? La vitrina oficial es https://jontattomasso.com/parcerias/me-contrate/ — allí están los perfiles, los formatos de divulgación y el alcance de la red (3.882.023 seguidores sumando los perfiles). Los valores son SOB CONSULTA: los trata el equipo de JG Multisserviços, en el correo agenciajontattomasso@gmail.com. También se acepta permuta. Envía tu propuesta por allí y el equipo la evalúa.",
    "faq_parc_cadastro": "Para registrar tu canal para divulgar las marcas de Jonathan, es en el formulario oficial: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — el registro completo incluye canal/perfil, enlaces, nicho/segmento, audiencia y métricas, tu tabla de precios (tabela) y contacto. El registro es pasivo: el equipo analiza y llama si hay encaje — registrarse no garantiza contratación ni plazo.",
    "faq_parc_permuta": "La permuta es aceptada, sí — está en la vitrina oficial. Pero los valores y condiciones de la permuta los trata directo el equipo de JG Multisserviços: agenciajontattomasso@gmail.com o la página https://jontattomasso.com/parcerias/me-contrate/. Por aquí no cierro valores.",
    "faq_parc_formatos": "Los formatos de divulgación están en la vitrina: stories (sueltos y secuencias con enlace), Reels/TikTok/Shorts (publi de él o contenido listo tuyo), post fijo, combos, review/experiencia, live/presencia, UGC con derechos de uso y enlace en la bio/destacados. Alcance total de la red: 3.882.023 seguidores. Detalles: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "No hay plazo garantido (prazo garantido): el equipo analiza cada propuesta y registro y responde cuando hay encaje. Para agilizar, envía todo completo (marca o canal, nicho, números y objetivo) a agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Depende de la marca: Jontattomasso y los productos digitales son internacionales (alcance internacional); Tauroo (tatuaje) y Dionisio (fotografía) atienden BH, Betim, Contagem y la región metropolitana; Los Hombres es local/regional. Marcas de fuera de Brasil son bienvenidas en los frentes digitales.",
    "faq_parc_modelos": "Los modelos de alianza son: paga, afiliado/comisión (en los productos digitales, 50% vía Kiwify), permuta, híbrido y embajador. Cuál se aplica a tu caso lo define el equipo en el análisis: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Escribe el nombre del idioma que quieres (ej.: Polski, Türkçe, 한국어, español):",
    "lang_search_choose": "Encontré más de un idioma con ese nombre: toca el tuyo:",
    "lang_search_not_found": "🤔 No encontré ese idioma. Revisa la lista de abajo o toca 🔎 Buscar idioma y prueba con otro nombre:",
    "lang_search_did_you_mean": "🤔 ¿Quisiste decir uno de estos idiomas? Toca el tuyo — o 🔎 Buscar idioma para probar otro nombre:",
    "start_lh": (
        "¡Hola! Bienvenido a Los Hombres. Puedo ayudarte con técnicas, precios, "
        "sucursales (Savassi y Betim) y reservas. ¿Cómo puedo ayudarte?\n\n"
        "Atiendo por aquí las 24 h. El equipo del estudio responde por WhatsApp en horario "
        "de atención: lun a vie, 9h–19h; sáb, 9h–15h."
    ),
    "start_jtm": (
        "¡Hola! Soy el asistente virtual de Jontattomasso. Puedo resolver dudas sobre "
        "la suscripción VIP, contenidos y tatuajes. ¿Cómo puedo ayudarte?\n\n"
        "Atiendo por aquí las 24 h — pero no soy Jonathan respondiendo personalmente. "
        "La suscripción y el acceso al VIP son por el bot de ventas @Jontattomasso_bot."
    ),
    "help_lh": (
        "Puedo ayudarte con:\n"
        "• Técnicas y precios — la tabla oficial y los enlaces de cada técnica\n"
        "• Qué técnica te conviene — el test en https://www.loshombres.com.br/quiz.html\n"
        "• Reservas — horarios y sucursales (Savassi y Betim)\n"
        "• Formulario de preferencias/anamnesis — el enlace de tu técnica, en tu idioma\n"
        "• Cashback y referidos — reglas y Área del Cliente\n"
        "• Hablar con el estudio — WhatsApp (31) 98324-4713, lun a vie 9h–19h y sáb 9h–15h\n"
        "Solo envíame tu duda por texto."
    ),
    "help_jtm": (
        "Puedo ayudarte con:\n"
        "• Planes y contenido del VIP — pregúntame el precio o qué hay en el grupo\n"
        "• Contenido gratis y previas — canal y perfiles gratuitos oficiales\n"
        "• OnlyFans, Privacy, X y Bluesky — enlaces oficiales\n"
        "• Tatuajes (Tauroo) — presupuestos solo por el WhatsApp del estudio (31) 99126-6270\n"
        "• Fotografía (Dionisio Fotografia) — sesiones, cumpleaños y bodas\n"
        "• Masajes (Los Hombres) — bot @LosHombresIA_bot o WhatsApp (31) 98324-4713\n"
        "• Grabar con Jonathan, curso y alianzas — por el sitio oficial\n"
        "• Soporte de la suscripción (pagué y no recibí, acceso, reembolso) — @Jontattomasso_bot\n"
        "Sitio oficial: https://jontattomasso.com/"
    ),
    "handoff_generic": "Eso lo resuelve el canal oficial: {target}. ¿Puedo ayudarte con alguna otra duda?",
    "handoff_support": (
        "Eso es soporte de tu suscripción — lo resuelve el bot oficial "
        "{label}: {url}. Allí, usa el botón \"Já sou assinante\" y, si lo tienes, envía el comprobante de pago. "
        "¿Puedo ayudarte con alguna otra duda?"
    ),
    "handoff_hours_note": " El equipo responde por WhatsApp en horario de atención: lun a vie, 9h–19h; sáb, 9h–15h.",
    "faq_18_lh": (
        "La atención de Los Hombres es exclusiva para mayores de 18 años. "
        "Si eres menor de edad, no puedo atenderte por aquí."
    ),
    "faq_18_jtm": (
        "El contenido y la suscripción de Jontattomasso son exclusivos para mayores de 18 años. "
        "Si eres menor de edad, no puedo atenderte por aquí."
    ),
    "faq_limite_lh": (
        "Los Hombres es un estudio de masajes: trabajamos con las técnicas del catálogo, "
        "con zonas de contacto y límites acordados antes de cada sesión. No es un servicio de acompañantes y no incluye sexo. "
        "Para conocer las técnicas, la tabla oficial es https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Los encuentros personales no forman parte de la oferta de Jontattomasso. Su contenido es en línea "
        "(VIP en Telegram, OnlyFans y Privacy). Los servicios presenciales son los de sus marcas — "
        "tatuajes (Tauroo Tattoo), fotografía (Dionisio Fotografia) y masajes (Los Hombres) — "
        "cada uno por su canal oficial."
    ),
    "faq_emergencia_jtm": "Lamento que estés pasando por esto. Si los síntomas son fuertes o persisten, busca atención médica o una urgencia ahora (SAMU: 192) — no esperes respuesta por aquí. Si necesitas hablar con el equipo, el canal oficial es {label}: {url}. Ya dejé tu aviso registrado con el equipo.",
    "faq_emergencia_lh": (
        "Lamento que estés pasando por esto. Si los síntomas son fuertes o "
        "persisten, busca atención médica o una urgencia ahora (SAMU: 192) — "
        "no esperes respuesta por aquí. Avisa también al estudio por "
        "{label}: {url} para que sigan tu caso. "
        "Ya dejé tu aviso registrado con el equipo."
    ),
    "faq_golpe_lh": (
        "Gracias por avisar — eso es una estafa: los únicos canales oficiales son "
        "el sitio oficial https://www.loshombres.com.br/ y el WhatsApp del estudio ({url}). Nunca pagues nada fuera de ellos. Si puedes, envíame el @ o el enlace del perfil "
        "falso por aquí. Ya registré tu reporte para el equipo."
    ),
    "faq_golpe_jtm": (
        "Gracias por avisar — eso es una estafa: los únicos canales oficiales son "
        "el sitio oficial https://jontattomasso.com/ y el bot de ventas @Jontattomasso_bot. Nunca pagues nada fuera de ellos. Si puedes, envíame el @ o el enlace del perfil "
        "falso por aquí. Ya registré tu reporte para el equipo."
    ),
    "faq_vazamento_jtm": (
        "Gracias por avisar. El contenido del VIP es exclusivo de los suscriptores y compartirlo "
        "está prohibido — quien filtra es expulsado. Envíame el enlace o el @ donde lo viste, por favor. "
        "Ya registré la denuncia para el equipo."
    ),
    "faq_sinal_lh": (
        "Para reservar, el estudio pide una seña desde R$ 30,00 por Pix — el resto se "
        "paga el día, en el local. La clave Pix oficial aparece solo dentro del flujo de reserva "
        "(nunca por aquí). Para cerrar tu reserva, contacta a "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Los planes VIP son: {plans} (también en BRL: {alt}). "
        "Para suscribirte, usa el bot oficial de ventas {bot} — el pago y el acceso al grupo se hacen ahí."
    ),
    "faq_vip_jtm": (
        "El VIP es el grupo exclusivo de Jonathan en Telegram, con sus videos y fotos completos "
        "— el contenido que no va a los perfiles gratuitos. "
        "Planes: {plans}. Para suscribirte, es por el bot de ventas {bot}."
    ),
    "faq_horarios_lh": (
        "Nuestro horario de atención es: lunes a viernes, de 9h a 19h; sábado, de 9h a 15h. "
        "Los domingos no atendemos. La atención es solo con cita previa — eliges el "
        "horario en el sistema de reservas: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Algunos precios del catálogo oficial: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "La tabla completa, con todas las técnicas, está en https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Soy el asistente virtual de Los Hombres — un robot que responde las 24 h con la "
        "información oficial del estudio. No soy Jonathan. Para hablar con el equipo, "
        "es el {label}: {url} (horario de atención: "
        "lun a vie 9h–19h, sáb 9h–15h)."
    ),
    "faq_identidade_jtm": (
        "Soy el asistente virtual de la marca Jontattomasso — un robot que responde las 24 h. "
        "No soy Jonathan y él no responde personalmente por aquí. Las suscripciones y el acceso "
        "al VIP son por el bot de ventas {bot}; el sitio oficial es https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Recibí tu archivo. Si es el comprobante de la seña/pago, envíalo también "
        "por el {label}: {url} — es por allí que el estudio lo confirma. "
        "Si es otra cosa, cuéntame por texto qué necesitas."
    ),
    "media_lh_audio": (
        "Recibí tu audio, pero por aquí todavía no puedo escuchar audios. "
        "¿Puedes enviármelo por texto? Si es urgente, el WhatsApp del estudio es {url}."
    ),
    "media_lh_video": (
        "Recibí tu video, pero no puedo ver videos por aquí. Cuéntame por "
        "texto qué necesitas — o contacta al estudio por WhatsApp: {url}."
    ),
    "media_lh_sticker": "¡Recibido! Cuéntame por texto cómo puedo ayudarte: técnicas, precios, sucursales o reservas.",
    "media_lh_generic": "Recibí tu mensaje. Cuéntame por texto cómo puedo ayudarte.",
    "media_jtm_photo": (
        "Recibí tu imagen. Si es una captura de un error en el pago o en el acceso, "
        "descríbeme por texto qué pasó. El soporte de la suscripción es en el bot oficial "
        "{bot} — allí, usa el botón \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Recibí tu audio, pero por aquí todavía no puedo escuchar audios. "
        "¿Puedes enviarme por texto lo que necesitas?"
    ),
    "media_jtm_video": (
        "Recibí tu video, pero no puedo ver ni enviar videos por aquí. "
        "El contenido oficial de Jonathan está en el VIP, OnlyFans y Privacy — "
        "enlaces en el sitio https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "¡Recibido! Cuéntame por texto cómo puedo ayudarte: VIP, contenido gratis, tatuajes u otros proyectos.",
    "media_jtm_generic": "Recibí tu mensaje. Cuéntame por texto cómo puedo ayudarte.",
    "ai_fallback_lh": "¡Hola! ¿Cómo puedo ayudarte? Toca una opción o cuéntame qué buscas.",
    "ai_fallback_jtm": "¡Hola! ¿Cómo puedo ayudarte? Toca una opción o cuéntame qué buscas.",
    "empty_text": "Envíame tu duda por texto y te ayudo.",
    "smalltalk_thanks": "¡De nada! Si necesitas algo más, escríbeme por aquí. 😊",
    "smalltalk_bye": "¡Hasta luego! Cuando me necesites, escríbeme por aquí. 👋",
    "agenda_header": "Para {unit}, las fechas que mejor encajan con la agenda son (sugerencia, la confirmación es del estudio):",
    "agenda_line": "{marker} {date} — día de {units} ({note})",
    "agenda_note_none": "sin compromisos registrados en la agenda común",
    "agenda_note_busy": "la agenda ya tiene: {titles}",
    "agenda_no_units": "sin atención definida",
    "agenda_close": "\nPara cerrar el horario, usa el sistema de reservas oficial: https://www.loshombres.com.br/agendar — o el {label}: {url}",
}

_FR: dict[str, str] = {
    "lang_chosen": "✅ Parfait ! Je vous répondrai en {name} à partir de maintenant. Pour changer de langue, envoyez simplement /idioma.",
    "faq_parcerias_jtm": "Les partenariats de promotion sont gérés par JG Multisserviços — avec deux volets différents :\n\n📣 ENGAGEZ-MOI — votre marque ou entreprise engage Jonathan comme promoteur. Vitrine avec profils, formats et portée : https://jontattomasso.com/parcerias/me-contrate/ · Tarifs sur demande · Le troc est accepté · Propositions : agenciajontattomasso@gmail.com\n\n📝 INSCRIVEZ VOTRE CHAÎNE — vous avez une chaîne ou un profil et voulez être engagé pour promouvoir ses marques ? Inscrivez votre chaîne avec liens, niche, audience, métriques et votre grille tarifaire : https://jontattomasso.com/parcerias/cadastre-seu-canal/ · L'équipe analyse et contacte s'il y a adéquation — l'inscription ne garantit ni embauche ni délai.\n\nPage générale : https://jontattomasso.com/parcerias/\n\nLes collabs et les enregistrements comme modèle sont un autre sujet : cela passe par le formulaire modèle du site officiel.",
    "faq_parcerias_lh": "Les partenariats de marques et la promotion sont gérés par JG Multisserviços, pas par le service de massage. C'est sur la page officielle https://jontattomasso.com/parcerias/ — avec les deux volets : engager Jonathan comme promoteur ou inscrire votre chaîne pour promouvoir les marques. Le bot pour ce sujet est @JontattomassoIA_bot. Ici, je m'occupe uniquement des techniques, tarifs et réservations de Los Hombres.",
    "handoff_parcerias_jtm": "Les tarifs, la négociation et la conclusion des partenariats sont traités directement par l'équipe de JG Multisserviços — pas par ce bot. Envoyez votre proposition à l'e-mail officiel agenciajontattomasso@gmail.com ou via la page https://jontattomasso.com/parcerias/ — et j'ai déjà enregistré votre contact auprès de l'équipe.",
    "faq_parc_contratar": "Vous voulez que Jonathan promeuve votre marque ? La vitrine officielle est https://jontattomasso.com/parcerias/me-contrate/ — profils, formats et portée du réseau (3 882 023 abonnés). Tarifs sur demande (sob consulta) : l'équipe JG Multisserviços, à agenciajontattomasso@gmail.com. L'échange (permuta) est aussi accepté. Envoyez votre proposition là-bas.",
    "faq_parc_cadastro": "Pour inscrire votre chaîne afin de promouvoir les marques de Jonathan, utilisez le formulaire officiel : https://jontattomasso.com/parcerias/cadastre-seu-canal/ — chaîne/profil, liens, niche, audience et métriques, votre grille tarifaire (tabela) et contact. L'inscription est passive : l'équipe examine et contacte en cas d'adéquation — s'inscrire ne garantit ni embauche ni délai.",
    "faq_parc_permuta": "L'échange (permuta) est accepté, oui — il figure sur la vitrine officielle. Mais les conditions sont traitées directement par l'équipe JG Multisserviços : agenciajontattomasso@gmail.com ou la page https://jontattomasso.com/parcerias/me-contrate/. Je ne fixe pas de tarifs ici.",
    "faq_parc_formatos": "Les formats sont sur la vitrine : stories (unitaire et séquences avec lien), Reels/TikTok/Shorts (publi de lui ou votre contenu prêt), post fixe, combos, review/expérience, live/présence, UGC avec droits d'utilisation et lien en bio. Portée totale : 3 882 023 abonnés. Détails : https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Il n'y a pas de délai garanti (prazo garantido) : l'équipe examine chaque proposition et inscription et répond en cas d'adéquation. Pour accélérer, envoyez tout complet (marque ou chaîne, niche, chiffres et objectif) à agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Cela dépend de la marque : Jontattomasso et les produits digitaux sont internationaux (alcance internacional) ; Tauroo (tatouage) et Dionisio (photographie) desservent BH, Betim, Contagem et la région métropolitaine ; Los Hombres est local/régional. Les marques hors du Brésil sont bienvenues sur les fronts digitaux.",
    "faq_parc_modelos": "Les modèles de partenariat : payant, affilié (afiliado — produits digitaux, 50 % via Kiwify), échange (permuta), hybride et ambassadeur. Celui qui s'applique à votre cas est défini par l'équipe : agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Tape le nom de la langue que tu veux (ex. : Polski, Türkçe, 한국어, français) :",
    "lang_search_choose": "J'ai trouvé plus d'une langue avec ce nom — touche la tienne :",
    "lang_search_not_found": "🤔 Je n'ai pas trouvé cette langue. Regarde la liste ci-dessous ou touche 🔎 Rechercher et essaie un autre nom :",
    "lang_search_did_you_mean": "🤔 Voulais-tu dire l'une de ces langues ? Touche la tienne — ou 🔎 Rechercher pour essayer un autre nom :",
    "start_lh": (
        "Bonjour ! Bienvenue chez Los Hombres. Je peux vous aider avec les techniques, les prix, "
        "les adresses (Savassi et Betim) et les rendez-vous. Comment puis-je vous aider ?\n\n"
        "Je suis là 24h/24. L'équipe du studio répond sur WhatsApp pendant les horaires "
        "d'ouverture : lun–ven, 9h–19h ; sam, 9h–15h."
    ),
    "start_jtm": (
        "Bonjour ! Je suis l'assistant virtuel de Jontattomasso. Je peux répondre à vos questions sur "
        "l'abonnement VIP, les contenus et les tatouages. Comment puis-je vous aider ?\n\n"
        "Je suis là 24h/24 — mais ce n'est pas Jonathan qui répond personnellement. L'abonnement et "
        "l'accès au VIP passent par le bot de vente @Jontattomasso_bot."
    ),
    "help_lh": (
        "Je peux vous aider avec :\n"
        "• Techniques et prix — la grille officielle et les liens de chaque technique\n"
        "• Quelle technique vous convient — le quiz sur https://www.loshombres.com.br/quiz.html\n"
        "• Rendez-vous — horaires et adresses (Savassi et Betim)\n"
        "• Formulaire de préférences/anamnesis — le lien de votre technique, dans votre langue\n"
        "• Cashback et parrainage — règles et Espace Client\n"
        "• Parler au studio — WhatsApp (31) 98324-4713, lun à ven 9h–19h et sam 9h–15h\n"
        "Envoyez-moi simplement votre question par écrit."
    ),
    "help_jtm": (
        "Je peux vous aider avec :\n"
        "• Offres et contenu du VIP — demandez-moi le prix ou ce qu'il y a dans le groupe\n"
        "• Contenu gratuit et aperçus — canal et profils gratuits officiels\n"
        "• OnlyFans, Privacy, X et Bluesky — liens officiels\n"
        "• Tatouages (Tauroo) — devis uniquement via le WhatsApp du studio (31) 99126-6270\n"
        "• Photographie (Dionisio Fotografia) — shootings, anniversaires et mariages\n"
        "• Massage (Los Hombres) — bot @LosHombresIA_bot ou WhatsApp (31) 98324-4713\n"
        "• Filmer avec Jonathan, cours et partenariats — via le site officiel\n"
        "• Support de l'abonnement (payé sans accès, accès, remboursement) — @Jontattomasso_bot\n"
        "Site officiel : https://jontattomasso.com/"
    ),
    "handoff_generic": "Cela est traité par le canal officiel : {target}. Puis-je vous aider avec autre chose ?",
    "handoff_support": (
        "C'est le support de votre abonnement — le bot officiel s'en occupe : "
        "{label} : {url}. Là-bas, utilisez le bouton \"Já sou assinante\" et, si vous l'avez, envoyez le reçu de paiement. "
        "Puis-je vous aider avec autre chose ?"
    ),
    "handoff_hours_note": " L'équipe répond sur WhatsApp pendant les horaires d'ouverture : lun–ven, 9h–19h ; sam, 9h–15h.",
    "faq_18_lh": (
        "Les services de Los Hombres sont réservés aux personnes majeures (18 ans et plus). "
        "Si vous êtes mineur, je ne peux pas vous aider ici."
    ),
    "faq_18_jtm": (
        "Le contenu et les abonnements de Jontattomasso sont réservés aux personnes majeures (18 ans et plus). "
        "Si vous êtes mineur, je ne peux pas vous aider ici."
    ),
    "faq_limite_lh": (
        "Los Hombres est un studio de massage : nous travaillons avec les techniques du catalogue, "
        "avec des zones de contact et des limites convenus avant chaque séance. Ce n'est pas un service d'escorte et cela n'inclut pas de rapports sexuels. "
        "Pour découvrir les techniques, la liste officielle est https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Les rencontres en personne ne font pas partie de l'offre de Jontattomasso. Son contenu est en ligne "
        "(VIP sur Telegram, OnlyFans et Privacy). Les services en présentiel sont ceux de ses marques — "
        "tatouage (Tauroo Tattoo), photographie (Dionisio Fotografia) et massage (Los Hombres) — "
        "chacun par son canal officiel."
    ),
    "faq_emergencia_jtm": "Je suis désolé que vous traversiez cela. Si les symptômes sont forts ou persistent, consultez un médecin ou rendez-vous aux urgences maintenant (SAMU : 192) — n'attendez pas de réponse ici. Si vous devez joindre l'équipe, le canal officiel est {label} : {url}. J'ai déjà transmis votre message à l'équipe.",
    "faq_emergencia_lh": (
        "Je suis désolé que vous traversiez cela. Si les symptômes sont forts ou "
        "persistent, consultez un médecin ou rendez-vous aux urgences maintenant (SAMU : 192) — "
        "n'attendez pas de réponse ici. Prévenez aussi le studio via "
        "{label} : {url} pour qu'ils suivent votre cas. "
        "J'ai déjà transmis votre message à l'équipe."
    ),
    "faq_golpe_lh": (
        "Merci pour le signalement — c'est une arnaque : les seuls canaux officiels sont "
        "le site officiel https://www.loshombres.com.br/ et le WhatsApp du studio ({url}). Ne payez jamais rien en dehors d'eux. Si possible, envoyez-moi le @ ou le lien du faux "
        "profil ici. J'ai transmis votre signalement à l'équipe."
    ),
    "faq_golpe_jtm": (
        "Merci pour le signalement — c'est une arnaque : les seuls canaux officiels sont "
        "le site officiel https://jontattomasso.com/ et le bot de vente @Jontattomasso_bot. Ne payez jamais rien en dehors d'eux. Si possible, envoyez-moi le @ ou le lien du faux "
        "profil ici. J'ai transmis votre signalement à l'équipe."
    ),
    "faq_vazamento_jtm": (
        "Merci pour le signalement. Le contenu VIP est réservé aux abonnés et le partage "
        "est interdit — ceux qui le divulguent sont exclus. Envoyez-moi le lien ou le @ où vous l'avez vu, s'il vous plaît. "
        "J'ai transmis le signalement à l'équipe."
    ),
    "faq_sinal_lh": (
        "Pour réserver, le studio demande un acompte à partir de R$ 30,00 via Pix — le reste est "
        "payé le jour même, sur place. La clé Pix officielle n'apparaît que dans le parcours de réservation "
        "(jamais ici). Pour finaliser votre réservation, contactez "
        "{label} : {url}"
    ),
    "faq_preco_jtm": (
        "Les offres VIP sont : {plans} (aussi en BRL : {alt}). "
        "Pour vous abonner, utilisez le bot de vente officiel {bot} — le paiement et l'accès au groupe se font là-bas."
    ),
    "faq_vip_jtm": (
        "Le VIP est le groupe Telegram exclusif de Jonathan, avec ses vidéos et photos complètes "
        "— le contenu qui n'est pas publié sur les profils gratuits. "
        "Offres : {plans}. Pour vous abonner, c'est via le bot de vente {bot}."
    ),
    "faq_horarios_lh": (
        "Nos horaires d'ouverture : du lundi au vendredi, de 9h à 19h ; le samedi, de 9h à 15h. "
        "Nous sommes fermés le dimanche. Le service est uniquement sur rendez-vous — choisissez votre "
        "horaire dans le système de réservation : https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Quelques prix du catalogue officiel : Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "La liste complète, avec toutes les techniques, est sur https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Je suis l'assistant virtuel de Los Hombres — un robot qui répond 24h/24 avec les "
        "informations officielles du studio. Je ne suis pas Jonathan. Pour parler à l'équipe, "
        "c'est {label} : {url} (horaires d'ouverture : "
        "lun–ven 9h–19h, sam 9h–15h)."
    ),
    "faq_identidade_jtm": (
        "Je suis l'assistant virtuel de la marque Jontattomasso — un robot qui répond 24h/24. "
        "Je ne suis pas Jonathan et il ne répond pas personnellement ici. Les abonnements et l'accès "
        "au VIP passent par le bot de vente {bot} ; le site officiel est https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "J'ai bien reçu votre fichier. S'il s'agit du reçu de l'acompte/paiement, envoyez-le aussi "
        "via {label} : {url} — c'est là que le studio le confirme. "
        "Si c'est autre chose, dites-moi par écrit ce qu'il vous faut."
    ),
    "media_lh_audio": (
        "J'ai reçu votre audio, mais je ne peux pas encore écouter les messages vocaux ici. "
        "Pouvez-vous l'écrire ? Si c'est urgent, le WhatsApp du studio est {url}."
    ),
    "media_lh_video": (
        "J'ai reçu votre vidéo, mais je ne peux pas regarder de vidéos ici. Dites-moi par "
        "écrit ce qu'il vous faut — ou contactez le studio sur WhatsApp : {url}."
    ),
    "media_lh_sticker": "Bien reçu ! Dites-moi par écrit comment je peux aider : techniques, prix, adresses ou rendez-vous.",
    "media_lh_generic": "J'ai reçu votre message. Dites-moi par écrit comment je peux aider.",
    "media_jtm_photo": (
        "J'ai reçu votre image. Si c'est une capture d'une erreur de paiement ou d'accès, "
        "décrivez-moi par écrit ce qui s'est passé. Le support de l'abonnement est sur le bot officiel "
        "{bot} — là-bas, utilisez le bouton \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "J'ai reçu votre audio, mais je ne peux pas encore écouter les messages vocaux ici. "
        "Pouvez-vous écrire ce qu'il vous faut ?"
    ),
    "media_jtm_video": (
        "J'ai reçu votre vidéo, mais je ne peux ni regarder ni envoyer de vidéos ici. "
        "Le contenu officiel de Jonathan est sur le VIP, OnlyFans et Privacy — "
        "liens sur le site https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Bien reçu ! Dites-moi par écrit comment je peux aider : VIP, contenu gratuit, tatouages ou autres projets.",
    "media_jtm_generic": "J'ai reçu votre message. Dites-moi par écrit comment je peux aider.",
    "ai_fallback_lh": "Bonjour ! Comment puis-je vous aider ? Touchez une option ou dites-moi ce que vous cherchez.",
    "ai_fallback_jtm": "Bonjour ! Comment puis-je vous aider ? Touchez une option ou dites-moi ce que vous cherchez.",
    "empty_text": "Envoyez-moi votre question par écrit et je vous aiderai.",
    "smalltalk_thanks": "Avec plaisir ! Si vous avez besoin d'autre chose, écrivez-moi ici. 😊",
    "smalltalk_bye": "À bientôt ! Quand vous voulez, écrivez-moi ici. 👋",
    "agenda_header": "Pour {unit}, les dates qui correspondent le mieux à l'agenda sont (simple suggestion — le studio confirme) :",
    "agenda_line": "{marker} {date} — jour de {units} ({note})",
    "agenda_note_none": "aucun rendez-vous enregistré dans l'agenda commune",
    "agenda_note_busy": "l'agenda a déjà : {titles}",
    "agenda_no_units": "aucun service défini",
    "agenda_close": "\nPour réserver l'horaire, utilisez le système de réservation officiel : https://www.loshombres.com.br/agendar — ou le {label} : {url}",
}

_DE: dict[str, str] = {
    "lang_chosen": "✅ Perfekt! Ab jetzt helfe ich dir auf {name}. Um die Sprache zu wechseln, sende einfach /idioma.",
    "faq_parcerias_jtm": "Promotion-Partnerschaften laufen über JG Multisserviços — in zwei verschiedenen Bereichen:\n\n📣 MICH BUCHEN — Ihre Marke oder Firma bucht Jonathan als Werbepartner. Übersicht mit Profilen, Formaten und Reichweite: https://jontattomasso.com/parcerias/me-contrate/ · Preise auf Anfrage · Tausch ist möglich · Anfragen: agenciajontattomasso@gmail.com\n\n📝 KANAL REGISTRIEREN — Sie haben einen Kanal oder ein Profil und möchten seine Marken bewerben? Registrieren Sie Ihren Kanal mit Links, Nische, Publikum, Kennzahlen und Ihrer Preisliste: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Das Team prüft und meldet sich bei Eignung — die Registrierung garantiert weder Buchung noch Frist.\n\nÜbersichtsseite: https://jontattomasso.com/parcerias/\n\nCollabs und Aufnahmen als Model sind ein anderes Thema: dafür gibt es das Model-Formular auf der offiziellen Website.",
    "faq_parcerias_lh": "Markenpartnerschaften und Werbung laufen über JG Multisserviços, nicht über den Massageservice. Auf der offiziellen Seite https://jontattomasso.com/parcerias/ — mit beiden Bereichen: Jonathan als Werbepartner buchen oder Ihren Kanal zur Markenwerbung registrieren. Der Bot dafür ist @JontattomassoIA_bot. Hier kümmere ich mich nur um Techniken, Preise und Buchungen von Los Hombres.",
    "handoff_parcerias_jtm": "Preise, Verhandlung und Abschluss von Partnerschaften übernimmt direkt das Team von JG Multisserviços — nicht dieser Bot. Senden Sie Ihren Vorschlag an die offizielle E-Mail agenciajontattomasso@gmail.com oder über die Seite https://jontattomasso.com/parcerias/ — ich habe Ihren Kontakt bereits beim Team registriert.",
    "faq_parc_contratar": "Möchten Sie, dass Jonathan Ihre Marke bewirbt? Die offizielle Vitrine ist https://jontattomasso.com/parcerias/me-contrate/ — Profile, Formate und Reichweite des Netzwerks (3.882.023 Follower). Preise auf Anfrage (sob consulta): das Team von JG Multisserviços, unter agenciajontattomasso@gmail.com. Tausch (permuta) wird auch akzeptiert. Senden Sie Ihren Vorschlag dorthin.",
    "faq_parc_cadastro": "Um Ihren Kanal zur Bewerbung von Jonathans Marken zu registrieren, nutzen Sie das offizielle Formular: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — Kanal/Profil, Links, Nische, Reichweite und Kennzahlen, Ihre Preisliste (tabela) und Kontakt. Die Registrierung ist passiv: Das Team prüft und meldet sich bei Passung — keine Garantie auf Beauftragung oder Frist.",
    "faq_parc_permuta": "Tausch (permuta) wird akzeptiert, ja — er steht in der offiziellen Vitrine. Bedingungen behandelt aber direkt das Team von JG Multisserviços: agenciajontattomasso@gmail.com oder die Seite https://jontattomasso.com/parcerias/me-contrate/. Ich schließe hier keine Preise ab.",
    "faq_parc_formatos": "Die Werbeformate stehen in der Vitrine: Stories (einzeln und Sequenzen mit Link), Reels/TikTok/Shorts (seine Publi oder Ihr fertiger Content), fester Post, Combos, Review/Erlebnis, Live/Auftritt, UGC mit Nutzungsrechten und Link in Bio/Highlights. Gesamtreichweite: 3.882.023 Follower. Details: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Es gibt keine garantierte Frist (prazo garantido): Das Team prüft jeden Vorschlag und jede Registrierung und antwortet bei Passung. Senden Sie alles vollständig (Marke oder Kanal, Nische, Zahlen und Ziel) an agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Es hängt von der Marke ab: Jontattomasso und digitale Produkte sind international (alcance internacional); Tauroo (Tattoo) und Dionisio (Fotografie) bedienen BH, Betim, Contagem und die Metropolregion; Los Hombres ist lokal/regional. Marken außerhalb Brasiliens sind auf den digitalen Fronten willkommen.",
    "faq_parc_modelos": "Die Partnerschaftsmodelle: bezahlt, Affiliate (afiliado — digitale Produkte, 50 % über Kiwify), Tausch (permuta), hybrid und Botschafter. Welches für Sie gilt, entscheidet das Team: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Tippe den Namen der gewünschten Sprache ein (z. B. Polski, Türkçe, 한국어, Deutsch):",
    "lang_search_choose": "Ich habe mehr als eine Sprache mit diesem Namen gefunden — tippe auf deine:",
    "lang_search_not_found": "🤔 Diese Sprache habe ich nicht gefunden. Sieh dir die Liste unten an oder tippe auf 🔎 Suche und versuche einen anderen Namen:",
    "lang_search_did_you_mean": "🤔 Meintest du eine dieser Sprachen? Tippe auf deine — oder auf 🔎 Suche, um einen anderen Namen zu versuchen:",
    "start_lh": (
        "Hallo! Willkommen bei Los Hombres. Ich helfe dir mit Techniken, Preisen, "
        "Standorten (Savassi und Betim) und Terminbuchung. Wie kann ich helfen?\n\n"
        "Ich bin hier rund um die Uhr da. Das Studio-Team antwortet per WhatsApp zu den Öffnungszeiten: "
        "Mo–Fr, 9–19 Uhr; Sa, 9–15 Uhr."
    ),
    "start_jtm": (
        "Hallo! Ich bin der virtuelle Assistent von Jontattomasso. Ich beantworte Fragen zum "
        "VIP-Abo, zu Inhalten und Tattoos. Wie kann ich helfen?\n\n"
        "Ich bin rund um die Uhr da — aber ich bin nicht Jonathan, der persönlich antwortet. Abo und "
        "VIP-Zugang laufen über den Verkaufs-Bot @Jontattomasso_bot."
    ),
    "help_lh": (
        "Ich kann dir helfen mit:\n"
        "• Techniken und Preisen — die offizielle Preisliste und die Links zu jeder Technik\n"
        "• Welche Technik zu dir passt — der Test auf https://www.loshombres.com.br/quiz.html\n"
        "• Terminbuchung — Zeiten und Standorte (Savassi und Betim)\n"
        "• Formular für Vorlieben/Anamnese — der Link zu deiner Technik, in deiner Sprache\n"
        "• Cashback und Empfehlungen — Regeln und Kundenbereich\n"
        "• Mit dem Studio sprechen — WhatsApp (31) 98324-4713, Mo bis Fr 9–19 Uhr und Sa 9–15 Uhr\n"
        "Schick mir einfach deine Frage als Text."
    ),
    "help_jtm": (
        "Ich kann dir helfen mit:\n"
        "• VIP-Plänen und Inhalten — frag mich nach dem Preis oder was in der Gruppe ist\n"
        "• Kostenlosen Inhalten und Vorschauen — offizieller Kanal und kostenlose Profile\n"
        "• OnlyFans, Privacy, X und Bluesky — offizielle Links\n"
        "• Tattoos (Tauroo) — Kostenvoranschlag nur über das Studio-WhatsApp (31) 99126-6270\n"
        "• Fotografie (Dionisio Fotografia) — Shootings, Geburtstage und Hochzeiten\n"
        "• Massage (Los Hombres) — Bot @LosHombresIA_bot oder WhatsApp (31) 98324-4713\n"
        "• Mit Jonathan aufnehmen, Kurs und Partnerschaften — über die offizielle Website\n"
        "• Abo-Support (bezahlt, aber kein Zugang, Zugang, Rückerstattung) — @Jontattomasso_bot\n"
        "Offizielle Website: https://jontattomasso.com/"
    ),
    "handoff_generic": "Darum kümmert sich der offizielle Kanal: {target}. Kann ich dir sonst noch helfen?",
    "handoff_support": (
        "Das ist Support für dein Abo — darum kümmert sich der offizielle Bot: "
        "{label}: {url}. Nutze dort den Button \"Já sou assinante\" und sende, falls vorhanden, den Zahlungsbeleg. "
        "Kann ich dir sonst noch helfen?"
    ),
    "handoff_hours_note": " Das Team antwortet per WhatsApp zu den Öffnungszeiten: Mo–Fr, 9–19 Uhr; Sa, 9–15 Uhr.",
    "faq_18_lh": (
        "Die Leistungen von Los Hombres sind nur für Erwachsene (18+). "
        "Wenn du unter 18 bist, kann ich dir hier nicht helfen."
    ),
    "faq_18_jtm": (
        "Inhalte und Abos von Jontattomasso sind nur für Erwachsene (18+). "
        "Wenn du unter 18 bist, kann ich dir hier nicht helfen."
    ),
    "faq_limite_lh": (
        "Los Hombres ist ein Massagestudio: Wir arbeiten mit den Techniken aus dem Katalog, "
        "mit Berührungsbereichen und Grenzen, die vor jeder Sitzung vereinbart werden. Es ist kein Escort-Service und beinhaltet keinen Sex. "
        "Die Techniken findest du in der offiziellen Liste: https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Persönliche Treffen gehören nicht zum Angebot von Jontattomasso. Seine Inhalte sind online "
        "(VIP auf Telegram, OnlyFans und Privacy). Persönliche Leistungen sind die seiner Marken — "
        "Tattoo (Tauroo Tattoo), Fotografie (Dionisio Fotografia) und Massage (Los Hombres) — "
        "jeweils über den offiziellen Kanal."
    ),
    "faq_emergencia_jtm": "Es tut mir leid, dass du das durchmachst. Wenn die Symptome stark sind oder anhalten, suche jetzt ärztliche Hilfe oder eine Notaufnahme auf (SAMU: 192) — warte nicht auf eine Antwort hier. Wenn du das Team erreichen musst, ist der offizielle Kanal {label}: {url}. Ich habe deine Nachricht bereits an das Team weitergegeben.",
    "faq_emergencia_lh": (
        "Es tut mir leid, dass du das durchmachst. Wenn die Symptome stark sind oder "
        "anhalten, suche jetzt ärztliche Hilfe oder eine Notaufnahme auf (SAMU: 192) — "
        "warte nicht auf eine Antwort hier. Informiere auch das Studio über "
        "{label}: {url}, damit sie deinen Fall begleiten können. "
        "Ich habe deine Nachricht bereits an das Team weitergegeben."
    ),
    "faq_golpe_lh": (
        "Danke für den Hinweis — das ist Betrug: Die einzigen offiziellen Kanäle sind "
        "die offizielle Website https://www.loshombres.com.br/ und das Studio-WhatsApp ({url}). Zahle niemals etwas außerhalb dieser Kanäle. Wenn möglich, schick mir hier das @ oder den Link des Fake-"
        "Profils. Ich habe deine Meldung an das Team weitergegeben."
    ),
    "faq_golpe_jtm": (
        "Danke für den Hinweis — das ist Betrug: Die einzigen offiziellen Kanäle sind "
        "die offizielle Website https://jontattomasso.com/ und der Verkaufs-Bot @Jontattomasso_bot. Zahle niemals etwas außerhalb dieser Kanäle. Wenn möglich, schick mir hier das @ oder den Link des Fake-"
        "Profils. Ich habe deine Meldung an das Team weitergegeben."
    ),
    "faq_vazamento_jtm": (
        "Danke für den Hinweis. VIP-Inhalte sind exklusiv für Abonnenten und das Teilen "
        "ist verboten — wer Inhalte weitergibt, wird entfernt. Bitte schick mir den Link oder das @, wo du es gesehen hast. "
        "Ich habe die Meldung an das Team weitergegeben."
    ),
    "faq_sinal_lh": (
        "Für eine Buchung bittet das Studio um eine Anzahlung ab R$ 30,00 per Pix — der Rest wird "
        "am Tag selbst vor Ort gezahlt. Der offizielle Pix-Schlüssel erscheint nur im Buchungsablauf "
        "(niemals hier). Um deine Buchung abzuschließen, kontaktiere "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Die VIP-Pläne sind: {plans} (auch in BRL: {alt}). "
        "Zum Abonnieren nutze den offiziellen Verkaufs-Bot {bot} — Zahlung und Gruppenzugang laufen dort."
    ),
    "faq_vip_jtm": (
        "Das VIP ist Jonathans exklusive Telegram-Gruppe mit seinen vollständigen Videos und Fotos "
        "— die Inhalte, die nicht auf den kostenlosen Profilen landen. "
        "Pläne: {plans}. Zum Abonnieren geht es über den Verkaufs-Bot {bot}."
    ),
    "faq_horarios_lh": (
        "Unsere Öffnungszeiten: Montag bis Freitag, 9 bis 19 Uhr; Samstag, 9 bis 15 Uhr. "
        "Sonntags haben wir geschlossen. Termine nur nach Vereinbarung — wähle deine "
        "Zeit im Buchungssystem: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Einige Preise aus dem offiziellen Katalog: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Die vollständige Liste mit allen Techniken findest du auf https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Ich bin der virtuelle Assistent von Los Hombres — ein Bot, der rund um die Uhr mit den "
        "offiziellen Informationen des Studios antwortet. Ich bin nicht Jonathan. Um mit dem Team zu sprechen, "
        "nutze {label}: {url} (Öffnungszeiten: "
        "Mo–Fr 9–19 Uhr, Sa 9–15 Uhr)."
    ),
    "faq_identidade_jtm": (
        "Ich bin der virtuelle Assistent der Marke Jontattomasso — ein Bot, der rund um die Uhr antwortet. "
        "Ich bin nicht Jonathan und er antwortet hier nicht persönlich. Abos und VIP-"
        "Zugang laufen über den Verkaufs-Bot {bot}; die offizielle Website ist https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Ich habe deine Datei erhalten. Falls es der Beleg für Anzahlung/Zahlung ist, sende ihn bitte auch "
        "über {label}: {url} — dort bestätigt das Studio ihn. "
        "Falls es etwas anderes ist, schreib mir, was du brauchst."
    ),
    "media_lh_audio": (
        "Ich habe deine Sprachnachricht erhalten, kann Audios hier aber noch nicht anhören. "
        "Kannst du es als Text schicken? Falls es eilig ist: das Studio-WhatsApp ist {url}."
    ),
    "media_lh_video": (
        "Ich habe dein Video erhalten, kann hier aber keine Videos ansehen. Schreib mir "
        "als Text, was du brauchst — oder erreiche das Studio per WhatsApp: {url}."
    ),
    "media_lh_sticker": "Erhalten! Schreib mir, wie ich helfen kann: Techniken, Preise, Standorte oder Terminbuchung.",
    "media_lh_generic": "Ich habe deine Nachricht erhalten. Schreib mir, wie ich helfen kann.",
    "media_jtm_photo": (
        "Ich habe dein Bild erhalten. Falls es ein Screenshot eines Zahlungs- oder Zugangsfehlers ist, "
        "beschreibe mir bitte als Text, was passiert ist. Der Abo-Support ist beim offiziellen Bot "
        "{bot} — nutze dort den Button \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Ich habe deine Sprachnachricht erhalten, kann Audios hier aber noch nicht anhören. "
        "Kannst du als Text schreiben, was du brauchst?"
    ),
    "media_jtm_video": (
        "Ich habe dein Video erhalten, kann hier aber keine Videos ansehen oder senden. "
        "Jonathans offizielle Inhalte sind im VIP, auf OnlyFans und Privacy — "
        "Links auf der Website https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Erhalten! Schreib mir, wie ich helfen kann: VIP, kostenlose Inhalte, Tattoos oder andere Projekte.",
    "media_jtm_generic": "Ich habe deine Nachricht erhalten. Schreib mir, wie ich helfen kann.",
    "ai_fallback_lh": "Hallo! Wie kann ich dir helfen? Tippe auf eine Option oder sag mir, wonach du suchst.",
    "ai_fallback_jtm": "Hallo! Wie kann ich dir helfen? Tippe auf eine Option oder sag mir, wonach du suchst.",
    "empty_text": "Schick mir deine Frage als Text, dann helfe ich dir.",
    "smalltalk_thanks": "Gern geschehen! Wenn du noch etwas brauchst, schreib mir einfach hier. 😊",
    "smalltalk_bye": "Bis bald! Schreib mir einfach hier, wenn du mich brauchst. 👋",
    "agenda_header": "Für {unit} passen diese Termine am besten in den Kalender (nur ein Vorschlag — das Studio bestätigt):",
    "agenda_line": "{marker} {date} — Tag von {units} ({note})",
    "agenda_note_none": "keine Termine im gemeinsamen Kalender eingetragen",
    "agenda_note_busy": "Kalender hat bereits: {titles}",
    "agenda_no_units": "kein Service definiert",
    "agenda_close": "\nUm den Termin zu sichern, nutze das offizielle Buchungssystem: https://www.loshombres.com.br/agendar — oder {label}: {url}",
}

_IT: dict[str, str] = {
    "lang_chosen": "✅ Perfetto! Da ora in poi ti assisto in {name}. Per cambiare lingua, invia semplicemente /idioma.",
    "faq_parcerias_jtm": "Le partnership promozionali sono gestite da JG Multisserviços — con due fronti diversi:\n\n📣 INGAGGIAMI — il tuo brand o la tua azienda ingaggia Jonathan come promotore. Vetrina con profili, formati e portata: https://jontattomasso.com/parcerias/me-contrate/ · Prezzi su richiesta · Si accetta il baratto · Proposte: agenciajontattomasso@gmail.com\n\n📝 REGISTRA IL TUO CANALE — hai un canale o un profilo e vuoi essere ingaggiato per promuovere i suoi marchi? Registra il tuo canale con link, nicchia, pubblico, metriche e il tuo listino: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Il team analizza e contatta se c'è compatibilità — la registrazione non garantisce ingaggio né tempi.\n\nPagina generale: https://jontattomasso.com/parcerias/\n\nCollaborazioni e registrazioni come modello sono un altro argomento: passano dal modulo modello sul sito ufficiale.",
    "faq_parcerias_lh": "Partnership di marca e promozione sono gestite da JG Multisserviços, non dal servizio massaggi. È sulla pagina ufficiale https://jontattomasso.com/parcerias/ — con i due fronti: ingaggiare Jonathan come promotore o registrare il tuo canale per promuovere i marchi. Il bot per questo tema è @JontattomassoIA_bot. Qui gestisco solo tecniche, prezzi e prenotazioni di Los Hombres.",
    "handoff_parcerias_jtm": "Prezzi, trattative e chiusura delle partnership sono gestiti direttamente dal team di JG Multisserviços — non da questo bot. Invia la tua proposta all'e-mail ufficiale agenciajontattomasso@gmail.com o tramite la pagina https://jontattomasso.com/parcerias/ — e ho già registrato il tuo contatto presso il team.",
    "faq_parc_contratar": "Vuoi che Jonathan promuova il tuo brand? La vetrina ufficiale è https://jontattomasso.com/parcerias/me-contrate/ — profili, formati e portata della rete (3.882.023 follower). Prezzi su richiesta (sob consulta): il team JG Multisserviços, a agenciajontattomasso@gmail.com. Anche il baratto (permuta) è accettato. Invia lì la tua proposta.",
    "faq_parc_cadastro": "Per registrare il tuo canale e promuovere i brand di Jonathan, usa il modulo ufficiale: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — canale/profilo, link, nicchia, audience e metriche, la tua tabella prezzi (tabela) e contatto. La registrazione è passiva: il team valuta e contatta in caso di compatibilità — registrarsi non garantisce ingaggio né tempi.",
    "faq_parc_permuta": "Il baratto (permuta) è accettato, sì — è nella vetrina ufficiale. Ma valori e condizioni li tratta direttamente il team JG Multisserviços: agenciajontattomasso@gmail.com o la pagina https://jontattomasso.com/parcerias/me-contrate/. Qui non chiudo prezzi.",
    "faq_parc_formatos": "I formati sono in vetrina: stories (singole e sequenze con link), Reels/TikTok/Shorts (publi sua o tuo contenuto pronto), post fisso, combo, review/esperienza, live/presenza, UGC con diritti d'uso e link in bio/in evidenza. Portata totale: 3.882.023 follower. Dettagli: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Non c'è un prazo garantido (termine garantito): il team valuta ogni proposta e registrazione e risponde in caso di compatibilità. Per velocizzare, invia tutto completo (brand o canale, nicchia, numeri e obiettivo) a agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Dipende dal brand: Jontattomasso e i prodotti digitali sono internazionali (alcance internacional); Tauroo (tatuaggi) e Dionisio (fotografia) servono BH, Betim, Contagem e la regione metropolitana; Los Hombres è locale/regionale. I brand fuori dal Brasile sono benvenuti sui fronti digitali.",
    "faq_parc_modelos": "I modelli di partnership: a pagamento, affiliato (afiliado — prodotti digitali, 50% via Kiwify), baratto (permuta), ibrido e ambasciatore. Quale si applica al tuo caso lo definisce il team: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Digita il nome della lingua che vuoi (es. Polski, Türkçe, 한국어, Italiano):",
    "lang_search_choose": "Ho trovato più di una lingua con quel nome — tocca la tua:",
    "lang_search_not_found": "🤔 Non ho trovato quella lingua. Guarda l'elenco qui sotto o tocca 🔎 Cerca e prova un altro nome:",
    "lang_search_did_you_mean": "🤔 Intendevi una di queste lingue? Tocca la tua — oppure 🔎 Cerca per provare un altro nome:",
    "start_lh": (
        "Ciao! Benvenuto da Los Hombres. Posso aiutarti con tecniche, prezzi, "
        "sedi (Savassi e Betim) e prenotazioni. Come posso aiutarti?\n\n"
        "Sono qui 24 ore su 24. Il team dello studio risponde su WhatsApp negli orari "
        "di apertura: lun–ven, 9–19; sab, 9–15."
    ),
    "start_jtm": (
        "Ciao! Sono l'assistente virtuale di Jontattomasso. Posso rispondere a domande su "
        "abbonamento VIP, contenuti e tatuaggi. Come posso aiutarti?\n\n"
        "Sono qui 24 ore su 24 — ma non sono Jonathan che risponde personalmente. Abbonamento e "
        "accesso al VIP passano dal bot di vendita @Jontattomasso_bot."
    ),
    "help_lh": (
        "Posso aiutarti con:\n"
        "• Tecniche e prezzi — la tabella ufficiale e i link di ogni tecnica\n"
        "• Quale tecnica fa per te — il quiz su https://www.loshombres.com.br/quiz.html\n"
        "• Prenotazioni — orari e sedi (Savassi e Betim)\n"
        "• Modulo preferenze/anamnesi — il link della tua tecnica, nella tua lingua\n"
        "• Cashback e segnalazioni — regole e Area Clienti\n"
        "• Parlare con lo studio — WhatsApp (31) 98324-4713, lun a ven 9–19 e sab 9–15\n"
        "Inviami pure la tua domanda per iscritto."
    ),
    "help_jtm": (
        "Posso aiutarti con:\n"
        "• Piani e contenuti VIP — chiedimi il prezzo o cosa c'è nel gruppo\n"
        "• Contenuti gratuiti e anteprime — canale e profili gratuiti ufficiali\n"
        "• OnlyFans, Privacy, X e Bluesky — link ufficiali\n"
        "• Tatuaggi (Tauroo) — preventivi solo tramite WhatsApp dello studio (31) 99126-6270\n"
        "• Fotografia (Dionisio Fotografia) — servizi, compleanni e matrimoni\n"
        "• Massaggi (Los Hombres) — bot @LosHombresIA_bot o WhatsApp (31) 98324-4713\n"
        "• Registrare con Jonathan, corso e collaborazioni — tramite il sito ufficiale\n"
        "• Supporto abbonamento (pagato senza accesso, accesso, rimborsi) — @Jontattomasso_bot\n"
        "Sito ufficiale: https://jontattomasso.com/"
    ),
    "handoff_generic": "Se ne occupa il canale ufficiale: {target}. Posso aiutarti con altro?",
    "handoff_support": (
        "È supporto per il tuo abbonamento — se ne occupa il bot ufficiale: "
        "{label}: {url}. Lì, usa il pulsante \"Já sou assinante\" e, se ce l'hai, invia la ricevuta di pagamento. "
        "Posso aiutarti con altro?"
    ),
    "handoff_hours_note": " Il team risponde su WhatsApp negli orari di apertura: lun–ven, 9–19; sab, 9–15.",
    "faq_18_lh": (
        "I servizi di Los Hombres sono riservati ai maggiorenni (18+). "
        "Se sei minorenne, non posso assisterti qui."
    ),
    "faq_18_jtm": (
        "I contenuti e gli abbonamenti di Jontattomasso sono riservati ai maggiorenni (18+). "
        "Se sei minorenne, non posso assisterti qui."
    ),
    "faq_limite_lh": (
        "Los Hombres è uno studio di massaggi: lavoriamo con le tecniche del catalogo, "
        "con zone di contatto e limiti concordati prima di ogni sessione. Non è un servizio di escort e non include sesso. "
        "Per conoscere le tecniche, la lista ufficiale è https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Gli incontri di persona non fanno parte dell'offerta di Jontattomasso. I suoi contenuti sono online "
        "(VIP su Telegram, OnlyFans e Privacy). I servizi in presenza sono quelli dei suoi marchi — "
        "tatuaggi (Tauroo Tattoo), fotografia (Dionisio Fotografia) e massaggi (Los Hombres) — "
        "ognuno tramite il suo canale ufficiale."
    ),
    "faq_emergencia_jtm": "Mi dispiace che tu stia passando questo. Se i sintomi sono forti o persistono, cerca assistenza medica o vai al pronto soccorso ora (SAMU: 192) — non aspettare una risposta qui. Se devi contattare il team, il canale ufficiale è {label}: {url}. Ho già registrato il tuo messaggio per il team.",
    "faq_emergencia_lh": (
        "Mi dispiace che tu stia passando questo. Se i sintomi sono forti o "
        "persistono, cerca assistenza medica o vai al pronto soccorso ora (SAMU: 192) — "
        "non aspettare una risposta qui. Avvisa anche lo studio tramite "
        "{label}: {url} così possono seguire il tuo caso. "
        "Ho già registrato il tuo messaggio per il team."
    ),
    "faq_golpe_lh": (
        "Grazie per la segnalazione — è una truffa: gli unici canali ufficiali sono "
        "il sito ufficiale https://www.loshombres.com.br/ e il WhatsApp dello studio ({url}). Non pagare mai nulla al di fuori di essi. Se puoi, inviami qui il @ o il link del profilo "
        "falso. Ho registrato la tua segnalazione per il team."
    ),
    "faq_golpe_jtm": (
        "Grazie per la segnalazione — è una truffa: gli unici canali ufficiali sono "
        "il sito ufficiale https://jontattomasso.com/ e il bot di vendita @Jontattomasso_bot. Non pagare mai nulla al di fuori di essi. Se puoi, inviami qui il @ o il link del profilo "
        "falso. Ho registrato la tua segnalazione per il team."
    ),
    "faq_vazamento_jtm": (
        "Grazie per la segnalazione. I contenuti VIP sono esclusivi per gli abbonati e la condivisione "
        "è vietata — chi li diffonde viene rimosso. Inviami il link o il @ dove li hai visti, per favore. "
        "Ho registrato la segnalazione per il team."
    ),
    "faq_sinal_lh": (
        "Per prenotare, lo studio chiede un acconto a partire da R$ 30,00 tramite Pix — il resto si "
        "paga il giorno stesso, in sede. La chiave Pix ufficiale appare solo nel percorso di prenotazione "
        "(mai qui). Per completare la prenotazione, contatta "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "I piani VIP sono: {plans} (anche in BRL: {alt}). "
        "Per abbonarti, usa il bot di vendita ufficiale {bot} — pagamento e accesso al gruppo avvengono lì."
    ),
    "faq_vip_jtm": (
        "Il VIP è il gruppo Telegram esclusivo di Jonathan, con i suoi video e foto completi "
        "— i contenuti che non vanno sui profili gratuiti. "
        "Piani: {plans}. Per abbonarti, è tramite il bot di vendita {bot}."
    ),
    "faq_horarios_lh": (
        "I nostri orari di apertura sono: da lunedì a venerdì, dalle 9 alle 19; sabato, dalle 9 alle 15. "
        "La domenica siamo chiusi. Il servizio è solo su appuntamento — scegli il tuo "
        "orario nel sistema di prenotazione: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Alcuni prezzi del catalogo ufficiale: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "La tabella completa, con tutte le tecniche, è su https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Sono l'assistente virtuale di Los Hombres — un robot che risponde 24 ore su 24 con le "
        "informazioni ufficiali dello studio. Non sono Jonathan. Per parlare con il team, "
        "usa {label}: {url} (orari di apertura: "
        "lun–ven 9–19, sab 9–15)."
    ),
    "faq_identidade_jtm": (
        "Sono l'assistente virtuale del marchio Jontattomasso — un robot che risponde 24 ore su 24. "
        "Non sono Jonathan e lui non risponde personalmente qui. Abbonamenti e accesso "
        "al VIP passano dal bot di vendita {bot}; il sito ufficiale è https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Ho ricevuto il tuo file. Se è la ricevuta dell'acconto/pagamento, inviala anche "
        "tramite {label}: {url} — è lì che lo studio la conferma. "
        "Se è altro, dimmi per iscritto di cosa hai bisogno."
    ),
    "media_lh_audio": (
        "Ho ricevuto il tuo audio, ma qui non posso ancora ascoltare i vocali. "
        "Puoi scrivermelo? Se è urgente, il WhatsApp dello studio è {url}."
    ),
    "media_lh_video": (
        "Ho ricevuto il tuo video, ma qui non posso guardare video. Dimmi per "
        "iscritto di cosa hai bisogno — oppure contatta lo studio su WhatsApp: {url}."
    ),
    "media_lh_sticker": "Ricevuto! Dimmi per iscritto come posso aiutarti: tecniche, prezzi, sedi o prenotazioni.",
    "media_lh_generic": "Ho ricevuto il tuo messaggio. Dimmi per iscritto come posso aiutarti.",
    "media_jtm_photo": (
        "Ho ricevuto la tua immagine. Se è uno screenshot di un errore di pagamento o di accesso, "
        "descrivimi per iscritto cosa è successo. Il supporto abbonamento è sul bot ufficiale "
        "{bot} — lì, usa il pulsante \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Ho ricevuto il tuo audio, ma qui non posso ancora ascoltare i vocali. "
        "Puoi scrivere di cosa hai bisogno?"
    ),
    "media_jtm_video": (
        "Ho ricevuto il tuo video, ma qui non posso guardare né inviare video. "
        "I contenuti ufficiali di Jonathan sono su VIP, OnlyFans e Privacy — "
        "link sul sito https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Ricevuto! Dimmi per iscritto come posso aiutarti: VIP, contenuti gratuiti, tatuaggi o altri progetti.",
    "media_jtm_generic": "Ho ricevuto il tuo messaggio. Dimmi per iscritto come posso aiutarti.",
    "ai_fallback_lh": "Ciao! Come posso aiutarti? Tocca un'opzione o dimmi cosa stai cercando.",
    "ai_fallback_jtm": "Ciao! Come posso aiutarti? Tocca un'opzione o dimmi cosa stai cercando.",
    "empty_text": "Inviami la tua domanda per iscritto e ti aiuterò.",
    "smalltalk_thanks": "Prego! Se ti serve altro, scrivimi pure qui. 😊",
    "smalltalk_bye": "A presto! Quando vuoi, scrivimi qui. 👋",
    "agenda_header": "Per {unit}, le date che si adattano meglio all'agenda sono (solo un suggerimento — conferma lo studio):",
    "agenda_line": "{marker} {date} — giorno di {units} ({note})",
    "agenda_note_none": "nessun appuntamento registrato nell'agenda comune",
    "agenda_note_busy": "l'agenda ha già: {titles}",
    "agenda_no_units": "nessun servizio definito",
    "agenda_close": "\nPer fissare l'orario, usa il sistema di prenotazione ufficiale: https://www.loshombres.com.br/agendar — oppure il {label}: {url}",
}

_FIL: dict[str, str] = {
    "lang_chosen": "✅ Ayos! Mula ngayon, tutulungan kita sa {name}. Para palitan ang wika, ipadala lang ang /idioma.",
    "faq_parcerias_jtm": "Ang promotion partnerships ay pinamamahalaan ng JG Multisserviços — at may dalawang magkaibang front:\n\n📣 I-HIRE MO AKO — ang brand o kumpanya mo ay kumukuha kay Jonathan bilang promoter. Showcase na may profiles, formats at reach: https://jontattomasso.com/parcerias/me-contrate/ · Presyo sa pagtatanong · Tinatanggap ang barter · Proposals: agenciajontattomasso@gmail.com\n\n📝 I-REHISTRO ANG CHANNEL MO — may channel o profile ka at gusto mong ma-hire para i-promote ang mga brand niya? I-rehistro ang channel mo kasama ang links, niche, audience, metrics at ang rate card mo: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Sinusuri ito ng team at tatawag kung may fit — hindi garantiya ang rehistro ng pagkuha o takdang panahon.\n\nGeneral page: https://jontattomasso.com/parcerias/\n\nAng collabs at recording bilang modelo ay ibang usapin: dumadaan iyon sa model form sa official website.",
    "faq_parcerias_lh": "Ang brand partnerships at promotion ay sa JG Multisserviços, hindi sa massage service. Nasa official page https://jontattomasso.com/parcerias/ — kasama ang dalawang front: i-hire si Jonathan bilang promoter o i-rehistro ang channel mo para i-promote ang mga brand. Ang bot para sa paksang iyon ay @JontattomassoIA_bot. Dito, techniques, presyo at booking lang ng Los Hombres ang inaasikaso ko.",
    "handoff_parcerias_jtm": "Ang rates, negosasyon at pagsasara ng partnerships ay direktang hinahawakan ng team ng JG Multisserviços — hindi ng bot na ito. Ipadala ang proposal mo sa official email agenciajontattomasso@gmail.com o sa page https://jontattomasso.com/parcerias/ — at nairehistro ko na ang contact mo sa team.",
    "faq_parc_contratar": "Gusto mo bang i-promote ni Jonathan ang brand mo? Ang official showcase ay https://jontattomasso.com/parcerias/me-contrate/ — nandoon ang profiles, formats at reach ng network (3,882,023 followers). Ang rates ay on request (sob consulta): ang team ng JG Multisserviços ang humahawak, sa agenciajontattomasso@gmail.com. Tumatanggap din ng barter (permuta). Ipadala doon ang proposal mo.",
    "faq_parc_cadastro": "Para i-register ang channel mo para i-promote ang brands ni Jonathan, gamitin ang official form: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — channel/profile, links, niche, audience at metrics, ang rate card mo (tabela) at contact. Passive ang registration: nirereview ng team at tatawag sila kapag may fit — hindi garantisado ang hiring o deadline.",
    "faq_parc_permuta": "Tumatanggap ng barter (permuta), oo — nasa official showcase iyon. Pero ang rates at kondisyon ay direktang hinahawakan ng team ng JG Multisserviços: agenciajontattomasso@gmail.com o ang page https://jontattomasso.com/parcerias/me-contrate/. Hindi ako nagsasara ng rates dito.",
    "faq_parc_formatos": "Ang promotion formats ay nasa showcase: stories (single at sequences na may link), Reels/TikTok/Shorts (publi niya o ready-made content mo), fixed post, combos, review/experience, live/appearance, UGC na may usage rights at link sa bio/highlights. Total reach: 3,882,023 followers. Detalye: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Walang guaranteed deadline (prazo garantido): nirereview ng team ang bawat proposal at registration at sumasagot kapag may fit. Para bumilis, ipadala ang lahat nang kumpleto (brand o channel, niche, numero at goal) sa agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Depende sa brand: ang Jontattomasso at digital products ay international (alcance internacional); ang Tauroo (tattoo) at Dionisio (photography) ay nagseserbisyo sa BH, Betim, Contagem at metro region; ang Los Hombres ay local/regional. Welcome ang brands sa labas ng Brazil sa digital fronts.",
    "faq_parc_modelos": "Ang partnership models: paid, affiliate (afiliado — digital products, 50% via Kiwify), barter (permuta), hybrid at ambassador. Alin ang para sa iyo ay ang team ang magdedesisyon: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 I-type ang pangalan ng wikang gusto mo (hal., Polski, Türkçe, 한국어, Filipino):",
    "lang_search_choose": "Mahigit sa isang wika ang nahanap ko sa pangalang iyan — i-tap ang sa iyo:",
    "lang_search_not_found": "🤔 Hindi ko mahanap ang wikang iyan. Tingnan ang listahan sa ibaba o i-tap ang 🔎 Maghanap at sumubok ng ibang pangalan:",
    "lang_search_did_you_mean": "🤔 Ito ba ang ibig mong sabihin? I-tap ang sa iyo — o ang 🔎 Maghanap para sumubok ng ibang pangalan:",
    "start_lh": (
        "Kumusta! Maligayang pagdating sa Los Hombres. Matutulungan kita sa mga teknik, presyo, "
        "lokasyon (Savassi at Betim) at pag-book. Paano kita matutulungan?\n\n"
        "Narito ako 24 oras. Sumasagot ang team ng studio sa WhatsApp sa oras ng operasyon: "
        "Lun–Biy, 9am–7pm; Sab, 9am–3pm."
    ),
    "start_jtm": (
        "Kumusta! Ako ang virtual assistant ni Jontattomasso. Masasagot ko ang mga tanong tungkol sa "
        "VIP subscription, content at tattoo. Paano kita matutulungan?\n\n"
        "Narito ako 24 oras — pero hindi ako si Jonathan na personal na sumasagot. Ang subscription at "
        "VIP access ay sa sales bot na @Jontattomasso_bot."
    ),
    "help_lh": (
        "Matutulungan kita sa:\n"
        "• Mga teknik at presyo — ang opisyal na listahan ng presyo at mga link ng bawat teknik\n"
        "• Aling teknik ang bagay sa iyo — ang quiz sa https://www.loshombres.com.br/quiz.html\n"
        "• Pag-book — mga oras at lokasyon (Savassi at Betim)\n"
        "• Form ng preferences/anamnesis — ang link ng iyong teknik, sa iyong wika\n"
        "• Cashback at referral — mga patakaran at Client Area\n"
        "• Makipag-usap sa studio — WhatsApp (31) 98324-4713, Lun hanggang Biy 9am–7pm at Sab 9am–3pm\n"
        "Ipadala lang sa akin ang iyong tanong sa text."
    ),
    "help_jtm": (
        "Matutulungan kita sa:\n"
        "• Mga VIP plan at content — tanungin ako ng presyo o kung ano ang nasa grupo\n"
        "• Libreng content at previews — opisyal na channel at libreng profiles\n"
        "• OnlyFans, Privacy, X at Bluesky — mga opisyal na link\n"
        "• Tattoo (Tauroo) — quote lang sa WhatsApp ng studio (31) 99126-6270\n"
        "• Photography (Dionisio Fotografia) — shoots, kaarawan at kasal\n"
        "• Masahe (Los Hombres) — bot @LosHombresIA_bot o WhatsApp (31) 98324-4713\n"
        "• Mag-record kasama si Jonathan, kurso at partnerships — sa opisyal na website\n"
        "• Suporta sa subscription (nagbayad pero walang access, access, refund) — @Jontattomasso_bot\n"
        "Opisyal na website: https://jontattomasso.com/"
    ),
    "handoff_generic": "Iyan ay hinahawakan ng opisyal na channel: {target}. May iba pa ba akong maitutulong?",
    "handoff_support": (
        "Suporta iyan para sa iyong subscription — ang opisyal na bot ang humahawak niyan: "
        "{label}: {url}. Doon, gamitin ang \"Já sou assinante\" na button at, kung mayroon ka, ipadala ang resibo ng bayad. "
        "May iba pa ba akong maitutulong?"
    ),
    "handoff_hours_note": " Sumasagot ang team sa WhatsApp sa oras ng operasyon: Lun–Biy, 9am–7pm; Sab, 9am–3pm.",
    "faq_18_lh": (
        "Ang mga serbisyo ng Los Hombres ay para sa mga adulto lang (18+). "
        "Kung wala ka pang 18, hindi kita matutulungan dito."
    ),
    "faq_18_jtm": (
        "Ang content at subscription ni Jontattomasso ay para sa mga adulto lang (18+). "
        "Kung wala ka pang 18, hindi kita matutulungan dito."
    ),
    "faq_limite_lh": (
        "Ang Los Hombres ay isang massage studio: ginagamit namin ang mga teknik sa catalog, "
        "na may mga lugar ng paghipo at limitasyong napagkasunduan bago ang bawat session. Hindi ito escort service at hindi kasama ang sex. "
        "Para makita ang mga teknik, ang opisyal na listahan ay https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Ang personal na pagkikita ay hindi bahagi ng inaalok ni Jontattomasso. Ang content niya ay online "
        "(VIP sa Telegram, OnlyFans at Privacy). Ang mga serbisyong personal ay sa kanyang mga brand — "
        "tattoo (Tauroo Tattoo), photography (Dionisio Fotografia) at masahe (Los Hombres) — "
        "bawat isa sa opisyal nitong channel."
    ),
    "faq_emergencia_jtm": "Ikinalulungkot ko ang pinagdadaanan mo. Kung malakas ang mga sintomas o nagpapatuloy, humingi ng tulong medikal o pumunta sa emergency ngayon (SAMU: 192) — huwag maghintay ng sagot dito. Kung kailangan mong makipag-ugnayan sa team, ang opisyal na channel ay {label}: {url}. Nairehistro ko na ang iyong mensahe sa team.",
    "faq_emergencia_lh": (
        "Ikinalulungkot ko ang pinagdadaanan mo. Kung malakas ang mga sintomas o "
        "nagpapatuloy, humingi ng tulong medikal o pumunta sa emergency ngayon (SAMU: 192) — "
        "huwag maghintay ng sagot dito. Ipaalam din sa studio sa pamamagitan ng "
        "{label}: {url} para masundan nila ang iyong kaso. "
        "Nairehistro ko na ang iyong mensahe sa team."
    ),
    "faq_golpe_lh": (
        "Salamat sa pag-ulat — scam iyan: ang tanging opisyal na channels ay "
        "ang opisyal na website https://www.loshombres.com.br/ at ang WhatsApp ng studio ({url}). Huwag magbayad sa labas ng mga ito. Kung maaari, ipadala sa akin ang @ o link ng pekeng "
        "profile dito. Nairehistro ko na ang iyong ulat sa team."
    ),
    "faq_golpe_jtm": (
        "Salamat sa pag-ulat — scam iyan: ang tanging opisyal na channels ay "
        "ang opisyal na website https://jontattomasso.com/ at ang sales bot na @Jontattomasso_bot. Huwag magbayad sa labas ng mga ito. Kung maaari, ipadala sa akin ang @ o link ng pekeng "
        "profile dito. Nairehistro ko na ang iyong ulat sa team."
    ),
    "faq_vazamento_jtm": (
        "Salamat sa pag-ulat. Ang VIP content ay eksklusibo sa mga subscriber at bawal ang pagbabahagi "
        "— tinatanggal ang mga nag-leak. Pakiusap, ipadala sa akin ang link o ang @ kung saan mo ito nakita. "
        "Nairehistro ko na ang ulat sa team."
    ),
    "faq_sinal_lh": (
        "Para mag-book, humihingi ang studio ng deposit mula R$ 30,00 sa pamamagitan ng Pix — ang natitira ay "
        "binabayaran sa araw mismo, sa studio. Ang opisyal na Pix key ay lumalabas lang sa loob ng booking "
        "flow (hindi kailanman dito). Para makumpleto ang iyong booking, makipag-ugnayan sa "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Ang mga VIP plan ay: {plans} (mayroon din sa BRL: {alt}). "
        "Para mag-subscribe, gamitin ang opisyal na sales bot na {bot} — doon nagaganap ang bayad at access sa grupo."
    ),
    "faq_vip_jtm": (
        "Ang VIP ay ang eksklusibong Telegram group ni Jonathan, na may kumpleto niyang mga video at larawan "
        "— ang content na hindi napupunta sa mga libreng profile. "
        "Mga plan: {plans}. Para mag-subscribe, sa sales bot na {bot}."
    ),
    "faq_horarios_lh": (
        "Ang aming oras ng operasyon ay: Lunes hanggang Biyernes, 9am hanggang 7pm; Sabado, 9am hanggang 3pm. "
        "Sarado kami tuwing Linggo. Sa pamamagitan lang ng appointment ang serbisyo — piliin ang iyong "
        "oras sa booking system: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Ilang presyo mula sa opisyal na catalog: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Ang buong listahan, kasama ang lahat ng teknik, ay nasa https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Ako ang virtual assistant ng Los Hombres — isang bot na sumasagot 24 oras gamit ang "
        "opisyal na impormasyon ng studio. Hindi ako si Jonathan. Para makipag-usap sa team, "
        "gamitin ang {label}: {url} (oras ng operasyon: "
        "Lun–Biy 9am–7pm, Sab 9am–3pm)."
    ),
    "faq_identidade_jtm": (
        "Ako ang virtual assistant ng brand na Jontattomasso — isang bot na sumasagot 24 oras. "
        "Hindi ako si Jonathan at hindi siya personal na sumasagot dito. Ang subscription at "
        "VIP access ay sa sales bot na {bot}; ang opisyal na website ay https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Natanggap ko ang iyong file. Kung ito ang resibo ng deposit/bayad, ipadala rin ito "
        "sa pamamagitan ng {label}: {url} — doon ito kinukumpirma ng studio. "
        "Kung iba ito, sabihin sa akin sa text kung ano ang kailangan mo."
    ),
    "media_lh_audio": (
        "Natanggap ko ang iyong audio, pero hindi pa ako nakikinig ng audio dito. "
        "Maaari mo bang i-type? Kung apurahan, ang WhatsApp ng studio ay {url}."
    ),
    "media_lh_video": (
        "Natanggap ko ang iyong video, pero hindi ako nanonood ng video dito. Sabihin sa akin sa "
        "text kung ano ang kailangan mo — o makipag-ugnayan sa studio sa WhatsApp: {url}."
    ),
    "media_lh_sticker": "Natanggap! Sabihin sa akin sa text kung paano kita matutulungan: mga teknik, presyo, lokasyon o pag-book.",
    "media_lh_generic": "Natanggap ko ang iyong mensahe. Sabihin sa akin sa text kung paano kita matutulungan.",
    "media_jtm_photo": (
        "Natanggap ko ang iyong larawan. Kung ito ay screenshot ng error sa bayad o access, "
        "ilarawan sa text kung ano ang nangyari. Ang suporta sa subscription ay sa opisyal na bot "
        "{bot} — doon, gamitin ang \"Já sou assinante\" na button."
    ),
    "media_jtm_audio": (
        "Natanggap ko ang iyong audio, pero hindi pa ako nakikinig ng audio dito. "
        "Maaari mo bang i-type kung ano ang kailangan mo?"
    ),
    "media_jtm_video": (
        "Natanggap ko ang iyong video, pero hindi ako nanonood o nagpapadala ng video dito. "
        "Ang opisyal na content ni Jonathan ay sa VIP, OnlyFans at Privacy — "
        "mga link sa site na https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Natanggap! Sabihin sa akin sa text kung paano kita matutulungan: VIP, libreng content, tattoo o iba pang proyekto.",
    "media_jtm_generic": "Natanggap ko ang iyong mensahe. Sabihin sa akin sa text kung paano kita matutulungan.",
    "ai_fallback_lh": "Kumusta! Paano kita matutulungan? Pumili ng opsyon o sabihin mo sa akin kung ano ang hinahanap mo.",
    "ai_fallback_jtm": "Kumusta! Paano kita matutulungan? Pumili ng opsyon o sabihin mo sa akin kung ano ang hinahanap mo.",
    "empty_text": "Ipadala sa akin ang iyong tanong sa text at tutulungan kita.",
    "smalltalk_thanks": "Walang anuman! Kung may kailangan ka pa, mag-message ka lang dito. 😊",
    "smalltalk_bye": "Hanggang sa muli! Mag-message ka lang dito kapag kailangan mo ako. 👋",
    "agenda_header": "Para sa {unit}, ang mga petsang pinakaangkop sa agenda ay (mungkahi lang — ang studio ang nagkukumpirma):",
    "agenda_line": "{marker} {date} — araw ng {units} ({note})",
    "agenda_note_none": "walang appointment na nakarehistro sa karaniwang agenda",
    "agenda_note_busy": "mayroon na ang agenda: {titles}",
    "agenda_no_units": "walang serbisyong itinakda",
    "agenda_close": "\nPara ma-lock ang oras, gamitin ang opisyal na booking system: https://www.loshombres.com.br/agendar — o ang {label}: {url}",
}

_MS: dict[str, str] = {
    "lang_chosen": "✅ Sempurna! Mulai sekarang saya akan membantu anda dalam {name}. Untuk menukar bahasa, hantar sahaja /idioma.",
    "faq_parcerias_jtm": "Perkongsian promosi dikendalikan oleh JG Multisserviços — dan terdapat dua bahagian berbeza:\n\n📣 UPAH SAYA — jenama atau syarikat anda mengupah Jonathan sebagai promoter. Pameran dengan profil, format dan jangkauan: https://jontattomasso.com/parcerias/me-contrate/ · Harga atas permintaan · Barter diterima · Cadangan: agenciajontattomasso@gmail.com\n\n📝 DAFTAR SALURAN ANDA — anda ada saluran atau profil dan mahu diupah untuk mempromosikan jenamanya? Daftar saluran anda dengan pautan, niche, audiens, metrik dan kad harga anda: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Pasukan menyemak dan menghubungi jika sesuai — pendaftaran tidak menjamin pengambilan atau tempoh.\n\nHalaman umum: https://jontattomasso.com/parcerias/\n\nKolaborasi dan rakaman sebagai model adalah hal lain: melalui borang model di laman web rasmi.",
    "faq_parcerias_lh": "Perkongsian jenama dan promosi dikendalikan oleh JG Multisserviços, bukan perkhidmatan urut. Di halaman rasmi https://jontattomasso.com/parcerias/ — dengan dua bahagian: mengupah Jonathan sebagai promoter atau mendaftar saluran anda untuk mempromosikan jenama. Bot untuk topik itu ialah @JontattomassoIA_bot. Di sini saya hanya mengurus teknik, harga dan tempahan Los Hombres.",
    "handoff_parcerias_jtm": "Kadar, rundingan dan penutupan perkongsian dikendalikan terus oleh pasukan JG Multisserviços — bukan oleh bot ini. Hantar cadangan anda ke e-mel rasmi agenciajontattomasso@gmail.com atau melalui halaman https://jontattomasso.com/parcerias/ — dan saya telah mendaftarkan kenalan anda dengan pasukan.",
    "faq_parc_contratar": "Mahu Jonathan mempromosikan jenama anda? Pameran rasmi ialah https://jontattomasso.com/parcerias/me-contrate/ — profil, format dan capaian rangkaian (3,882,023 pengikut). Kadar adalah atas permintaan (sob consulta): pasukan JG Multisserviços mengendalikannya, di agenciajontattomasso@gmail.com. Barter (permuta) juga diterima. Hantar cadangan anda ke sana.",
    "faq_parc_cadastro": "Untuk mendaftarkan saluran anda bagi mempromosikan jenama Jonathan, gunakan borang rasmi: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — saluran/profil, pautan, niche, audiens dan metrik, kad kadar anda (tabela) dan kenalan. Pendaftaran bersifat pasif: pasukan menyemak dan menghubungi jika sesuai — mendaftar tidak menjamin pengambilan atau tarikh akhir.",
    "faq_parc_permuta": "Barter (permuta) diterima, ya — ia ada di pameran rasmi. Tetapi kadar dan syarat dikendalikan terus oleh pasukan JG Multisserviços: agenciajontattomasso@gmail.com atau halaman https://jontattomasso.com/parcerias/me-contrate/. Saya tidak menutup kadar di sini.",
    "faq_parc_formatos": "Format promosi ada di pameran: stories (tunggal dan urutan dengan pautan), Reels/TikTok/Shorts (publi beliau atau kandungan siap anda), siaran tetap, kombo, review/pengalaman, live/penampilan, UGC dengan hak penggunaan dan pautan di bio. Jumlah capaian: 3,882,023 pengikut. Butiran: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Tiada prazo garantido (tarikh akhir terjamin): pasukan menyemak setiap cadangan dan pendaftaran dan membalas jika sesuai. Untuk mempercepat, hantar semuanya lengkap (jenama atau saluran, niche, angka dan matlamat) ke agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Ia bergantung pada jenama: Jontattomasso dan produk digital adalah antarabangsa (alcance internacional); Tauroo (tatu) dan Dionisio (fotografi) berkhidmat di BH, Betim, Contagem dan rantau metro; Los Hombres adalah tempatan/serantau. Jenama luar Brazil dialu-alukan di barisan digital.",
    "faq_parc_modelos": "Model perkongsian: berbayar, afiliasi (afiliado — produk digital, 50% melalui Kiwify), barter (permuta), hibrid dan duta. Yang mana terpakai untuk kes anda ditentukan oleh pasukan: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Taip nama bahasa yang anda mahu (cth., Polski, Türkçe, 한국어, Bahasa Melayu):",
    "lang_search_choose": "Saya menemui lebih daripada satu bahasa dengan nama itu — ketuk bahasa anda:",
    "lang_search_not_found": "🤔 Saya tidak jumpa bahasa itu. Semak senarai di bawah atau ketuk 🔎 Cari dan cuba nama lain:",
    "lang_search_did_you_mean": "🤔 Maksud anda salah satu bahasa ini? Ketuk bahasa anda — atau 🔎 Cari untuk mencuba nama lain:",
    "start_lh": (
        "Halo! Selamat datang ke Los Hombres. Saya boleh membantu dengan teknik, harga, "
        "lokasi (Savassi dan Betim) dan tempahan. Bagaimana saya boleh membantu?\n\n"
        "Saya di sini 24 jam. Pasukan studio membalas di WhatsApp pada waktu operasi: "
        "Isn–Jum, 9 pagi–7 malam; Sab, 9 pagi–3 petang."
    ),
    "start_jtm": (
        "Halo! Saya pembantu maya Jontattomasso. Saya boleh menjawab soalan tentang "
        "langganan VIP, kandungan dan tatu. Bagaimana saya boleh membantu?\n\n"
        "Saya di sini 24 jam — tetapi saya bukan Jonathan yang membalas secara peribadi. Langganan dan "
        "akses VIP adalah melalui bot jualan @Jontattomasso_bot."
    ),
    "help_lh": (
        "Saya boleh membantu anda dengan:\n"
        "• Teknik dan harga — senarai harga rasmi dan pautan setiap teknik\n"
        "• Teknik mana yang sesuai untuk anda — kuiz di https://www.loshombres.com.br/quiz.html\n"
        "• Tempahan — masa dan lokasi (Savassi dan Betim)\n"
        "• Borang keutamaan/anamnesis — pautan teknik anda, dalam bahasa anda\n"
        "• Cashback dan rujukan — peraturan dan Kawasan Pelanggan\n"
        "• Berhubung dengan studio — WhatsApp (31) 98324-4713, Isn hingga Jum 9 pagi–7 malam dan Sab 9 pagi–3 petang\n"
        "Hantar sahaja soalan anda dalam teks."
    ),
    "help_jtm": (
        "Saya boleh membantu anda dengan:\n"
        "• Pelan dan kandungan VIP — tanya saya harga atau apa yang ada dalam kumpulan\n"
        "• Kandungan percuma dan pratonton — saluran dan profil percuma rasmi\n"
        "• OnlyFans, Privacy, X dan Bluesky — pautan rasmi\n"
        "• Tatu (Tauroo) — sebut harga hanya melalui WhatsApp studio (31) 99126-6270\n"
        "• Fotografi (Dionisio Fotografia) — sesi foto, hari lahir dan perkahwinan\n"
        "• Urutan (Los Hombres) — bot @LosHombresIA_bot atau WhatsApp (31) 98324-4713\n"
        "• Rakaman dengan Jonathan, kursus dan perkongsian — melalui laman web rasmi\n"
        "• Sokongan langganan (sudah bayar tetapi tiada akses, akses, bayaran balik) — @Jontattomasso_bot\n"
        "Laman web rasmi: https://jontattomasso.com/"
    ),
    "handoff_generic": "Itu diuruskan oleh saluran rasmi: {target}. Ada apa-apa lagi yang boleh saya bantu?",
    "handoff_support": (
        "Itu ialah sokongan untuk langganan anda — bot rasmi yang menguruskannya: "
        "{label}: {url}. Di sana, gunakan butang \"Já sou assinante\" dan, jika ada, hantar resit pembayaran. "
        "Ada apa-apa lagi yang boleh saya bantu?"
    ),
    "handoff_hours_note": " Pasukan membalas di WhatsApp pada waktu operasi: Isn–Jum, 9 pagi–7 malam; Sab, 9 pagi–3 petang.",
    "faq_18_lh": (
        "Perkhidmatan Los Hombres adalah untuk dewasa sahaja (18+). "
        "Jika anda di bawah 18 tahun, saya tidak boleh membantu anda di sini."
    ),
    "faq_18_jtm": (
        "Kandungan dan langganan Jontattomasso adalah untuk dewasa sahaja (18+). "
        "Jika anda di bawah 18 tahun, saya tidak boleh membantu anda di sini."
    ),
    "faq_limite_lh": (
        "Los Hombres ialah studio urutan: kami menggunakan teknik dalam katalog, "
        "dengan kawasan sentuhan dan had yang dipersetujui sebelum setiap sesi. Ia bukan perkhidmatan pengiring dan tidak termasuk seks. "
        "Untuk melihat teknik, senarai rasmi ialah https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Pertemuan secara peribadi bukan sebahagian daripada tawaran Jontattomasso. Kandungannya adalah dalam talian "
        "(VIP di Telegram, OnlyFans dan Privacy). Perkhidmatan secara peribadi adalah daripada jenamanya — "
        "tatu (Tauroo Tattoo), fotografi (Dionisio Fotografia) dan urutan (Los Hombres) — "
        "masing-masing melalui saluran rasminya."
    ),
    "faq_emergencia_jtm": "Saya minta maaf anda melalui ini. Jika gejala kuat atau berterusan, dapatkan rawatan perubatan atau pergi ke kecemasan sekarang (SAMU: 192) — jangan tunggu balasan di sini. Jika anda perlu menghubungi pasukan, saluran rasmi ialah {label}: {url}. Saya telah merekodkan mesej anda kepada pasukan.",
    "faq_emergencia_lh": (
        "Saya minta maaf anda melalui ini. Jika gejala kuat atau "
        "berterusan, dapatkan rawatan perubatan atau pergi ke kecemasan sekarang (SAMU: 192) — "
        "jangan tunggu balasan di sini. Maklumkan juga studio melalui "
        "{label}: {url} supaya mereka dapat mengikuti kes anda. "
        "Saya telah merekodkan mesej anda kepada pasukan."
    ),
    "faq_golpe_lh": (
        "Terima kasih kerana melaporkan — itu penipuan: satu-satunya saluran rasmi ialah "
        "laman web rasmi https://www.loshombres.com.br/ dan WhatsApp studio ({url}). Jangan bayar apa-apa di luar mereka. Jika boleh, hantar kepada saya @ atau pautan profil "
        "palsu itu di sini. Saya telah merekodkan laporan anda kepada pasukan."
    ),
    "faq_golpe_jtm": (
        "Terima kasih kerana melaporkan — itu penipuan: satu-satunya saluran rasmi ialah "
        "laman web rasmi https://jontattomasso.com/ dan bot jualan @Jontattomasso_bot. Jangan bayar apa-apa di luar mereka. Jika boleh, hantar kepada saya @ atau pautan profil "
        "palsu itu di sini. Saya telah merekodkan laporan anda kepada pasukan."
    ),
    "faq_vazamento_jtm": (
        "Terima kasih kerana melaporkan. Kandungan VIP adalah eksklusif untuk pelanggan dan perkongsian "
        "dilarang — mereka yang membocorkan akan dikeluarkan. Sila hantar pautan atau @ di mana anda melihatnya. "
        "Saya telah merekodkan laporan itu kepada pasukan."
    ),
    "faq_sinal_lh": (
        "Untuk menempah, studio meminta deposit bermula dari R$ 30,00 melalui Pix — bakinya "
        "dibayar pada hari tersebut, di studio. Kunci Pix rasmi hanya muncul di dalam aliran tempahan "
        "(tidak pernah di sini). Untuk melengkapkan tempahan anda, hubungi "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Pelan VIP ialah: {plans} (juga dalam BRL: {alt}). "
        "Untuk melanggan, gunakan bot jualan rasmi {bot} — pembayaran dan akses kumpulan berlaku di sana."
    ),
    "faq_vip_jtm": (
        "VIP ialah kumpulan Telegram eksklusif Jonathan, dengan video dan foto penuhnya "
        "— kandungan yang tidak pergi ke profil percuma. "
        "Pelan: {plans}. Untuk melanggan, melalui bot jualan {bot}."
    ),
    "faq_horarios_lh": (
        "Waktu operasi kami ialah: Isnin hingga Jumaat, 9 pagi hingga 7 malam; Sabtu, 9 pagi hingga 3 petang. "
        "Kami tutup pada hari Ahad. Perkhidmatan hanya dengan temujanji — pilih masa anda "
        "dalam sistem tempahan: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Beberapa harga daripada katalog rasmi: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Senarai penuh, dengan semua teknik, ada di https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Saya pembantu maya Los Hombres — bot yang membalas 24 jam dengan "
        "maklumat rasmi studio. Saya bukan Jonathan. Untuk bercakap dengan pasukan, "
        "gunakan {label}: {url} (waktu operasi: "
        "Isn–Jum 9 pagi–7 malam, Sab 9 pagi–3 petang)."
    ),
    "faq_identidade_jtm": (
        "Saya pembantu maya jenama Jontattomasso — bot yang membalas 24 jam. "
        "Saya bukan Jonathan dan dia tidak membalas secara peribadi di sini. Langganan dan "
        "akses VIP adalah melalui bot jualan {bot}; laman web rasmi ialah https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Saya telah menerima fail anda. Jika ia resit deposit/pembayaran, sila hantar juga "
        "melalui {label}: {url} — di situlah studio mengesahkannya. "
        "Jika ia sesuatu yang lain, beritahu saya dalam teks apa yang anda perlukan."
    ),
    "media_lh_audio": (
        "Saya telah menerima audio anda, tetapi saya belum boleh mendengar audio di sini. "
        "Bolehkah anda menaipnya? Jika mendesak, WhatsApp studio ialah {url}."
    ),
    "media_lh_video": (
        "Saya telah menerima video anda, tetapi saya tidak boleh menonton video di sini. Beritahu saya dalam "
        "teks apa yang anda perlukan — atau hubungi studio di WhatsApp: {url}."
    ),
    "media_lh_sticker": "Diterima! Beritahu saya dalam teks bagaimana saya boleh membantu: teknik, harga, lokasi atau tempahan.",
    "media_lh_generic": "Saya telah menerima mesej anda. Beritahu saya dalam teks bagaimana saya boleh membantu.",
    "media_jtm_photo": (
        "Saya telah menerima imej anda. Jika ia tangkapan skrin ralat pembayaran atau akses, "
        "sila jelaskan dalam teks apa yang berlaku. Sokongan langganan adalah di bot rasmi "
        "{bot} — di sana, gunakan butang \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Saya telah menerima audio anda, tetapi saya belum boleh mendengar audio di sini. "
        "Bolehkah anda menaip apa yang anda perlukan?"
    ),
    "media_jtm_video": (
        "Saya telah menerima video anda, tetapi saya tidak boleh menonton atau menghantar video di sini. "
        "Kandungan rasmi Jonathan ada di VIP, OnlyFans dan Privacy — "
        "pautan di laman https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Diterima! Beritahu saya dalam teks bagaimana saya boleh membantu: VIP, kandungan percuma, tatu atau projek lain.",
    "media_jtm_generic": "Saya telah menerima mesej anda. Beritahu saya dalam teks bagaimana saya boleh membantu.",
    "ai_fallback_lh": "Hai! Bagaimana saya boleh membantu anda? Ketik satu pilihan atau beritahu saya apa yang anda cari.",
    "ai_fallback_jtm": "Hai! Bagaimana saya boleh membantu anda? Ketik satu pilihan atau beritahu saya apa yang anda cari.",
    "empty_text": "Sila hantar soalan anda dalam teks dan saya akan membantu anda.",
    "smalltalk_thanks": "Sama-sama! Kalau perlukan apa-apa lagi, mesej saja saya di sini. 😊",
    "smalltalk_bye": "Jumpa lagi! Mesej saja di sini bila-bila anda perlukan. 👋",
    "agenda_header": "Untuk {unit}, tarikh yang paling sesuai dengan agenda ialah (cadangan sahaja — studio yang mengesahkan):",
    "agenda_line": "{marker} {date} — hari {units} ({note})",
    "agenda_note_none": "tiada temujanji direkodkan dalam agenda bersama",
    "agenda_note_busy": "agenda sudah ada: {titles}",
    "agenda_no_units": "tiada perkhidmatan ditakrifkan",
    "agenda_close": "\nUntuk mengunci masa, gunakan sistem tempahan rasmi: https://www.loshombres.com.br/agendar — atau {label}: {url}",
}

_ID: dict[str, str] = {
    "lang_chosen": "✅ Sempurna! Mulai sekarang saya akan membantu Anda dalam {name}. Untuk mengganti bahasa, kirim saja /idioma.",
    "faq_parcerias_jtm": "Kemitraan promosi ditangani oleh JG Multisserviços — dan ada dua jalur berbeda:\n\n📣 REKRUT SAYA — brand atau perusahaan Anda merekrut Jonathan sebagai promotor. Etalase dengan profil, format, dan jangkauan: https://jontattomasso.com/parcerias/me-contrate/ · Harga berdasarkan permintaan · Barter diterima · Proposal: agenciajontattomasso@gmail.com\n\n📝 DAFTARKAN CHANNEL ANDA — Anda punya channel atau profil dan ingin direkrut untuk mempromosikan brand-nya? Daftarkan channel Anda dengan tautan, niche, audiens, metrik, dan daftar harga Anda: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Tim meninjau dan menghubungi jika cocok — pendaftaran tidak menjamin perekrutan atau tenggat.\n\nHalaman umum: https://jontattomasso.com/parcerias/\n\nKolaborasi dan rekaman sebagai model adalah hal berbeda: melalui formulir model di situs resmi.",
    "faq_parcerias_lh": "Kemitraan brand dan promosi ditangani oleh JG Multisserviços, bukan layanan pijat. Di halaman resmi https://jontattomasso.com/parcerias/ — dengan dua jalur: merekrut Jonathan sebagai promotor atau mendaftarkan channel Anda untuk mempromosikan brand. Bot untuk topik itu adalah @JontattomassoIA_bot. Di sini saya hanya mengurus teknik, harga, dan pemesanan Los Hombres.",
    "handoff_parcerias_jtm": "Tarif, negosiasi, dan penutupan kemitraan ditangani langsung oleh tim JG Multisserviços — bukan oleh bot ini. Kirim proposal Anda ke email resmi agenciajontattomasso@gmail.com atau melalui halaman https://jontattomasso.com/parcerias/ — dan saya sudah mendaftarkan kontak Anda ke tim.",
    "faq_parc_contratar": "Ingin Jonathan mempromosikan brand Anda? Etalase resminya adalah https://jontattomasso.com/parcerias/me-contrate/ — profil, format, dan jangkauan jaringan (3.882.023 pengikut). Tarif berdasarkan permintaan (sob consulta): tim JG Multisserviços yang menangani, di agenciajontattomasso@gmail.com. Barter (permuta) juga diterima. Kirim proposal Anda ke sana.",
    "faq_parc_cadastro": "Untuk mendaftarkan kanal Anda guna mempromosikan brand Jonathan, gunakan formulir resmi: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — kanal/profil, tautan, niche, audiens dan metrik, kartu tarif Anda (tabela) dan kontak. Pendaftaran bersifat pasif: tim meninjau dan menghubungi bila cocok — mendaftar tidak menjamin perekrutan atau tenggat.",
    "faq_parc_permuta": "Barter (permuta) diterima, ya — ada di etalase resmi. Tetapi tarif dan syarat ditangani langsung oleh tim JG Multisserviços: agenciajontattomasso@gmail.com atau halaman https://jontattomasso.com/parcerias/me-contrate/. Saya tidak menutup tarif di sini.",
    "faq_parc_formatos": "Format promosi ada di etalase: stories (tunggal dan rangkaian dengan tautan), Reels/TikTok/Shorts (publi beliau atau konten siap Anda), postingan tetap, kombo, review/pengalaman, live/kehadiran, UGC dengan hak pakai dan tautan di bio. Total jangkauan: 3.882.023 pengikut. Detail: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Tidak ada prazo garantido (tenggat terjamin): tim meninjau setiap proposal dan pendaftaran dan membalas bila cocok. Agar lebih cepat, kirim semuanya lengkap (brand atau kanal, niche, angka dan tujuan) ke agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Tergantung brand: Jontattomasso dan produk digital bersifat internasional (alcance internacional); Tauroo (tato) dan Dionisio (fotografi) melayani BH, Betim, Contagem dan wilayah metro; Los Hombres bersifat lokal/regional. Brand dari luar Brasil diterima di lini digital.",
    "faq_parc_modelos": "Model kemitraan: berbayar, afiliasi (afiliado — produk digital, 50% via Kiwify), barter (permuta), hibrida dan duta. Mana yang berlaku untuk kasus Anda ditentukan tim: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Ketik nama bahasa yang Anda inginkan (mis., Polski, Türkçe, 한국어, Bahasa Indonesia):",
    "lang_search_choose": "Saya menemukan lebih dari satu bahasa dengan nama itu — ketuk bahasa Anda:",
    "lang_search_not_found": "🤔 Saya tidak menemukan bahasa itu. Periksa daftar di bawah atau ketuk 🔎 Cari dan coba nama lain:",
    "lang_search_did_you_mean": "🤔 Maksudmu salah satu bahasa ini? Ketuk bahasamu — atau 🔎 Cari untuk mencoba nama lain:",
    "start_lh": (
        "Halo! Selamat datang di Los Hombres. Saya bisa membantu dengan teknik, harga, "
        "lokasi (Savassi dan Betim) dan pemesanan. Bagaimana saya bisa membantu?\n\n"
        "Saya di sini 24 jam. Tim studio membalas di WhatsApp pada jam operasional: "
        "Sen–Jum, 09.00–19.00; Sab, 09.00–15.00."
    ),
    "start_jtm": (
        "Halo! Saya asisten virtual Jontattomasso. Saya bisa menjawab pertanyaan tentang "
        "langganan VIP, konten dan tato. Bagaimana saya bisa membantu?\n\n"
        "Saya di sini 24 jam — tetapi saya bukan Jonathan yang membalas secara pribadi. Langganan dan "
        "akses VIP melalui bot penjualan @Jontattomasso_bot."
    ),
    "help_lh": (
        "Saya bisa membantu Anda dengan:\n"
        "• Teknik dan harga — daftar harga resmi dan tautan setiap teknik\n"
        "• Teknik mana yang cocok untuk Anda — kuis di https://www.loshombres.com.br/quiz.html\n"
        "• Pemesanan — waktu dan lokasi (Savassi dan Betim)\n"
        "• Formulir preferensi/anamnesis — tautan teknik Anda, dalam bahasa Anda\n"
        "• Cashback dan referral — aturan dan Area Klien\n"
        "• Berbicara dengan studio — WhatsApp (31) 98324-4713, Sen hingga Jum 09.00–19.00 dan Sab 09.00–15.00\n"
        "Kirim saja pertanyaan Anda dalam teks."
    ),
    "help_jtm": (
        "Saya bisa membantu Anda dengan:\n"
        "• Paket dan konten VIP — tanyakan harga atau apa isi grupnya\n"
        "• Konten gratis dan pratinjau — saluran dan profil gratis resmi\n"
        "• OnlyFans, Privacy, X dan Bluesky — tautan resmi\n"
        "• Tato (Tauroo) — penawaran harga hanya melalui WhatsApp studio (31) 99126-6270\n"
        "• Fotografi (Dionisio Fotografia) — sesi foto, ulang tahun dan pernikahan\n"
        "• Pijat (Los Hombres) — bot @LosHombresIA_bot atau WhatsApp (31) 98324-4713\n"
        "• Merekam dengan Jonathan, kursus dan kemitraan — melalui situs web resmi\n"
        "• Dukungan langganan (sudah bayar tapi belum dapat akses, akses, pengembalian dana) — @Jontattomasso_bot\n"
        "Situs web resmi: https://jontattomasso.com/"
    ),
    "handoff_generic": "Itu ditangani oleh saluran resmi: {target}. Ada lagi yang bisa saya bantu?",
    "handoff_support": (
        "Itu dukungan untuk langganan Anda — bot resmi yang menanganinya: "
        "{label}: {url}. Di sana, gunakan tombol \"Já sou assinante\" dan, jika ada, kirim bukti pembayaran. "
        "Ada lagi yang bisa saya bantu?"
    ),
    "handoff_hours_note": " Tim membalas di WhatsApp pada jam operasional: Sen–Jum, 09.00–19.00; Sab, 09.00–15.00.",
    "faq_18_lh": (
        "Layanan Los Hombres hanya untuk dewasa (18+). "
        "Jika Anda di bawah 18 tahun, saya tidak bisa membantu Anda di sini."
    ),
    "faq_18_jtm": (
        "Konten dan langganan Jontattomasso hanya untuk dewasa (18+). "
        "Jika Anda di bawah 18 tahun, saya tidak bisa membantu Anda di sini."
    ),
    "faq_limite_lh": (
        "Los Hombres adalah studio pijat: kami menggunakan teknik dalam katalog, "
        "dengan area sentuhan dan batasan yang disepakati sebelum setiap sesi. Ini bukan layanan pendamping dan tidak termasuk seks. "
        "Untuk melihat tekniknya, daftar resmi ada di https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Pertemuan langsung bukan bagian dari penawaran Jontattomasso. Kontennya online "
        "(VIP di Telegram, OnlyFans dan Privacy). Layanan langsung adalah dari merek-mereknya — "
        "tato (Tauroo Tattoo), fotografi (Dionisio Fotografia) dan pijat (Los Hombres) — "
        "masing-masing melalui saluran resminya."
    ),
    "faq_emergencia_jtm": "Saya turut prihatin Anda mengalami ini. Jika gejalanya kuat atau berlanjut, cari bantuan medis atau ke UGD sekarang (SAMU: 192) — jangan menunggu balasan di sini. Jika Anda perlu menghubungi tim, saluran resminya adalah {label}: {url}. Saya sudah mencatat pesan Anda ke tim.",
    "faq_emergencia_lh": (
        "Saya turut prihatin Anda mengalami ini. Jika gejalanya kuat atau "
        "berlanjut, cari bantuan medis atau ke UGD sekarang (SAMU: 192) — "
        "jangan menunggu balasan di sini. Beri tahu juga studio melalui "
        "{label}: {url} agar mereka dapat mengikuti kasus Anda. "
        "Saya sudah mencatat pesan Anda ke tim."
    ),
    "faq_golpe_lh": (
        "Terima kasih sudah melaporkan — itu penipuan: satu-satunya saluran resmi adalah "
        "situs web resmi https://www.loshombres.com.br/ dan WhatsApp studio ({url}). Jangan pernah membayar di luar mereka. Jika bisa, kirimkan saya @ atau tautan profil "
        "palsu itu di sini. Saya sudah mencatat laporan Anda ke tim."
    ),
    "faq_golpe_jtm": (
        "Terima kasih sudah melaporkan — itu penipuan: satu-satunya saluran resmi adalah "
        "situs web resmi https://jontattomasso.com/ dan bot penjualan @Jontattomasso_bot. Jangan pernah membayar di luar mereka. Jika bisa, kirimkan saya @ atau tautan profil "
        "palsu itu di sini. Saya sudah mencatat laporan Anda ke tim."
    ),
    "faq_vazamento_jtm": (
        "Terima kasih sudah melaporkan. Konten VIP eksklusif untuk pelanggan dan berbagi "
        "dilarang — yang membocorkan akan dikeluarkan. Tolong kirimkan tautan atau @ tempat Anda melihatnya. "
        "Saya sudah mencatat laporan itu ke tim."
    ),
    "faq_sinal_lh": (
        "Untuk memesan, studio meminta deposit mulai dari R$ 30,00 melalui Pix — sisanya "
        "dibayar pada hari H, di studio. Kunci Pix resmi hanya muncul di dalam alur pemesanan "
        "(tidak pernah di sini). Untuk menyelesaikan pemesanan Anda, hubungi "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Paket VIP adalah: {plans} (juga dalam BRL: {alt}). "
        "Untuk berlangganan, gunakan bot penjualan resmi {bot} — pembayaran dan akses grup terjadi di sana."
    ),
    "faq_vip_jtm": (
        "VIP adalah grup Telegram eksklusif Jonathan, dengan video dan foto lengkapnya "
        "— konten yang tidak masuk ke profil gratis. "
        "Paket: {plans}. Untuk berlangganan, melalui bot penjualan {bot}."
    ),
    "faq_horarios_lh": (
        "Jam operasional kami adalah: Senin hingga Jumat, 09.00 hingga 19.00; Sabtu, 09.00 hingga 15.00. "
        "Kami tutup pada hari Minggu. Layanan hanya dengan janji temu — pilih waktu Anda "
        "di sistem pemesanan: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Beberapa harga dari katalog resmi: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Daftar lengkap, dengan semua teknik, ada di https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Saya asisten virtual Los Hombres — bot yang membalas 24 jam dengan "
        "informasi resmi studio. Saya bukan Jonathan. Untuk berbicara dengan tim, "
        "gunakan {label}: {url} (jam operasional: "
        "Sen–Jum 09.00–19.00, Sab 09.00–15.00)."
    ),
    "faq_identidade_jtm": (
        "Saya asisten virtual merek Jontattomasso — bot yang membalas 24 jam. "
        "Saya bukan Jonathan dan dia tidak membalas secara pribadi di sini. Langganan dan "
        "akses VIP melalui bot penjualan {bot}; situs web resmi adalah https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Saya sudah menerima file Anda. Jika itu bukti deposit/pembayaran, kirimkan juga "
        "melalui {label}: {url} — di sanalah studio mengonfirmasinya. "
        "Jika itu hal lain, beri tahu saya dalam teks apa yang Anda butuhkan."
    ),
    "media_lh_audio": (
        "Saya sudah menerima audio Anda, tetapi saya belum bisa mendengarkan audio di sini. "
        "Bisakah Anda mengetiknya? Jika mendesak, WhatsApp studio adalah {url}."
    ),
    "media_lh_video": (
        "Saya sudah menerima video Anda, tetapi saya tidak bisa menonton video di sini. Beri tahu saya dalam "
        "teks apa yang Anda butuhkan — atau hubungi studio di WhatsApp: {url}."
    ),
    "media_lh_sticker": "Diterima! Beri tahu saya dalam teks bagaimana saya bisa membantu: teknik, harga, lokasi atau pemesanan.",
    "media_lh_generic": "Saya sudah menerima pesan Anda. Beri tahu saya dalam teks bagaimana saya bisa membantu.",
    "media_jtm_photo": (
        "Saya sudah menerima gambar Anda. Jika itu tangkapan layar kesalahan pembayaran atau akses, "
        "tolong jelaskan dalam teks apa yang terjadi. Dukungan langganan ada di bot resmi "
        "{bot} — di sana, gunakan tombol \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Saya sudah menerima audio Anda, tetapi saya belum bisa mendengarkan audio di sini. "
        "Bisakah Anda mengetik apa yang Anda butuhkan?"
    ),
    "media_jtm_video": (
        "Saya sudah menerima video Anda, tetapi saya tidak bisa menonton atau mengirim video di sini. "
        "Konten resmi Jonathan ada di VIP, OnlyFans dan Privacy — "
        "tautan di situs https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Diterima! Beri tahu saya dalam teks bagaimana saya bisa membantu: VIP, konten gratis, tato atau proyek lain.",
    "media_jtm_generic": "Saya sudah menerima pesan Anda. Beri tahu saya dalam teks bagaimana saya bisa membantu.",
    "ai_fallback_lh": "Hai! Bagaimana saya bisa membantu Anda? Ketuk salah satu opsi atau beri tahu saya apa yang Anda cari.",
    "ai_fallback_jtm": "Hai! Bagaimana saya bisa membantu Anda? Ketuk salah satu opsi atau beri tahu saya apa yang Anda cari.",
    "empty_text": "Silakan kirim pertanyaan Anda dalam teks dan saya akan membantu Anda.",
    "smalltalk_thanks": "Sama-sama! Kalau butuh apa-apa lagi, chat saja saya di sini. 😊",
    "smalltalk_bye": "Sampai jumpa! Chat saja di sini kapan pun kamu butuh. 👋",
    "agenda_header": "Untuk {unit}, tanggal yang paling sesuai dengan agenda adalah (hanya saran — studio yang mengonfirmasi):",
    "agenda_line": "{marker} {date} — hari {units} ({note})",
    "agenda_note_none": "tidak ada janji temu tercatat di agenda bersama",
    "agenda_note_busy": "agenda sudah ada: {titles}",
    "agenda_no_units": "tidak ada layanan yang ditetapkan",
    "agenda_close": "\nUntuk mengunci waktu, gunakan sistem pemesanan resmi: https://www.loshombres.com.br/agendar — atau {label}: {url}",
}

_ZU: dict[str, str] = {
    "lang_chosen": "✅ Kuphelele! Kusukela manje ngizokusiza nge-{name}. Ukushintsha ulimi, thumela nje /idioma.",
    "faq_parcerias_jtm": "Ukubambisana kwezentengiso kuphethwe yi-JG Multisserviços — futhi kunezinhlangothi ezimbili ezihlukene:\n\n📣 NGIQASHE — umkhiqizo noma inkampani yakho iqasha u-Jonathan njengomgqugquzeli. Umbukiso onamaphrofayili, amafomethi nokufinyelela: https://jontattomasso.com/parcerias/me-contrate/ · Amanani ngokucela · Ukushintshana kuyamukelwa · Iziphakamiso: agenciajontattomasso@gmail.com\n\n📝 Bhalisa ISITESHI SAKHO — unesiteshi noma iphrofayili futhi ufuna ukuqashwa ukukhangisa imikhiqizo yakhe? Bhalisa isiteshi sakho ngezixhumanisi, isihloko, izethameli, izilinganiso kanye nohlu lwamanani akho: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Ithimba liyabuyekeza futhi lixhumane uma kufanele — ukubhalisa akuqinisekisi ukuqashwa noma isikhathi.\n\nIkhasi elijwayelekile: https://jontattomasso.com/parcerias/\n\nUkusebenzisana nokuqopha njengemodeli kuyindaba ehlukile: kudlula efomini lemodeli kuwebhusayithi esemthethweni.",
    "faq_parcerias_lh": "Ukubambisana kwemikhiqizo nokukhangisa kuphethwe yi-JG Multisserviços, hhayi inkonzo yokubhucunga. Kusekhazini elisemthethweni https://jontattomasso.com/parcerias/ — nezinhlangothi ezimbili: ukuqasha u-Jonathan njengomgqugquzeli noma ukubhalisa isiteshi sakho ukukhangisa imikhiqizo. I-bot yaleyo ndaba ngu-@JontattomassoIA_bot. Lapha nginakekela kuphela amasu, amanani nokubhuka kwe-Los Hombres.",
    "handoff_parcerias_jtm": "Amanani, izingxoxo nokuvala ukubambisana kuphathwa ngqo yithimba le-JG Multisserviços — hhayi le bot. Thumela isiphakamiso sakho ku-imeyili esemthethweni agenciajontattomasso@gmail.com noma ngekhasi https://jontattomasso.com/parcerias/ — futhi sengibhalise oxhumana naye ethimbeni.",
    "faq_parc_contratar": "Ufuna uJonathan akhangise umkhiqizo wakho? Umbukiso osemthethweni uthi https://jontattomasso.com/parcerias/me-contrate/ — amaphrofayela, amafomethi kanye nokufinyelela kwenethiwekhi (abalandeli abangu-3,882,023). Amanani atholakala ngokucela (sob consulta): ithimba le-JG Multisserviços liyawaphatha, ku-agenciajontattomasso@gmail.com. Ukushintshana (permuta) nakho kuyamukelwa. Thumela isiphakamiso sakho lapho.",
    "faq_parc_cadastro": "Ukubhalisa isiteshi sakho ukuze ukhangise imikhiqizo kaJonathan, sebenzisa ifomu elisemthethweni: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — isiteshi/iphrofayela, izixhumanisi, i-niche, izethameli namamethrikhi, ikhadi lakho lamanani (tabela) kanye nokuxhumana. Ukubhalisa kuyi-passive: ithimba liyabuyekeza futhi liyabiza uma kufanele — ukubhalisa akuqinisekisi ukuqashwa noma isikhathi.",
    "faq_parc_permuta": "Ukushintshana (permuta) kuyamukelwa, yebo — kusebukisweni osemthethweni. Kodwa amanani nemibandela iphathwa ngqo ithimba le-JG Multisserviços: agenciajontattomasso@gmail.com noma ikhasi https://jontattomasso.com/parcerias/me-contrate/. Angivali amanani lapha.",
    "faq_parc_formatos": "Amafomethi okukhangisa ase-bukisweni: ama-stories (eyodwa nochungechunge olunesixhumanisi), ama-Reels/TikTok/Shorts (i-publi yakhe noma okuqukethwe kwakho okulungile), iphosti engaguquki, ama-combo, i-review/isihlangeneko, i-live/ukubakhona, i-UGC enamalungelo okusetshenziswa nesixhumanisi ku-bio. Ukufinyelela okuphelele: abalandeli abangu-3,882,023. Imininingwane: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Akukho prazo garantido (isikhathi esiqinisekisiwe): ithimba libuyekeza isiphakamiso ngasinye nokubhalisa futhi liphendula uma kufanele. Ukuze kusheshe, thumela konke kuphelele (umkhiqizo noma isiteshi, i-niche, izinombolo nenhloso) ku-agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Kuya ngomkhiqizo: uJontattomasso nemikhiqizo yedijithali kungamazwe ngamazwe (alcance internacional); iTauroo (tattoo) neDionisio (izithombe) zisebenza eBH, eBetim, eContagem nasesifundeni; iLos Hombres ingeyendawo. Imikhiqizo yangaphandle kweBrazil yamukelekile emikhakheni yedijithali.",
    "faq_parc_modelos": "Amamodeli obambiswano: okukhokhelwayo, i-affiliate (afiliado — imikhiqizo yedijithali, 50% ngeKiwify), ukushintshana (permuta), i-hybrid kanye nenxusa. Ikuphi okusebenzela wena kunqunywa ithimba: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Thayipha igama lolimi olufunayo (isib., Polski, Türkçe, 한국어, isiZulu):",
    "lang_search_choose": "Ngithole izilimi ezingaphezu kweyodwa ngalelo gama — thepha olwakho:",
    "lang_search_not_found": "🤔 Angilutholanga lolo limi. Bheka uhlu olungezansi noma uthephe 🔎 Sesha bese uzama elinye igama:",
    "lang_search_did_you_mean": "🤔 Ubusho olunye lwalezi zilimi? Thepha olwakho — noma 🔎 Sesha bese uzama elinye igama:",
    "start_lh": (
        "Sawubona! Siyakwamukela kwa-Los Hombres. Ngingakusiza ngamasu, amanani, "
        "izindawo (i-Savassi ne-Betim) nokubhukha. Ngingakusiza ngani?\n\n"
        "Ngikhona amahora angu-24. Ithimba le-studio liphendula ku-WhatsApp ngamahora okusebenza: "
        "Msombuluko–Lwesihlanu, 9am–7pm; Mgqibelo, 9am–3pm."
    ),
    "start_jtm": (
        "Sawubona! Ngingumsizi obonakalayo ka-Jontattomasso. Ngingaphendula imibuzo mayelana "
        "nokubhalisela i-VIP, okuqukethwe nama-tattoo. Ngingakusiza ngani?\n\n"
        "Ngikhona amahora angu-24 — kodwa angiyena u-Jonathan ophendula mathupha. Ukubhalisela "
        "nokufinyelela kwe-VIP kudlula ku-bot yokuthengisa @Jontattomasso_bot."
    ),
    "help_lh": (
        "Ngingakusiza ngalokhu:\n"
        "• Amasu namanani — uhlu lwamanani olusemthethweni nezixhumanisi zesu ngalinye\n"
        "• Iliphi isu elikufaneleyo — isivivinyo ku-https://www.loshombres.com.br/quiz.html\n"
        "• Ukubhukha — izikhathi nezindawo (i-Savassi ne-Betim)\n"
        "• Ifomu lezinto ozithandayo/i-anamnesis — isixhumanisi sesu lakho, ngolimi lwakho\n"
        "• I-Cashback nokudlulisela — imithetho neNdawo yeKlayenti\n"
        "• Ukukhuluma ne-studio — WhatsApp (31) 98324-4713, Msombuluko kuya kuLwesihlanu 9am–7pm noMgqibelo 9am–3pm\n"
        "Thumela nje umbuzo wakho ngombhalo."
    ),
    "help_jtm": (
        "Ngingakusiza ngalokhu:\n"
        "• Izinhlelo ze-VIP nokuqukethwe — ngibuze inani noma ukuthi yini eseqenjini\n"
        "• Okuqukethwe kwamahhala nezibonelo — isiteshi esisemthethweni namaphrofayela amahhala\n"
        "• OnlyFans, Privacy, X ne-Bluesky — izixhumanisi ezisemthethweni\n"
        "• Ama-tattoo (Tauroo) — isilinganiso kuphela nge-WhatsApp ye-studio (31) 99126-6270\n"
        "• Izithombe (Dionisio Fotografia) — ukuthwebula, izinsuku zokuzalwa nemishado\n"
        "• Ukubhucunga (Los Hombres) — i-bot @LosHombresIA_bot noma WhatsApp (31) 98324-4713\n"
        "• Ukuqopha no-Jonathan, isifundo nobudlelwano — ngewebhusayithi esemthethweni\n"
        "• Usekelo lokubhalisela (ukhokhile kodwa awunakufinyelela, ukufinyelela, imbuyiselo) — @Jontattomasso_bot\n"
        "Iwebhusayithi esemthethweni: https://jontattomasso.com/"
    ),
    "handoff_generic": "Lokho kuphathwa yisiteshi esisemthethweni: {target}. Ingabe kukhona okunye engingakusiza ngakho?",
    "handoff_support": (
        "Lokho ukusekelwa kokubhalisela kwakho — i-bot esemthethweni iyakuphatha: "
        "{label}: {url}. Lapho, sebenzisa inkinobho \"Já sou assinante\" futhi, uma unayo, thumela irisidi yokukhokha. "
        "Ingabe kukhona okunye engingakusiza ngakho?"
    ),
    "handoff_hours_note": " Ithimba liphendula ku-WhatsApp ngamahora okusebenza: Msombuluko–Lwesihlanu, 9am–7pm; Mgqibelo, 9am–3pm.",
    "faq_18_lh": (
        "Izinsizakalo ze-Los Hombres ezabantu abadala kuphela (18+). "
        "Uma ungaphansi kweminyaka eyi-18, angeke ngikwazi ukukusiza lapha."
    ),
    "faq_18_jtm": (
        "Okuqukethwe nokubhalisela kuka-Jontattomasso ezabantu abadala kuphela (18+). "
        "Uma ungaphansi kweminyaka eyi-18, angeke ngikwazi ukukusiza lapha."
    ),
    "faq_limite_lh": (
        "I-Los Hombres iyistudio sokubhucunga: sisebenza ngamasu ase-khathalogini, "
        "nezindawo zokuthinta nemikhawulo okuvunyelwene ngazo ngaphambi kweseshini ngayinye. Akuyona insizakalo yokuphelezela futhi ayifaki ucansi. "
        "Ukubona amasu, uhlu olusemthethweni luthi https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Ukuhlangana mathupha akuyona ingxenye yalokho u-Jontattomasso akunikezayo. Okuqukethwe kwakhe ku-inthanethi "
        "(i-VIP ku-Telegram, i-OnlyFans ne-Privacy). Izinsizakalo mathupha ezemikhiqizo yakhe — "
        "i-tattoo (Tauroo Tattoo), izithombe (Dionisio Fotografia) nokubhucunga (Los Hombres) — "
        "ngasinye ngesiteshi saso esisemthethweni."
    ),
    "faq_emergencia_jtm": "Ngiyaxolisa ukuthi ubhekene nalokhu. Uma izimpawu zinamandla noma ziqhubeka, funa usizo lwezokwelapha noma uye egunjini lezimo eziphuthumayo manje (SAMU: 192) — ungalindi impendulo lapha. Uma udinga ukufinyelela ethimbeni, isiteshi esisemthethweni ngu {label}: {url}. Sengiwubhalisile umyalezo wakho ethimbeni.",
    "faq_emergencia_lh": (
        "Ngiyaxolisa ukuthi ubhekene nalokhu. Uma izimpawu zinamandla noma "
        "ziqhubeka, funa usizo lwezokwelapha noma uye egunjini lezimo eziphuthumayo manje (SAMU: 192) — "
        "ungalindi impendulo lapha. Yazisa futhi i-studio nge "
        "{label}: {url} ukuze bakwazi ukulandela udaba lwakho. "
        "Sengiwubhalisile umyalezo wakho ethimbeni."
    ),
    "faq_golpe_lh": (
        "Ngiyabonga ukubika — lokho ukukhwabanisa: iziteshi ezisemthethweni kuphela "
        "iwebhusayithi esemthethweni https://www.loshombres.com.br/ ne-WhatsApp ye-studio ({url}). Ungalokothi ukhokhe lutho ngaphandle kwazo. Uma ukwazi, ngithumelele i-@ noma isixhumanisi sephrofayela "
        "mbumbulu lapha. Sengiwubhalisile umbiko wakho ethimbeni."
    ),
    "faq_golpe_jtm": (
        "Ngiyabonga ukubika — lokho ukukhwabanisa: iziteshi ezisemthethweni kuphela "
        "iwebhusayithi esemthethweni https://jontattomasso.com/ ne-bot yokuthengisa @Jontattomasso_bot. Ungalokothi ukhokhe lutho ngaphandle kwazo. Uma ukwazi, ngithumelele i-@ noma isixhumanisi sephrofayela "
        "mbumbulu lapha. Sengiwubhalisile umbiko wakho ethimbeni."
    ),
    "faq_vazamento_jtm": (
        "Ngiyabonga ukubika. Okuqukethwe kwe-VIP kukhethekile kubabhalisile futhi ukwabelana "
        "kuvinjelwe — abaputshuzayo bayasuswa. Ngicela ungithumelele isixhumanisi noma i-@ lapho ukubone khona. "
        "Sengiwubhalisile umbiko ethimbeni."
    ),
    "faq_sinal_lh": (
        "Ukubhukha, i-studio icela idiphozi eqala ku-R$ 30,00 nge-Pix — okusele "
        "kukhokhwa ngosuku olufanele, e-studio. Ukhiye we-Pix osemthethweni uvela kuphela ngaphakathi kohlelo lokubhukha "
        "(akaze kube lapha). Ukuqedela ukubhukha kwakho, xhumana "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Izinhlelo ze-VIP yilezi: {plans} (futhi nge-BRL: {alt}). "
        "Ukubhalisela, sebenzisa i-bot yokuthengisa esemthethweni {bot} — inkokhelo nokufinyelela eqenjini kwenzeka lapho."
    ),
    "faq_vip_jtm": (
        "I-VIP iyiqembu le-Telegram elikhethekile lika-Jonathan, elinamavidiyo nezithombe zakhe ezigcwele "
        "— okuqukethwe okungayi kumaphrofayela amahhala. "
        "Izinhlelo: {plans}. Ukubhalisela, kudlula ku-bot yokuthengisa {bot}."
    ),
    "faq_horarios_lh": (
        "Amahora ethu okusebenza: Msombuluko kuya kuLwesihlanu, 9am kuya ku-7pm; Mgqibelo, 9am kuya ku-3pm. "
        "Sivalekile ngamaSonto. Insizakalo inge-aphoyintimenti kuphela — khetha isikhathi sakho "
        "ohlelweni lokubhukha: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Amanye amanani avela kukhathalogi esemthethweni: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Uhlu oluphelele, nawo wonke amasu, liku-https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Ngingumsizi obonakalayo we-Los Hombres — i-bot ephendula amahora angu-24 ngolwazi "
        "olusemthethweni lwe-studio. Angiyena u-Jonathan. Ukukhuluma nethimba, "
        "sebenzisa {label}: {url} (amahora okusebenza: "
        "Msombuluko–Lwesihlanu 9am–7pm, Mgqibelo 9am–3pm)."
    ),
    "faq_identidade_jtm": (
        "Ngingumsizi obonakalayo womkhiqizo ka-Jontattomasso — i-bot ephendula amahora angu-24. "
        "Angiyena u-Jonathan futhi akaphenduli mathupha lapha. Ukubhalisela "
        "nokufinyelela kwe-VIP kudlula ku-bot yokuthengisa {bot}; iwebhusayithi esemthethweni ithi https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Ngilitholile ifayela lakho. Uma kuyirisidi yediphozi/yokukhokha, sicela uphinde ulithumele "
        "nge {label}: {url} — kulapho i-studio iliqinisekisa khona. "
        "Uma kuyinto ehlukile, ngitshele ngombhalo ukuthi yini oyidingayo."
    ),
    "media_lh_audio": (
        "Ngilitholile i-audio yakho, kodwa angikakwazi ukulalela umsindo lapha. "
        "Ungakwazi ukuyibhala? Uma kuphuthuma, i-WhatsApp ye-studio ithi {url}."
    ),
    "media_lh_video": (
        "Ngilitholile ividiyo yakho, kodwa angeke ngibuke amavidiyo lapha. Ngitshele "
        "ngombhalo ukuthi yini oyidingayo — noma ufinyelele i-studio ku-WhatsApp: {url}."
    ),
    "media_lh_sticker": "Ngilitholile! Ngitshele ngombhalo ukuthi ngingakusiza kanjani: amasu, amanani, izindawo noma ukubhukha.",
    "media_lh_generic": "Ngilitholile umyalezo wakho. Ngitshele ngombhalo ukuthi ngingakusiza kanjani.",
    "media_jtm_photo": (
        "Ngilitholile isithombe sakho. Uma kuyisithombe-skrini sephutha lokukhokha noma lokufinyelela, "
        "sicela uchaze ngombhalo ukuthi kwenzekeni. Usekelo lokubhalisela liku-bot esemthethweni "
        "{bot} — lapho, sebenzisa inkinobho \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Ngilitholile i-audio yakho, kodwa angikakwazi ukulalela umsindo lapha. "
        "Ungakwazi ukubhala ukuthi yini oyidingayo?"
    ),
    "media_jtm_video": (
        "Ngilitholile ividiyo yakho, kodwa angeke ngibuke noma ngithumele amavidiyo lapha. "
        "Okuqukethwe okusemthethweni kuka-Jonathan kuku-VIP, i-OnlyFans ne-Privacy — "
        "izixhumanisi esayithini https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Ngilitholile! Ngitshele ngombhalo ukuthi ngingakusiza kanjani: i-VIP, okuqukethwe kwamahhala, ama-tattoo noma eminye imiklamo.",
    "media_jtm_generic": "Ngilitholile umyalezo wakho. Ngitshele ngombhalo ukuthi ngingakusiza kanjani.",
    "ai_fallback_lh": "Sawubona! Ngingakusiza kanjani? Thepha inketho noma ungitshele ukuthi ufunani.",
    "ai_fallback_jtm": "Sawubona! Ngingakusiza kanjani? Thepha inketho noma ungitshele ukuthi ufunani.",
    "empty_text": "Ngicela ungithumelele umbuzo wakho ngombhalo futhi ngizokusiza.",
    "smalltalk_thanks": "Ngiyakwamukela! Uma udinga okunye, ngithumele umlayezo lapha. 😊",
    "smalltalk_bye": "Sala kahle! Ngithumele umlayezo lapha noma nini lapho ungidinga. 👋",
    "agenda_header": "Ku-{unit}, izinsuku ezifanelana kangcono ne-ajenda yilezi (isiphakamiso kuphela — i-studio iyaqinisekisa):",
    "agenda_line": "{marker} {date} — usuku lwe-{units} ({note})",
    "agenda_note_none": "awekho ama-aphoyintimenti abhalisiwe ku-ajenda ehlanganyelwe",
    "agenda_note_busy": "i-ajenda isivele inawo: {titles}",
    "agenda_no_units": "ayikho insizakalo echaziwe",
    "agenda_close": "\nUkuvala isikhathi, sebenzisa uhlelo lokubhukha olusemthethweni: https://www.loshombres.com.br/agendar — noma {label}: {url}",
}

_SW: dict[str, str] = {
    "lang_chosen": "✅ Kamili! Kuanzia sasa nitakusaidia kwa {name}. Kubadilisha lugha, tuma tu /idioma.",
    "faq_parcerias_jtm": "Ushirikiano wa matangazo unashughulikiwa na JG Multisserviços — na kuna pande mbili tofauti:\n\n📣 NIANDIKE — chapa au kampuni yako inamwandika Jonathan kama mtangazaji. Onesho lenye profaili, miundo na ufikiaji: https://jontattomasso.com/parcerias/me-contrate/ · Bei kwa ombi · Kubadilishana kunakubalika · Mapendekezo: agenciajontattomasso@gmail.com\n\n📝 SAJILI CHANELI YAKO — una chaneli au profaili na unataka kuandikwa kutangaza chapa zake? Sajili chaneli yako na viungo, niche, hadhira, vipimo na orodha yako ya bei: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Timu inakagua na kuwasiliana ikifaa — usajili hauhakikishi kuandikwa wala muda.\n\nUkurasa wa jumla: https://jontattomasso.com/parcerias/\n\nCollabs na kurekodi kama mwanamitindo ni jambo tofauti: hupitia fomu ya mwanamitindo kwenye tovuti rasmi.",
    "faq_parcerias_lh": "Ushirikiano wa chapa na matangazo ni wa JG Multisserviços, si huduma ya masaji. Iko kwenye ukurasa rasmi https://jontattomasso.com/parcerias/ — na pande mbili: kumwandika Jonathan kama mtangazaji au kusajili chaneli yako kutangaza chapa. Boti ya mada hiyo ni @JontattomassoIA_bot. Hapa ninashughulikia tu mbinu, bei na uhifadhi wa Los Hombres.",
    "handoff_parcerias_jtm": "Bei, mazungumzo na kufunga ushirikiano hushughulikiwa moja kwa moja na timu ya JG Multisserviços — si boti hii. Tuma pendekezo lako kwa barua pepe rasmi agenciajontattomasso@gmail.com au kupitia ukurasa https://jontattomasso.com/parcerias/ — na tayari nimesajili mawasiliano yako kwa timu.",
    "faq_parc_contratar": "Unataka Jonathan atangaze chapa yako? Onyesho rasmi ni https://jontattomasso.com/parcerias/me-contrate/ — wasifu, miundo na ufikiaji wa mtandao (wafuasi 3,882,023). Viwango ni kwa ombi (sob consulta): timu ya JG Multisserviços hushughulikia, kupitia agenciajontattomasso@gmail.com. Kubadilishana (permuta) pia kunakubalika. Tuma pendekezo lako hapo.",
    "faq_parc_cadastro": "Kusajili chaneli yako kutangaza chapa za Jonathan, tumia fomu rasmi: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — chaneli/wasifu, viungo, niche, hadhira na vipimo, kadi yako ya viwango (tabela) na mawasiliano. Usajili ni wa kupokea tu: timu hukagua na kupiga simu panapofaa — kusajili hakuhakikishi kuajiriwa wala muda.",
    "faq_parc_permuta": "Kubadilishana (permuta) kunakubalika, ndiyo — kuko kwenye onyesho rasmi. Lakini viwango na masharti hushughulikiwa moja kwa moja na timu ya JG Multisserviços: agenciajontattomasso@gmail.com au ukurasa https://jontattomasso.com/parcerias/me-contrate/. Sifungi viwango hapa.",
    "faq_parc_formatos": "Miundo ya utangazaji iko kwenye onyesho: stories (moja na mfuatano wenye kiungo), Reels/TikTok/Shorts (publi yake au maudhui yako tayari), chapisho thabiti, kombo, review/uzoefu, live/kuhudhuria, UGC yenye haki za matumizi na kiungo kwenye bio. Ufikiaji wa jumla: wafuasi 3,882,023. Maelezo: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Hakuna prazo garantido (muda uliohakikishwa): timu hukagua kila pendekezo na usajili na kujibu panapofaa. Ili kuharakisha, tuma kila kitu kikiwa kamili (chapa au chaneli, niche, nambari na lengo) kwa agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Inategemea chapa: Jontattomasso na bidhaa za kidijitali ni za kimataifa (alcance internacional); Tauroo (tattoo) na Dionisio (upigaji picha) huhudumia BH, Betim, Contagem na eneo la metro; Los Hombres ni ya ndani/eneo. Chapa za nje ya Brazil zinakaribishwa kwenye nyanja za kidijitali.",
    "faq_parc_modelos": "Mifano ya ushirikiano: kulipwa, mshirika (afiliado — bidhaa za kidijitali, 50% kupitia Kiwify), kubadilishana (permuta), mseto na balozi. Ipi inakufaa huamuliwa na timu: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Andika jina la lugha unayotaka (k.m. Polski, Türkçe, 한국어, Kiswahili):",
    "lang_search_choose": "Nimepata lugha zaidi ya moja yenye jina hilo — gusa yako:",
    "lang_search_not_found": "🤔 Sikupata lugha hiyo. Angalia orodha iliyo hapa chini au gusa 🔎 Tafuta na ujaribu jina lingine:",
    "lang_search_did_you_mean": "🤔 Ulimaanisha mojawapo ya lugha hizi? Gusa yako — au 🔎 Tafuta ujaribu jina lingine:",
    "start_lh": (
        "Jambo! Karibu Los Hombres. Ninaweza kukusaidia na mbinu, bei, "
        "maeneo (Savassi na Betim) na kuhifadhi. Naweza kukusaidia vipi?\n\n"
        "Niko hapa saa 24. Timu ya studio hujibu WhatsApp wakati wa saa za kazi: "
        "Jumatatu–Ijumaa, 9am–7pm; Jumamosi, 9am–3pm."
    ),
    "start_jtm": (
        "Jambo! Mimi ni msaidizi pepe wa Jontattomasso. Ninaweza kujibu maswali kuhusu "
        "usajili wa VIP, maudhui na tattoo. Naweza kukusaidia vipi?\n\n"
        "Niko hapa saa 24 — lakini si mimi Jonathan anayejibu binafsi. Usajili na "
        "ufikiaji wa VIP ni kupitia bot ya mauzo @Jontattomasso_bot."
    ),
    "help_lh": (
        "Ninaweza kukusaidia na:\n"
        "• Mbinu na bei — orodha rasmi ya bei na viungo vya kila mbinu\n"
        "• Mbinu gani inakufaa — jaribio katika https://www.loshombres.com.br/quiz.html\n"
        "• Kuhifadhi — nyakati na maeneo (Savassi na Betim)\n"
        "• Fomu ya mapendeleo/anamnesis — kiungo cha mbinu yako, kwa lugha yako\n"
        "• Cashback na rufaa — sheria na Eneo la Mteja\n"
        "• Zungumza na studio — WhatsApp (31) 98324-4713, Jumatatu hadi Ijumaa 9am–7pm na Jumamosi 9am–3pm\n"
        "Nitume tu swali lako kwa maandishi."
    ),
    "help_jtm": (
        "Ninaweza kukusaidia na:\n"
        "• Mipango na maudhui ya VIP — niulize bei au kilichomo ndani ya kikundi\n"
        "• Maudhui ya bure na hakiki — chaneli rasmi na wasifu wa bure\n"
        "• OnlyFans, Privacy, X na Bluesky — viungo rasmi\n"
        "• Tattoo (Tauroo) — nukuu tu kupitia WhatsApp ya studio (31) 99126-6270\n"
        "• Upigaji picha (Dionisio Fotografia) — picha, siku za kuzaliwa na harusi\n"
        "• Masaji (Los Hombres) — bot @LosHombresIA_bot au WhatsApp (31) 98324-4713\n"
        "• Kurekodi na Jonathan, kozi na ushirika — kupitia tovuti rasmi\n"
        "• Usaidizi wa usajili (amelipa lakini hana ufikiaji, ufikiaji, marejesho) — @Jontattomasso_bot\n"
        "Tovuti rasmi: https://jontattomasso.com/"
    ),
    "handoff_generic": "Hilo linashughulikiwa na chaneli rasmi: {target}. Je, kuna jambo lingine ninaloweza kukusaidia?",
    "handoff_support": (
        "Huo ni usaidizi wa usajili wako — bot rasmi ndiyo inayoushughulikia: "
        "{label}: {url}. Huko, tumia kitufe \"Já sou assinante\" na, ikiwa unayo, tuma risiti ya malipo. "
        "Je, kuna jambo lingine ninaloweza kukusaidia?"
    ),
    "handoff_hours_note": " Timu hujibu WhatsApp wakati wa saa za kazi: Jumatatu–Ijumaa, 9am–7pm; Jumamosi, 9am–3pm.",
    "faq_18_lh": (
        "Huduma za Los Hombres ni za watu wazima tu (18+). "
        "Ikiwa uko chini ya miaka 18, siwezi kukusaidia hapa."
    ),
    "faq_18_jtm": (
        "Maudhui na usajili wa Jontattomasso ni za watu wazima tu (18+). "
        "Ikiwa uko chini ya miaka 18, siwezi kukusaidia hapa."
    ),
    "faq_limite_lh": (
        "Los Hombres ni studio ya masaji: tunatumia mbinu zilizo kwenye katalogi, "
        "na maeneo ya kugusa na mipaka iliyokubaliwa kabla ya kila kipindi. Si huduma ya kusindikiza na haijumuishi ngono. "
        "Kuona mbinu, orodha rasmi ni https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Mikutano ya ana kwa ana si sehemu ya kile Jontattomasso anachotoa. Maudhui yake ni mtandaoni "
        "(VIP kwenye Telegram, OnlyFans na Privacy). Huduma za ana kwa ana ni za chapa zake — "
        "tattoo (Tauroo Tattoo), upigaji picha (Dionisio Fotografia) na masaji (Los Hombres) — "
        "kila moja kupitia chaneli yake rasmi."
    ),
    "faq_emergencia_jtm": "Pole kwa unayopitia. Ikiwa dalili ni kali au zinaendelea, tafuta huduma ya matibabu au nenda chumba cha dharura sasa (SAMU: 192) — usisubiri jibu hapa. Ikiwa unahitaji kuwasiliana na timu, kituo rasmi ni {label}: {url}. Tayari nimeandika ujumbe wako kwa timu.",
    "faq_emergencia_lh": (
        "Pole kwa unayopitia. Ikiwa dalili ni kali au "
        "zinaendelea, tafuta huduma ya matibabu au nenda chumba cha dharura sasa (SAMU: 192) — "
        "usisubiri jibu hapa. Ijulishe pia studio kupitia "
        "{label}: {url} ili waweze kufuatilia kesi yako. "
        "Tayari nimeandika ujumbe wako kwa timu."
    ),
    "faq_golpe_lh": (
        "Asante kwa kuripoti — hiyo ni ulaghai: chaneli rasmi pekee ni "
        "tovuti rasmi https://www.loshombres.com.br/ na WhatsApp ya studio ({url}). Kamwe usilipe chochote nje yao. Ikiwa unaweza, nitumie @ au kiungo cha wasifu "
        "bandia hapa. Tayari nimeandika ripoti yako kwa timu."
    ),
    "faq_golpe_jtm": (
        "Asante kwa kuripoti — hiyo ni ulaghai: chaneli rasmi pekee ni "
        "tovuti rasmi https://jontattomasso.com/ na bot ya mauzo @Jontattomasso_bot. Kamwe usilipe chochote nje yao. Ikiwa unaweza, nitumie @ au kiungo cha wasifu "
        "bandia hapa. Tayari nimeandika ripoti yako kwa timu."
    ),
    "faq_vazamento_jtm": (
        "Asante kwa kuripoti. Maudhui ya VIP ni ya kipekee kwa wasajiliwa na kushiriki "
        "kumekatazwa — wanaovuja huondolewa. Tafadhali nitumie kiungo au @ ulipoona. "
        "Tayari nimeandika ripoti kwa timu."
    ),
    "faq_sinal_lh": (
        "Kuhifadhi, studio inaomba amana kuanzia R$ 30,00 kupitia Pix — iliyobaki "
        "hulipwa siku yenyewe, studio. Ufunguo rasmi wa Pix huonekana tu ndani ya mtiririko wa kuhifadhi "
        "(kamwe si hapa). Kukamilisha uhifadhi wako, wasiliana na "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Mipango ya VIP ni: {plans} (pia katika BRL: {alt}). "
        "Kujisajili, tumia bot rasmi ya mauzo {bot} — malipo na ufikiaji wa kikundi hutokea huko."
    ),
    "faq_vip_jtm": (
        "VIP ni kikundi cha kipekee cha Telegram cha Jonathan, chenye video na picha zake kamili "
        "— maudhui ambayo hayaendi kwenye wasifu wa bure. "
        "Mipango: {plans}. Kujisajili, ni kupitia bot ya mauzo {bot}."
    ),
    "faq_horarios_lh": (
        "Saa zetu za kazi ni: Jumatatu hadi Ijumaa, 9am hadi 7pm; Jumamosi, 9am hadi 3pm. "
        "Tumefunga Jumapili. Huduma ni kwa miadi tu — chagua wakati wako "
        "katika mfumo wa kuhifadhi: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Baadhi ya bei kutoka katalogi rasmi: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Orodha kamili, yenye mbinu zote, iko katika https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Mimi ni msaidizi pepe wa Los Hombres — bot anayejibu saa 24 na "
        "habari rasmi za studio. Si mimi Jonathan. Kuzungumza na timu, "
        "tumia {label}: {url} (saa za kazi: "
        "Jumatatu–Ijumaa 9am–7pm, Jumamosi 9am–3pm)."
    ),
    "faq_identidade_jtm": (
        "Mimi ni msaidizi pepe wa chapa ya Jontattomasso — bot anayejibu saa 24. "
        "Si mimi Jonathan na hajibu binafsi hapa. Usajili na "
        "ufikiaji wa VIP ni kupitia bot ya mauzo {bot}; tovuti rasmi ni https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Nimepokea faili yako. Ikiwa ni risiti ya amana/malipo, tafadhali itume pia "
        "kupitia {label}: {url} — huko ndiko studio inapoithibitisha. "
        "Ikiwa ni jambo lingine, niambie kwa maandishi unachohitaji."
    ),
    "media_lh_audio": (
        "Nimepokea sauti yako, lakini bado siwezi kusikiliza sauti hapa. "
        "Unaweza kuiandika? Ikiwa ni ya haraka, WhatsApp ya studio ni {url}."
    ),
    "media_lh_video": (
        "Nimepokea video yako, lakini siwezi kutazama video hapa. Niambie kwa "
        "maandishi unachohitaji — au wasiliana na studio kwa WhatsApp: {url}."
    ),
    "media_lh_sticker": "Imepokelewa! Niambie kwa maandishi jinsi ninavyoweza kusaidia: mbinu, bei, maeneo au kuhifadhi.",
    "media_lh_generic": "Nimepokea ujumbe wako. Niambie kwa maandishi jinsi ninavyoweza kusaidia.",
    "media_jtm_photo": (
        "Nimepokea picha yako. Ikiwa ni picha ya skrini ya hitilafu ya malipo au ufikiaji, "
        "tafadhali eleza kwa maandishi kilichotokea. Usaidizi wa usajili uko kwenye bot rasmi "
        "{bot} — huko, tumia kitufe \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Nimepokea sauti yako, lakini bado siwezi kusikiliza sauti hapa. "
        "Unaweza kuandika unachohitaji?"
    ),
    "media_jtm_video": (
        "Nimepokea video yako, lakini siwezi kutazama au kutuma video hapa. "
        "Maudhui rasmi ya Jonathan yako kwenye VIP, OnlyFans na Privacy — "
        "viungo kwenye tovuti https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Imepokelewa! Niambie kwa maandishi jinsi ninavyoweza kusaidia: VIP, maudhui ya bure, tattoo au miradi mingine.",
    "media_jtm_generic": "Nimepokea ujumbe wako. Niambie kwa maandishi jinsi ninavyoweza kusaidia.",
    "ai_fallback_lh": "Habari! Ninawezaje kukusaidia? Gusa chaguo moja au niambie unachotafuta.",
    "ai_fallback_jtm": "Habari! Ninawezaje kukusaidia? Gusa chaguo moja au niambie unachotafuta.",
    "empty_text": "Tafadhali nitumie swali lako kwa maandishi na nitakusaidia.",
    "smalltalk_thanks": "Karibu! Ukihitaji kitu kingine, nitumie ujumbe hapa. 😊",
    "smalltalk_bye": "Kwaheri! Nitumie ujumbe hapa wakati wowote unaponihitaji. 👋",
    "agenda_header": "Kwa {unit}, tarehe zinazofaa zaidi ajenda ni (pendekezo tu — studio inathibitisha):",
    "agenda_line": "{marker} {date} — siku ya {units} ({note})",
    "agenda_note_none": "hakuna miadi iliyosajiliwa katika ajenda ya pamoja",
    "agenda_note_busy": "ajenda tayari ina: {titles}",
    "agenda_no_units": "hakuna huduma iliyofafanuliwa",
    "agenda_close": "\nKufunga wakati, tumia mfumo rasmi wa kuhifadhi: https://www.loshombres.com.br/agendar — au {label}: {url}",
}

_HA: dict[str, str] = {
    "lang_chosen": "✅ Cikakke! Daga yanzu zan taimaka maka da {name}. Don canza harshe, kawai aika /idioma.",
    "faq_parcerias_jtm": "Haɗin gwiwar talla ana gudanar da su ta JG Multisserviços — kuma akwai fannoni biyu daban-daban:\n\n📝 ƊAUKI NI — alama ko kamfanin ka yana ɗaukar Jonathan a matsayin mai talla. Nuni da bayanan martaba, tsare-tsare da isa: https://jontattomasso.com/parcerias/me-contrate/ · Farashi bisa buƙata · Musanya ana karɓa · Shawarwari: agenciajontattomasso@gmail.com\n\n📝 RUBUTA tashar KA — kana da tasha ko bayanin martaba kuma kana son a ɗauke ka don tallata alamominsa? Rubuta tashar ka da hanyoyin haɗi, fanni, masu sauraro, ma'auni da jerin farashin ka: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Ƙungiyar tana dubawa kuma za ta tuntuɓi idan ya dace — rubutu ba ya bada garantin ɗauka ko lokaci.\n\nShafi na gaba ɗaya: https://jontattomasso.com/parcerias/\n\nHaɗin gwiwa da yin rikodi a matsayin samfurin abu ne daban: yana wucewa ta fom ɗin samfurin a gidan yanar gizon hukuma.",
    "faq_parcerias_lh": "Haɗin gwiwar alama da talla na JG Multisserviços ne, ba sabis ɗin tausa ba. Yana shafin hukuma https://jontattomasso.com/parcerias/ — da fannoni biyu: ɗaukar Jonathan a matsayin mai talla ko rubuta tashar ka don tallata alamomi. Bot na wannan batu shine @JontattomassoIA_bot. A nan ina kula da dabarun Los Hombres, farashi da yin ajiya kawai.",
    "handoff_parcerias_jtm": "Farashi, tattaunawa da rufe haɗin gwiwa ƙungiyar JG Multisserviços ce ke kula da su kai tsaye — ba wannan bot ba. Aika shawarar ka zuwa imel na hukuma agenciajontattomasso@gmail.com ko ta shafin https://jontattomasso.com/parcerias/ — kuma na riga na yi wa ƙungiyar rajistar lambar ka.",
    "faq_parc_contratar": "Kana son Jonathan ya tallata alamar ka? Nunin hukuma shine https://jontattomasso.com/parcerias/me-contrate/ — bayanan martaba, siffofi da isar hanyar sadarwa (masu bi 3,882,023). Farashi sai an nema (sob consulta): ƙungiyar JG Multisserviços ke kula, a agenciajontattomasso@gmail.com. Musayar kaya (permuta) ma ana karɓa. Aika shawarar ka can.",
    "faq_parc_cadastro": "Don yin rajistar tashar ka don tallata alamun Jonathan, yi amfani da fam ɗin hukuma: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — tasha/bayanin martaba, hanyoyin haɗi, niche, masu sauraro da ma'auni, katin farashin ka (tabela) da lambar sadarwa. Rajista ba ta da garanti: ƙungiyar na duba kuma za ta kira idan ya dace — rajista ba ta ba da garantin ɗaukar aiki ko lokaci.",
    "faq_parc_permuta": "Musayar kaya (permuta) ana karɓa, eh — tana cikin nunin hukuma. Amma farashi da sharuɗɗa ƙungiyar JG Multisserviços ke kula da su kai tsaye: agenciajontattomasso@gmail.com ko shafin https://jontattomasso.com/parcerias/me-contrate/. Ba na rufe farashi a nan.",
    "faq_parc_formatos": "Siffofin tallata suna cikin nuni: stories (ɗaya da jerin masu hanyar haɗi), Reels/TikTok/Shorts (publi nasa ko abun cikinka da aka shirya), saƙo mai tsayi, combos, review/gogewa, live/halarta, UGC mai haƙƙin amfani da hanyar haɗi a bio. Jimlar isarwa: masu bi 3,882,023. Bayani: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Babu prazo garantido (lokacin da aka tabbatar): ƙungiyar na duba kowace shawara da rajista kuma ta amsa idan ya dace. Don sauri, aika komai cikakke (alama ko tasha, niche, lambobi da manufa) zuwa agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Ya danganta da alama: Jontattomasso da samfuran dijital na duniya ne (alcance internacional); Tauroo (tattoo) da Dionisio (ɗaukar hoto) na aiki a BH, Betim, Contagem da yankin metro; Los Hombres na gida/yanki ne. Alamun wajen Brazil ana maraba da su a fagen dijital.",
    "faq_parc_modelos": "Samfuran haɗin gwiwa: biya, affiliate (afiliado — samfuran dijital, 50% ta Kiwify), musaya (permuta), haɗaka da jakada. Wanne ya shafe ka ƙungiyar ce ke yanke: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Rubuta sunan harshen da kuke so (misali, Polski, Türkçe, 한국어, Hausa):",
    "lang_search_choose": "Na samu harsuna fiye da ɗaya da wannan suna — taɓa naku:",
    "lang_search_not_found": "🤔 Ban sami wannan harshen ba. Duba jerin da ke ƙasa ko taɓa 🔎 Bincika ku gwada wani suna:",
    "lang_search_did_you_mean": "🤔 Kana nufin ɗayan waɗannan harsuna? Taɓa naka — ko 🔎 Bincika ka gwada wani suna:",
    "start_lh": (
        "Sannu! Barka da zuwa Los Hombres. Zan iya taimaka maka da dabaru, farashi, "
        "wurare (Savassi da Betim) da yin ajiya. Ta yaya zan taimaka maka?\n\n"
        "Ina nan awa 24. Tawagar studio tana amsawa a WhatsApp a lokutan aiki: "
        "Litinin–Juma'a, 9am–7pm; Asabar, 9am–3pm."
    ),
    "start_jtm": (
        "Sannu! Ni ne mataimakin kama na Jontattomasso. Zan iya amsa tambayoyi game da "
        "biyan kuɗin VIP, abun ciki da tattoo. Ta yaya zan taimaka maka?\n\n"
        "Ina nan awa 24 — amma ba ni ne Jonathan da ke amsawa da kansa ba. Biyan kuɗi da "
        "samun damar VIP ta bot ne na tallace-tallace @Jontattomasso_bot."
    ),
    "help_lh": (
        "Zan iya taimaka maka da:\n"
        "• Dabaru da farashi — jerin farashi na hukuma da hanyoyin haɗi na kowace dabara\n"
        "• Wace dabara ta dace da kai — gwajin a https://www.loshombres.com.br/quiz.html\n"
        "• Yin ajiya — lokuta da wurare (Savassi da Betim)\n"
        "• Fom na abubuwan da kake so/anamnesis — hanyar haɗi ta dabarar ka, da harshen ka\n"
        "• Cashback da turawa — dokoki da Yankin Abokin Ciniki\n"
        "• Magana da studio — WhatsApp (31) 98324-4713, Litinin zuwa Juma'a 9am–7pm da Asabar 9am–3pm\n"
        "Kawai aika mini tambayarka a rubuce."
    ),
    "help_jtm": (
        "Zan iya taimaka maka da:\n"
        "• Shirye-shiryen VIP da abun ciki — tambaye ni farashin ko abin da ke cikin rukunin\n"
        "• Abun ciki kyauta da samfura — tashar hukuma da bayanan kyauta\n"
        "• OnlyFans, Privacy, X da Bluesky — hanyoyin haɗi na hukuma\n"
        "• Tattoo (Tauroo) — ƙididdiga ta WhatsApp na studio kawai (31) 99126-6270\n"
        "• Daukar hoto (Dionisio Fotografia) — daukar hoto, ranakun haihuwa da bukukuwan aure\n"
        "• Tausa (Los Hombres) — bot @LosHombresIA_bot ko WhatsApp (31) 98324-4713\n"
        "• Yin rikodin tare da Jonathan, kwas da haɗin gwiwa — ta shafin hukuma\n"
        "• Tallafin biyan kuɗi (ka biya amma ba ka samu dama ba, dama, mayar da kuɗi) — @Jontattomasso_bot\n"
        "Shafin hukuma: https://jontattomasso.com/"
    ),
    "handoff_generic": "Wannan tashar hukuma ce ke kula da shi: {target}. Akwai wani abu da zan taimaka maka da shi?",
    "handoff_support": (
        "Wannan tallafi ne ga biyan kuɗinka — bot na hukuma ne ke kula da shi: "
        "{label}: {url}. A can, yi amfani da maɓallin \"Já sou assinante\" kuma, idan kana da shi, aika rasitin biyan kuɗi. "
        "Akwai wani abu da zan taimaka maka da shi?"
    ),
    "handoff_hours_note": " Tawagar tana amsawa a WhatsApp a lokutan aiki: Litinin–Juma'a, 9am–7pm; Asabar, 9am–3pm.",
    "faq_18_lh": (
        "Ayyukan Los Hombres na manya ne kawai (18+). "
        "Idan ba ka kai shekara 18 ba, ba zan iya taimaka maka a nan ba."
    ),
    "faq_18_jtm": (
        "Abun ciki da biyan kuɗin Jontattomasso na manya ne kawai (18+). "
        "Idan ba ka kai shekara 18 ba, ba zan iya taimaka maka a nan ba."
    ),
    "faq_limite_lh": (
        "Los Hombres studio ne na tausa: muna aiki da dabarun da ke cikin katalog, "
        "da wuraren taɓawa da iyakokin da aka yarda da su kafin kowace zaman. Ba sabis na rakiya ba ne kuma ba ya haɗa da jima'i. "
        "Don ganin dabarun, jerin hukuma shi ne https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Haɗuwa da mutum ba ta cikin abin da Jontattomasso ke bayarwa. Abun cikinsa yana kan layi "
        "(VIP a Telegram, OnlyFans da Privacy). Ayyukan da mutum ke zuwa su ne na alamominsa — "
        "tattoo (Tauroo Tattoo), daukar hoto (Dionisio Fotografia) da tausa (Los Hombres) — "
        "kowanne ta tashar sa ta hukuma."
    ),
    "faq_emergencia_jtm": "Ina juyayin abin da kake ciki. Idan alamun suna da ƙarfi ko suna ci gaba, nemi kulawar likita ko je ɗakin gaggawa yanzu (SAMU: 192) — kada ka jira amsa a nan. Idan kana bukatar tuntuɓar tawagar, tashar hukuma ita ce {label}: {url}. Na riga na yi rijistar saƙonka ga tawagar.",
    "faq_emergencia_lh": (
        "Ina juyayin abin da kake ciki. Idan alamun suna da ƙarfi ko "
        "suna ci gaba, nemi kulawar likita ko je ɗakin gaggawa yanzu (SAMU: 192) — "
        "kada ka jira amsa a nan. Sanar da studio kuma ta "
        "{label}: {url} don su bi diddigin lamarinka. "
        "Na riga na yi rijistar saƙonka ga tawagar."
    ),
    "faq_golpe_lh": (
        "Na gode da rahoto — wannan zamba ne: tashoshin hukuma kawai su ne "
        "shafin hukuma https://www.loshombres.com.br/ da WhatsApp na studio ({url}). Kada ka taɓa biyan komai a wajensu. Idan za ka iya, aika mini @ ko hanyar haɗin bayanin "
        "karya a nan. Na yi rijistar rahotonka ga tawagar."
    ),
    "faq_golpe_jtm": (
        "Na gode da rahoto — wannan zamba ne: tashoshin hukuma kawai su ne "
        "shafin hukuma https://jontattomasso.com/ da bot na tallace-tallace @Jontattomasso_bot. Kada ka taɓa biyan komai a wajensu. Idan za ka iya, aika mini @ ko hanyar haɗin bayanin "
        "karya a nan. Na yi rijistar rahotonka ga tawagar."
    ),
    "faq_vazamento_jtm": (
        "Na gode da rahoto. Abun cikin VIP na masu biyan kuɗi ne kawai kuma an hana rabawa "
        "— ana cire waɗanda ke zub da shi. Don Allah aika mini hanyar haɗin ko @ inda ka gani. "
        "Na yi rijistar rahoton ga tawagar."
    ),
    "faq_sinal_lh": (
        "Don yin ajiya, studio yana neman ajiya daga R$ 30,00 ta Pix — ragowar "
        "ana biya a ranar, a studio. Maɓallin Pix na hukuma yana bayyana ne kawai a cikin tsarin yin ajiya "
        "(ba a nan ba). Don kammala ajiyarka, tuntuɓi "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Shirye-shiryen VIP su ne: {plans} (kuma a BRL: {alt}). "
        "Don yin biyan kuɗi, yi amfani da bot na tallace-tallace na hukuma {bot} — biyan kuɗi da samun damar rukunin suna faruwa a can."
    ),
    "faq_vip_jtm": (
        "VIP rukunin Telegram ne na musamman na Jonathan, da cikakkun bidiyoyinsa da hotunansa "
        "— abun cikin da ba ya zuwa bayanan kyauta. "
        "Shirye-shirye: {plans}. Don yin biyan kuɗi, ta bot na tallace-tallace ne {bot}."
    ),
    "faq_horarios_lh": (
        "Lokutan aikinmu su ne: Litinin zuwa Juma'a, 9am zuwa 7pm; Asabar, 9am zuwa 3pm. "
        "Mun rufe a Lahadi. Sabis ne da ajiya kawai — zaɓi lokacinka "
        "a tsarin yin ajiya: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Wasu farashi daga katalog na hukuma: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Cikakken jerin, da duk dabarun, yana a https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Ni ne mataimakin kama na Los Hombres — bot da ke amsawa awa 24 da "
        "bayanan hukuma na studio. Ba ni ne Jonathan ba. Don magana da tawagar, "
        "yi amfani da {label}: {url} (lokutan aiki: "
        "Litinin–Juma'a 9am–7pm, Asabar 9am–3pm)."
    ),
    "faq_identidade_jtm": (
        "Ni ne mataimakin kama na alamar Jontattomasso — bot da ke amsawa awa 24. "
        "Ba ni ne Jonathan ba kuma ba ya amsawa da kansa a nan. Biyan kuɗi da "
        "samun damar VIP ta bot na tallace-tallace ne {bot}; shafin hukuma shi ne https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Na karɓi fayil ɗinka. Idan rasitin ajiya/biyan kuɗi ne, don Allah aika shi kuma "
        "ta {label}: {url} — a can ne studio ke tabbatar da shi. "
        "Idan wani abu ne daban, gaya mini a rubuce abin da kake buƙata."
    ),
    "media_lh_audio": (
        "Na karɓi sautin ka, amma ba zan iya sauraron sauti a nan ba tukuna. "
        "Za ka iya rubuta shi? Idan yana da gaggawa, WhatsApp na studio shi ne {url}."
    ),
    "media_lh_video": (
        "Na karɓi bidiyon ka, amma ba zan iya kallon bidiyo a nan ba. Gaya mini a "
        "rubuce abin da kake buƙata — ko tuntuɓi studio a WhatsApp: {url}."
    ),
    "media_lh_sticker": "Na karɓa! Gaya mini a rubuce yadda zan taimaka: dabaru, farashi, wurare ko yin ajiya.",
    "media_lh_generic": "Na karɓi saƙonka. Gaya mini a rubuce yadda zan taimaka.",
    "media_jtm_photo": (
        "Na karɓi hotonka. Idan hoton allo ne na kuskuren biyan kuɗi ko samun dama, "
        "don Allah bayyana a rubuce abin da ya faru. Tallafin biyan kuɗi yana a bot na hukuma "
        "{bot} — a can, yi amfani da maɓallin \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Na karɓi sautin ka, amma ba zan iya sauraron sauti a nan ba tukuna. "
        "Za ka iya rubuta abin da kake buƙata?"
    ),
    "media_jtm_video": (
        "Na karɓi bidiyon ka, amma ba zan iya kallo ko aika bidiyo a nan ba. "
        "Abun cikin hukuma na Jonathan yana a VIP, OnlyFans da Privacy — "
        "hanyoyin haɗi a shafin https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Na karɓa! Gaya mini a rubuce yadda zan taimaka: VIP, abun ciki kyauta, tattoo ko wasu ayyuka.",
    "media_jtm_generic": "Na karɓi saƙonka. Gaya mini a rubuce yadda zan taimaka.",
    "ai_fallback_lh": "Sannu! Ta yaya zan iya taimaka maka? Taɓa wani zaɓi ko ka gaya mani abin da kake nema.",
    "ai_fallback_jtm": "Sannu! Ta yaya zan iya taimaka maka? Taɓa wani zaɓi ko ka gaya mani abin da kake nema.",
    "empty_text": "Don Allah aika mini tambayarka a rubuce kuma zan taimaka maka.",
    "smalltalk_thanks": "Ba komai! Idan kana bukatar wani abu, aiko mini saƙo a nan. 😊",
    "smalltalk_bye": "Sai an jima! Aiko mini saƙo a nan duk lokacin da kake bukata. 👋",
    "agenda_header": "Ga {unit}, kwanakin da suka fi dacewa da ajanda su ne (shawara ce kawai — studio ne ke tabbatarwa):",
    "agenda_line": "{marker} {date} — ranar {units} ({note})",
    "agenda_note_none": "babu ajiya da aka yi rijista a ajanda ta haɗin gwiwa",
    "agenda_note_busy": "ajanda ta riga ta na da: {titles}",
    "agenda_no_units": "babu sabis da aka ayyana",
    "agenda_close": "\nDon kulle lokacin, yi amfani da tsarin yin ajiya na hukuma: https://www.loshombres.com.br/agendar — ko {label}: {url}",
}

_TH: dict[str, str] = {
    "lang_chosen": "✅ เรียบร้อย! จากนี้ไปฉันจะช่วยเหลือคุณเป็นภาษา {name} หากต้องการเปลี่ยนภาษา เพียงส่ง /idioma",
    "faq_parcerias_jtm": "พาร์ทเนอร์ชิปด้านการโปรโมตดำเนินการโดย JG Multisserviços — และมีสองแนวทางที่แตกต่างกัน:\n\n📣 จ้างฉัน — แบรนด์หรือบริษัทของคุณจ้าง Jonathan เป็นโปรโมเตอร์ หน้าร้านพร้อมโปรไฟล์ รูปแบบ และยอดเข้าถึง: https://jontattomasso.com/parcerias/me-contrate/ · ราคาตามคำขอ · รับการแลกเปลี่ยน · ข้อเสนอ: agenciajontattomasso@gmail.com\n\n📝 ลงทะเบียนช่องของคุณ — คุณมีช่องหรือโปรไฟล์และต้องการถูกจ้างให้โปรโมตแบรนด์ของเขา? ลงทะเบียนช่องของคุณพร้อมลิงก์ กลุ่มเป้าหมาย ผู้ชม ตัวชี้วัด และตารางราคาของคุณ: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · ทีมจะตรวจสอบและติดต่อหากเหมาะสม — การลงทะเบียนไม่ได้รับประกันการจ้างหรือกรอบเวลา\n\nหน้าเว็บทั่วไป: https://jontattomasso.com/parcerias/\n\nการคอลแลบและการถ่ายทำในฐานะนายแบบเป็นอีกเรื่องหนึ่ง: ต้องผ่านแบบฟอร์มนายแบบบนเว็บไซต์ทางการ",
    "faq_parcerias_lh": "พาร์ทเนอร์ชิปแบรนด์และการโปรโมตเป็นของ JG Multisserviços ไม่ใช่บริการนวด อยู่ที่หน้าเว็บทางการ https://jontattomasso.com/parcerias/ — มีสองแนวทาง: จ้าง Jonathan เป็นโปรโมเตอร์ หรือลงทะเบียนช่องของคุณเพื่อโปรโมตแบรนด์ บอตสำหรับเรื่องนี้คือ @JontattomassoIA_bot ที่นี่ฉันดูแลเฉพาะเทคนิค ราคา และการจองของ Los Hombres",
    "handoff_parcerias_jtm": "ราคา การเจรจา และการปิดดีลพาร์ทเนอร์ชิป ทีม JG Multisserviços เป็นผู้ดูแลโดยตรง — ไม่ใช่บอตนี้ ส่งข้อเสนอของคุณไปที่อีเมลทางการ agenciajontattomasso@gmail.com หรือผ่านหน้า https://jontattomasso.com/parcerias/ — และฉันได้ลงทะเบียนข้อมูลติดต่อของคุณกับทีมแล้ว",
    "faq_parc_contratar": "อยากให้ Jonathan โปรโมตแบรนด์ของคุณไหม? โชว์เคสทางการคือ https://jontattomasso.com/parcerias/me-contrate/ — มีโปรไฟล์ รูปแบบการโปรโมต และยอดเข้าถึงของเครือข่าย (ผู้ติดตาม 3,882,023 คน) ราคาเป็นแบบสอบถาม (sob consulta): ทีม JG Multisserviços เป็นผู้ดูแล ที่ agenciajontattomasso@gmail.com การแลกเปลี่ยน (permuta) ก็รับเช่นกัน ส่งข้อเสนอของคุณไปที่นั่น",
    "faq_parc_cadastro": "หากต้องการลงทะเบียนช่องของคุณเพื่อโปรโมตแบรนด์ของ Jonathan ให้ใช้แบบฟอร์มทางการ: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — ช่อง/โปรไฟล์ ลิงก์ นิช ผู้ชมและเมตริก เรทการ์ดของคุณ (tabela) และช่องทางติดต่อ การลงทะเบียนเป็นแบบรอการพิจารณา: ทีมจะตรวจสอบและติดต่อเมื่อเหมาะสม — การลงทะเบียนไม่ได้รับประกันการว่าจ้างหรือกำหนดเวลา",
    "faq_parc_permuta": "การแลกเปลี่ยน (permuta) รับครับ — อยู่ในโชว์เคสทางการ แต่อัตราและเงื่อนไขทีม JG Multisserviços เป็นผู้ดูแลโดยตรง: agenciajontattomasso@gmail.com หรือหน้า https://jontattomasso.com/parcerias/me-contrate/ ผมไม่ปิดราคาที่นี่",
    "faq_parc_formatos": "รูปแบบการโปรโมตอยู่ในโชว์เคส: stories (เดี่ยวและชุดพร้อมลิงก์), Reels/TikTok/Shorts (พับลิของเขา หรือคอนเทนต์สำเร็จของคุณ), โพสต์ปักหมุด, คอมโบ, รีวิว/ประสบการณ์, ไลฟ์/ออกงาน, UGC พร้อมสิทธิ์การใช้ และลิงก์ในไบโอ ยอดเข้าถึงรวม: ผู้ติดตาม 3,882,023 คน รายละเอียด: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "ไม่มี prazo garantido (กำหนดเวลาที่รับประกัน): ทีมตรวจสอบทุกข้อเสนอและการลงทะเบียน และตอบกลับเมื่อเหมาะสม เพื่อความรวดเร็ว ส่งข้อมูลให้ครบ (แบรนด์หรือช่อง นิช ตัวเลข และเป้าหมาย) ไปที่ agenciajontattomasso@gmail.com",
    "faq_parc_escopo": "ขึ้นอยู่กับแบรนด์: Jontattomasso และผลิตภัณฑ์ดิจิทัลเป็นระดับนานาชาติ (alcance internacional); Tauroo (แทททู) และ Dionisio (ถ่ายภาพ) ให้บริการ BH, Betim, Contagem และเขตเมือง; Los Hombres เป็นระดับท้องถิ่น/ภูมิภาค แบรนด์นอกบราซิลยินดีต้อนรับในสายดิจิทัล",
    "faq_parc_modelos": "โมเดลพาร์ทเนอร์ชิป: แบบชำระเงิน, พันธมิตร (afiliado — ผลิตภัณฑ์ดิจิทัล 50% ผ่าน Kiwify), แลกเปลี่ยน (permuta), ไฮบริด และแอมบาสเดอร์ ทีมจะเป็นผู้กำหนดว่าแบบใดเหมาะกับคุณ: agenciajontattomasso@gmail.com",
    "lang_search_ask": "🔎 พิมพ์ชื่อภาษาที่คุณต้องการ (เช่น Polski, Türkçe, 한국어, ไทย):",
    "lang_search_choose": "ฉันพบมากกว่าหนึ่งภาษาที่มีชื่อนั้น — แตะภาษาของคุณ:",
    "lang_search_not_found": "🤔 ไม่พบภาษานั้น ลองดูรายการด้านล่างหรือแตะ 🔎 ค้นหา แล้วลองชื่ออื่น:",
    "lang_search_did_you_mean": "🤔 คุณหมายถึงภาษาใดภาษาหนึ่งเหล่านี้ใช่ไหม แตะภาษาของคุณ — หรือ 🔎 ค้นหา เพื่อลองชื่ออื่น:",
    "start_lh": (
        "สวัสดีครับ! ยินดีต้อนรับสู่ Los Hombres ฉันช่วยเรื่องเทคนิค ราคา "
        "สาขา (Savassi และ Betim) และการจองได้ ช่วยอะไรได้บ้างครับ?\n\n"
        "ฉันอยู่ที่นี่ตลอด 24 ชั่วโมง ทีมงานสตูดิโอตอบทาง WhatsApp ในเวลาเปิดทำการ: "
        "จันทร์–ศุกร์ 9.00–19.00 น.; เสาร์ 9.00–15.00 น."
    ),
    "start_jtm": (
        "สวัสดีครับ! ฉันคือผู้ช่วยเสมือนของ Jontattomasso ฉันตอบคำถามเกี่ยวกับ "
        "การสมัคร VIP เนื้อหา และรอยสักได้ ช่วยอะไรได้บ้างครับ?\n\n"
        "ฉันอยู่ที่นี่ตลอด 24 ชั่วโมง — แต่ฉันไม่ใช่ Jonathan ที่ตอบเอง การสมัครและ "
        "การเข้าถึง VIP ทำผ่านบอทขาย @Jontattomasso_bot"
    ),
    "help_lh": (
        "ฉันช่วยคุณได้ในเรื่อง:\n"
        "• เทคนิคและราคา — ตารางราคาอย่างเป็นทางการและลิงก์ของแต่ละเทคนิค\n"
        "• เทคนิคไหนเหมาะกับคุณ — แบบทดสอบที่ https://www.loshombres.com.br/quiz.html\n"
        "• การจอง — เวลาและสาขา (Savassi และ Betim)\n"
        "• แบบฟอร์มความชอบ/ประวัติสุขภาพ — ลิงก์ของเทคนิคของคุณ ในภาษาของคุณ\n"
        "• แคชแบ็กและการแนะนำเพื่อน — กติกาและพื้นที่ลูกค้า\n"
        "• คุยกับสตูดิโอ — WhatsApp (31) 98324-4713, จันทร์ถึงศุกร์ 9.00–19.00 น. และเสาร์ 9.00–15.00 น.\n"
        "เพียงส่งคำถามของคุณมาเป็นข้อความ"
    ),
    "help_jtm": (
        "ฉันช่วยคุณได้ในเรื่อง:\n"
        "• แพ็กเกจและเนื้อหา VIP — ถามราคาหรือถามว่ามีอะไรในกลุ่ม\n"
        "• เนื้อหาฟรีและตัวอย่าง — ช่องทางการและโปรไฟล์ฟรีอย่างเป็นทางการ\n"
        "• OnlyFans, Privacy, X และ Bluesky — ลิงก์อย่างเป็นทางการ\n"
        "• รอยสัก (Tauroo) — ประเมินราคาผ่าน WhatsApp ของสตูดิโอเท่านั้น (31) 99126-6270\n"
        "• การถ่ายภาพ (Dionisio Fotografia) — การถ่ายภาพ วันเกิด และงานแต่งงาน\n"
        "• นวด (Los Hombres) — บอท @LosHombresIA_bot หรือ WhatsApp (31) 98324-4713\n"
        "• ถ่ายทำกับ Jonathan คอร์ส และพาร์ตเนอร์ — ผ่านเว็บไซต์อย่างเป็นทางการ\n"
        "• ฝ่ายสนับสนุนการสมัคร (จ่ายแล้วแต่เข้าไม่ได้ การเข้าถึง การคืนเงิน) — @Jontattomasso_bot\n"
        "เว็บไซต์อย่างเป็นทางการ: https://jontattomasso.com/"
    ),
    "handoff_generic": "เรื่องนั้นช่องทางอย่างเป็นทางการเป็นผู้ดูแล: {target} มีอะไรให้ช่วยอีกไหมครับ?",
    "handoff_support": (
        "นั่นคือฝ่ายสนับสนุนสำหรับการสมัครของคุณ — บอทอย่างเป็นทางการเป็นผู้ดูแล: "
        "{label}: {url} ที่นั่น ให้ใช้ปุ่ม \"Já sou assinante\" และหากมี ให้ส่งใบเสร็จการชำระเงิน "
        "มีอะไรให้ช่วยอีกไหมครับ?"
    ),
    "handoff_hours_note": " ทีมงานตอบทาง WhatsApp ในเวลาเปิดทำการ: จันทร์–ศุกร์ 9.00–19.00 น.; เสาร์ 9.00–15.00 น.",
    "faq_18_lh": (
        "บริการของ Los Hombres สำหรับผู้ใหญ่เท่านั้น (18 ปีขึ้นไป) "
        "หากคุณอายุต่ำกว่า 18 ปี ฉันไม่สามารถช่วยเหลือคุณที่นี่ได้"
    ),
    "faq_18_jtm": (
        "เนื้อหาและการสมัครของ Jontattomasso สำหรับผู้ใหญ่เท่านั้น (18 ปีขึ้นไป) "
        "หากคุณอายุต่ำกว่า 18 ปี ฉันไม่สามารถช่วยเหลือคุณที่นี่ได้"
    ),
    "faq_limite_lh": (
        "Los Hombres เป็นสตูดิโอนวด: เราใช้เทคนิคในแคตตาล็อก "
        "โดยมีบริเวณการสัมผัสและขอบเขตที่ตกลงกันก่อนแต่ละเซสชัน ไม่ใช่บริการเพื่อนเที่ยวและไม่รวมเรื่องเพศ "
        "หากต้องการดูเทคนิค รายการอย่างเป็นทางการอยู่ที่ https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "การพบปะตัวต่อตัวไม่ได้เป็นส่วนหนึ่งของสิ่งที่ Jontattomasso นำเสนอ เนื้อหาของเขาอยู่ทางออนไลน์ "
        "(VIP บน Telegram, OnlyFans และ Privacy) บริการแบบตัวต่อตัวเป็นของแบรนด์ของเขา — "
        "รอยสัก (Tauroo Tattoo), การถ่ายภาพ (Dionisio Fotografia) และนวด (Los Hombres) — "
        "แต่ละอย่างผ่านช่องทางอย่างเป็นทางการของตน"
    ),
    "faq_emergencia_jtm": "ฉันเสียใจที่คุณกำลังเผชิญเรื่องนี้ หากอาการรุนแรงหรือยังคงอยู่ โปรดไปพบแพทย์หรือไปห้องฉุกเฉินตอนนี้ (SAMU: 192) — อย่ารอคำตอบที่นี่ หากต้องการติดต่อทีมงาน ช่องทางอย่างเป็นทางการคือ {label}: {url} ฉันได้บันทึกข้อความของคุณให้ทีมงานแล้ว",
    "faq_emergencia_lh": (
        "ฉันเสียใจที่คุณกำลังเผชิญเรื่องนี้ หากอาการรุนแรงหรือ "
        "ยังคงอยู่ โปรดไปพบแพทย์หรือไปห้องฉุกเฉินตอนนี้ (SAMU: 192) — "
        "อย่ารอคำตอบที่นี่ และแจ้งสตูดิโอผ่าน "
        "{label}: {url} เพื่อให้พวกเขาติดตามกรณีของคุณ "
        "ฉันได้บันทึกข้อความของคุณให้ทีมงานแล้ว"
    ),
    "faq_golpe_lh": (
        "ขอบคุณที่แจ้ง — นั่นคือการหลอกลวง: ช่องทางอย่างเป็นทางการเพียงอย่างเดียวคือ "
        "เว็บไซต์อย่างเป็นทางการ https://www.loshombres.com.br/ และ WhatsApp ของสตูดิโอ ({url}) อย่าจ่ายอะไรนอกเหนือจากช่องทางเหล่านี้ หากทำได้ โปรดส่ง @ หรือลิงก์ของโปรไฟล์ "
        "ปลอมมาให้ฉันที่นี่ ฉันได้บันทึกการแจ้งของคุณให้ทีมงานแล้ว"
    ),
    "faq_golpe_jtm": (
        "ขอบคุณที่แจ้ง — นั่นคือการหลอกลวง: ช่องทางอย่างเป็นทางการเพียงอย่างเดียวคือ "
        "เว็บไซต์อย่างเป็นทางการ https://jontattomasso.com/ และบอทขาย @Jontattomasso_bot อย่าจ่ายอะไรนอกเหนือจากช่องทางเหล่านี้ หากทำได้ โปรดส่ง @ หรือลิงก์ของโปรไฟล์ "
        "ปลอมมาให้ฉันที่นี่ ฉันได้บันทึกการแจ้งของคุณให้ทีมงานแล้ว"
    ),
    "faq_vazamento_jtm": (
        "ขอบคุณที่แจ้ง เนื้อหา VIP เป็นเอกสิทธิ์เฉพาะสมาชิกและการแชร์ "
        "เป็นสิ่งต้องห้าม — ผู้ที่เผยแพร่จะถูกนำออก โปรดส่งลิงก์หรือ @ ที่คุณเห็นมาให้ฉัน "
        "ฉันได้บันทึกการแจ้งให้ทีมงานแล้ว"
    ),
    "faq_sinal_lh": (
        "ในการจอง สตูดิโอขอเงินมัดจำเริ่มต้นที่ R$ 30,00 ผ่าน Pix — ส่วนที่เหลือ "
        "ชำระในวันนัด ที่สตูดิโอ รหัส Pix อย่างเป็นทางการจะปรากฏเฉพาะภายในขั้นตอนการจองเท่านั้น "
        "(ไม่ปรากฏที่นี่เลย) หากต้องการทำการจองให้เสร็จ โปรดติดต่อ "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "แพ็กเกจ VIP คือ: {plans} (มีใน BRL ด้วย: {alt}) "
        "หากต้องการสมัคร ให้ใช้บอทขายอย่างเป็นทางการ {bot} — การชำระเงินและการเข้ากลุ่มทำที่นั่น"
    ),
    "faq_vip_jtm": (
        "VIP คือกลุ่ม Telegram สุดพิเศษของ Jonathan ที่มีวิดีโอและภาพถ่ายฉบับเต็มของเขา "
        "— เนื้อหาที่ไม่ได้ลงในโปรไฟล์ฟรี "
        "แพ็กเกจ: {plans} หากต้องการสมัคร ทำผ่านบอทขาย {bot}"
    ),
    "faq_horarios_lh": (
        "เวลาเปิดทำการของเราคือ: วันจันทร์ถึงวันศุกร์ 9.00 ถึง 19.00 น.; วันเสาร์ 9.00 ถึง 15.00 น. "
        "เราปิดวันอาทิตย์ บริการเฉพาะนัดหมายเท่านั้น — เลือกเวลาของคุณ "
        "ในระบบจอง: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "ราคาบางส่วนจากแคตตาล็อกอย่างเป็นทางการ: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400 "
        "รายการทั้งหมดพร้อมทุกเทคนิคอยู่ที่ https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "ฉันคือผู้ช่วยเสมือนของ Los Hombres — บอทที่ตอบตลอด 24 ชั่วโมงด้วย "
        "ข้อมูลอย่างเป็นทางการของสตูดิโอ ฉันไม่ใช่ Jonathan หากต้องการคุยกับทีมงาน "
        "ให้ใช้ {label}: {url} (เวลาเปิดทำการ: "
        "จันทร์–ศุกร์ 9.00–19.00 น., เสาร์ 9.00–15.00 น.)"
    ),
    "faq_identidade_jtm": (
        "ฉันคือผู้ช่วยเสมือนของแบรนด์ Jontattomasso — บอทที่ตอบตลอด 24 ชั่วโมง "
        "ฉันไม่ใช่ Jonathan และเขาไม่ได้ตอบเองที่นี่ การสมัครและ "
        "การเข้าถึง VIP ทำผ่านบอทขาย {bot}; เว็บไซต์อย่างเป็นทางการคือ https://jontattomasso.com/"
    ),
    "media_lh_photo": (
        "ฉันได้รับไฟล์ของคุณแล้ว หากเป็นใบเสร็จเงินมัดจำ/การชำระเงิน โปรดส่งมาทาง "
        "{label}: {url} ด้วย — สตูดิโอจะยืนยันที่นั่น "
        "หากเป็นเรื่องอื่น โปรดบอกฉันเป็นข้อความว่าคุณต้องการอะไร"
    ),
    "media_lh_audio": (
        "ฉันได้รับเสียงของคุณแล้ว แต่ฉันยังฟังข้อความเสียงที่นี่ไม่ได้ "
        "คุณช่วยพิมพ์แทนได้ไหม? หากเร่งด่วน WhatsApp ของสตูดิโอคือ {url}"
    ),
    "media_lh_video": (
        "ฉันได้รับวิดีโอของคุณแล้ว แต่ฉันดูวิดีโอที่นี่ไม่ได้ โปรดบอกฉันเป็น "
        "ข้อความว่าคุณต้องการอะไร — หรือติดต่อสตูดิโอทาง WhatsApp: {url}"
    ),
    "media_lh_sticker": "ได้รับแล้ว! บอกฉันเป็นข้อความว่าช่วยอะไรได้บ้าง: เทคนิค ราคา สาขา หรือการจอง",
    "media_lh_generic": "ฉันได้รับข้อความของคุณแล้ว บอกฉันเป็นข้อความว่าช่วยอะไรได้บ้าง",
    "media_jtm_photo": (
        "ฉันได้รับภาพของคุณแล้ว หากเป็นภาพหน้าจอของข้อผิดพลาดในการชำระเงินหรือการเข้าถึง "
        "โปรดอธิบายเป็นข้อความว่าเกิดอะไรขึ้น ฝ่ายสนับสนุนการสมัครอยู่ที่บอทอย่างเป็นทางการ "
        "{bot} — ที่นั่น ให้ใช้ปุ่ม \"Já sou assinante\""
    ),
    "media_jtm_audio": (
        "ฉันได้รับเสียงของคุณแล้ว แต่ฉันยังฟังข้อความเสียงที่นี่ไม่ได้ "
        "คุณช่วยพิมพ์สิ่งที่คุณต้องการได้ไหม?"
    ),
    "media_jtm_video": (
        "ฉันได้รับวิดีโอของคุณแล้ว แต่ฉันดูหรือส่งวิดีโอที่นี่ไม่ได้ "
        "เนื้อหาอย่างเป็นทางการของ Jonathan อยู่ที่ VIP, OnlyFans และ Privacy — "
        "ลิงก์อยู่ที่เว็บไซต์ https://jontattomasso.com/"
    ),
    "media_jtm_sticker": "ได้รับแล้ว! บอกฉันเป็นข้อความว่าช่วยอะไรได้บ้าง: VIP เนื้อหาฟรี รอยสัก หรือโครงการอื่น ๆ",
    "media_jtm_generic": "ฉันได้รับข้อความของคุณแล้ว บอกฉันเป็นข้อความว่าช่วยอะไรได้บ้าง",
    "ai_fallback_lh": "สวัสดี! ให้ฉันช่วยอะไรดี? แตะตัวเลือกหนึ่งหรือบอกฉันว่าคุณกำลังมองหาอะไร",
    "ai_fallback_jtm": "สวัสดี! ให้ฉันช่วยอะไรดี? แตะตัวเลือกหนึ่งหรือบอกฉันว่าคุณกำลังมองหาอะไร",
    "empty_text": "โปรดส่งคำถามของคุณมาเป็นข้อความ แล้วฉันจะช่วยเหลือคุณ",
    "smalltalk_thanks": "ยินดีครับ! ถ้าต้องการอะไรเพิ่มเติม ทักมาที่นี่ได้เลย 😊",
    "smalltalk_bye": "แล้วเจอกันครับ! ทักมาที่นี่ได้ทุกเมื่อที่ต้องการ 👋",
    "agenda_header": "สำหรับ {unit} วันที่เข้ากับตารางมากที่สุดคือ (เป็นเพียงข้อเสนอแนะ — สตูดิโอเป็นผู้ยืนยัน):",
    "agenda_line": "{marker} {date} — วันของ {units} ({note})",
    "agenda_note_none": "ไม่มีนัดหมายที่บันทึกไว้ในปฏิทินร่วม",
    "agenda_note_busy": "ปฏิทินมีอยู่แล้ว: {titles}",
    "agenda_no_units": "ไม่มีบริการที่กำหนด",
    "agenda_close": "\nหากต้องการล็อกเวลา ให้ใช้ระบบจองอย่างเป็นทางการ: https://www.loshombres.com.br/agendar — หรือ {label}: {url}",
}

_HI: dict[str, str] = {
    "lang_chosen": "✅ बढ़िया! अब से मैं आपकी सहायता {name} में करूँगा। भाषा बदलने के लिए बस /idioma भेजें।",
    "faq_parcerias_jtm": "प्रचार साझेदारी JG Multisserviços द्वारा संभाली जाती है — और इसके दो अलग मोर्चे हैं:\n\n📣 मुझे हायर करें — आपका ब्रांड या कंपनी Jonathan को प्रमोटर के रूप में हायर करती है। प्रोफ़ाइल, फ़ॉर्मेट और पहुँच के साथ शोकेस: https://jontattomasso.com/parcerias/me-contrate/ · कीमत अनुरोध पर · वस्तु-विनिमय स्वीकार्य · प्रस्ताव: agenciajontattomasso@gmail.com\n\n📝 अपना चैनल पंजीकृत करें — आपके पास चैनल या प्रोफ़ाइल है और आप उसके ब्रांडों का प्रचार करने के लिए हायर होना चाहते हैं? अपने चैनल को लिंक, नीश, दर्शक, मेट्रिक्स और अपनी दर-सूची के साथ पंजीकृत करें: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · टीम समीक्षा करती है और उपयुक्त होने पर संपर्क करती है — पंजीकरण न तो हायरिंग की गारंटी देता है, न समय-सीमा की।\n\nसामान्य पृष्ठ: https://jontattomasso.com/parcerias/\n\nमॉडल के रूप में कोलैब और रिकॉर्डिंग अलग विषय है: वह आधिकारिक वेबसाइट के मॉडल फ़ॉर्म से होता है।",
    "faq_parcerias_lh": "ब्रांड साझेदारी और प्रचार JG Multisserviços का काम है, मसाज सेवा का नहीं। यह आधिकारिक पृष्ठ https://jontattomasso.com/parcerias/ पर है — दो मोर्चों के साथ: Jonathan को प्रमोटर के रूप में हायर करना या ब्रांडों के प्रचार के लिए अपना चैनल पंजीकृत करना। उस विषय का बॉट @JontattomassoIA_bot है। यहाँ मैं केवल Los Hombres की तकनीक, कीमत और बुकिंग संभालता हूँ।",
    "handoff_parcerias_jtm": "साझेदारी की दरें, बातचीत और समापन सीधे JG Multisserviços की टीम संभालती है — यह बॉट नहीं। अपना प्रस्ताव आधिकारिक ईमेल agenciajontattomasso@gmail.com पर या पृष्ठ https://jontattomasso.com/parcerias/ के माध्यम से भेजें — और मैंने आपका संपर्क टीम के पास दर्ज कर दिया है।",
    "faq_parc_contratar": "क्या आप चाहते हैं कि Jonathan आपके ब्रांड का प्रचार करे? आधिकारिक शोकेस है https://jontattomasso.com/parcerias/me-contrate/ — वहाँ प्रोफ़ाइल, प्रचार प्रारूप और नेटवर्क की पहुँच (3,882,023 फ़ॉलोअर्स) है। दरें अनुरोध पर (sob consulta): JG Multisserviços की टीम संभालती है, agenciajontattomasso@gmail.com पर। वस्तु-विनिमय (permuta) भी स्वीकार है। अपना प्रस्ताव वहाँ भेजें।",
    "faq_parc_cadastro": "Jonathan के ब्रांडों का प्रचार करने के लिए अपना चैनल पंजीकृत करने हेतु आधिकारिक फ़ॉर्म का उपयोग करें: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — चैनल/प्रोफ़ाइल, लिंक, नीश, दर्शक और मेट्रिक्स, आपकी दर कार्ड (tabela) और संपर्क। पंजीकरण निष्क्रिय है: टीम समीक्षा करती है और उपयुक्त होने पर संपर्क करती है — पंजीकरण से नियुक्ति या समय-सीमा की गारंटी नहीं है।",
    "faq_parc_permuta": "वस्तु-विनिमय (permuta) स्वीकार है, हाँ — यह आधिकारिक शोकेस में है। लेकिन दरें और शर्तें सीधे JG Multisserviços की टीम संभालती है: agenciajontattomasso@gmail.com या पृष्ठ https://jontattomasso.com/parcerias/me-contrate/। मैं यहाँ दरें बंद नहीं करता।",
    "faq_parc_formatos": "प्रचार प्रारूप शोकेस में हैं: stories (एकल और लिंक वाली श्रृंखला), Reels/TikTok/Shorts (उसकी publi या आपकी तैयार सामग्री), फ़िक्स्ड पोस्ट, कॉम्बो, review/अनुभव, live/उपस्थिति, उपयोग अधिकारों के साथ UGC और bio में लिंक। कुल पहुँच: 3,882,023 फ़ॉलोअर्स। विवरण: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "कोई prazo garantido (गारंटीड समय-सीमा) नहीं है: टीम हर प्रस्ताव और पंजीकरण की समीक्षा करती है और उपयुक्त होने पर जवाब देती है। तेज़ी के लिए सब कुछ पूरा भेजें (ब्रांड या चैनल, नीश, आँकड़े और लक्ष्य) agenciajontattomasso@gmail.com पर।",
    "faq_parc_escopo": "यह ब्रांड पर निर्भर है: Jontattomasso और डिजिटल उत्पाद अंतरराष्ट्रीय हैं (alcance internacional); Tauroo (टैटू) और Dionisio (फ़ोटोग्राफ़ी) BH, Betim, Contagem और मेट्रो क्षेत्र में सेवा देते हैं; Los Hombres स्थानीय/क्षेत्रीय है। ब्राज़ील के बाहर के ब्रांड डिजिटल मोर्चों पर स्वागत योग्य हैं।",
    "faq_parc_modelos": "साझेदारी मॉडल: भुगतान, संबद्ध (afiliado — डिजिटल उत्पाद, Kiwify से 50%), विनिमय (permuta), हाइब्रिड और राजदूत। आपके मामले में कौन-सा लागू होता है, टीम तय करती है: agenciajontattomasso@gmail.com।",
    "lang_search_ask": "🔎 अपनी पसंद की भाषा का नाम लिखें (जैसे Polski, Türkçe, 한국어, हिन्दी):",
    "lang_search_choose": "मुझे इस नाम की एक से ज़्यादा भाषाएँ मिलीं — अपनी भाषा पर टैप करें:",
    "lang_search_not_found": "🤔 मुझे वह भाषा नहीं मिली। नीचे दी गई सूची देखें या 🔎 खोजें पर टैप करके कोई और नाम आज़माएँ:",
    "lang_search_did_you_mean": "🤔 क्या आपका मतलब इनमें से किसी भाषा से था? अपनी भाषा पर टैप करें — या 🔎 खोजें पर टैप करके कोई और नाम आज़माएँ:",
    "start_lh": (
        "नमस्ते! Los Hombres में आपका स्वागत है। मैं तकनीकों, कीमतों, "
        "स्थानों (Savassi और Betim) और बुकिंग में मदद कर सकता हूँ। मैं आपकी क्या मदद कर सकता हूँ?\n\n"
        "मैं यहाँ 24 घंटे उपलब्ध हूँ। स्टूडियो की टीम WhatsApp पर कार्य समय में जवाब देती है: "
        "सोम–शुक्र, सुबह 9–शाम 7; शनि, सुबह 9–दोपहर 3।"
    ),
    "start_jtm": (
        "नमस्ते! मैं Jontattomasso का वर्चुअल असिस्टेंट हूँ। मैं "
        "VIP सदस्यता, कंटेंट और टैटू के बारे में सवालों के जवाब दे सकता हूँ। मैं आपकी क्या मदद कर सकता हूँ?\n\n"
        "मैं यहाँ 24 घंटे उपलब्ध हूँ — लेकिन मैं Jonathan नहीं हूँ जो व्यक्तिगत रूप से जवाब दे। सदस्यता और "
        "VIP एक्सेस बिक्री बॉट @Jontattomasso_bot के माध्यम से होता है।"
    ),
    "help_lh": (
        "मैं आपकी इनमें मदद कर सकता हूँ:\n"
        "• तकनीकें और कीमतें — आधिकारिक मूल्य सूची और प्रत्येक तकनीक के लिंक\n"
        "• कौन सी तकनीक आपके लिए उपयुक्त है — https://www.loshombres.com.br/quiz.html पर क्विज़\n"
        "• बुकिंग — समय और स्थान (Savassi और Betim)\n"
        "• पसंद/anamnesis फ़ॉर्म — आपकी तकनीक का लिंक, आपकी भाषा में\n"
        "• कैशबैक और रेफ़रल — नियम और क्लाइंट एरिया\n"
        "• स्टूडियो से बात करें — WhatsApp (31) 98324-4713, सोम से शुक्र सुबह 9–शाम 7 और शनि सुबह 9–दोपहर 3\n"
        "बस अपना सवाल टेक्स्ट में भेजें।"
    ),
    "help_jtm": (
        "मैं आपकी इनमें मदद कर सकता हूँ:\n"
        "• VIP प्लान और कंटेंट — मुझसे कीमत पूछें या समूह में क्या है\n"
        "• मुफ़्त कंटेंट और पूर्वावलोकन — आधिकारिक चैनल और मुफ़्त प्रोफ़ाइल\n"
        "• OnlyFans, Privacy, X और Bluesky — आधिकारिक लिंक\n"
        "• टैटू (Tauroo) — कोट केवल स्टूडियो WhatsApp (31) 99126-6270 के माध्यम से\n"
        "• फ़ोटोग्राफ़ी (Dionisio Fotografia) — शूट, जन्मदिन और शादियाँ\n"
        "• मालिश (Los Hombres) — बॉट @LosHombresIA_bot या WhatsApp (31) 98324-4713\n"
        "• Jonathan के साथ रिकॉर्डिंग, कोर्स और साझेदारी — आधिकारिक वेबसाइट के माध्यम से\n"
        "• सदस्यता सहायता (भुगतान किया लेकिन एक्सेस नहीं, एक्सेस, रिफ़ंड) — @Jontattomasso_bot\n"
        "आधिकारिक वेबसाइट: https://jontattomasso.com/"
    ),
    "handoff_generic": "इसे आधिकारिक चैनल संभालता है: {target}। क्या मैं आपकी किसी और चीज़ में मदद कर सकता हूँ?",
    "handoff_support": (
        "यह आपकी सदस्यता के लिए सहायता है — आधिकारिक बॉट इसे संभालता है: "
        "{label}: {url}। वहाँ, \"Já sou assinante\" बटन का उपयोग करें और, यदि आपके पास है, तो भुगतान रसीद भेजें। "
        "क्या मैं आपकी किसी और चीज़ में मदद कर सकता हूँ?"
    ),
    "handoff_hours_note": " टीम WhatsApp पर कार्य समय में जवाब देती है: सोम–शुक्र, सुबह 9–शाम 7; शनि, सुबह 9–दोपहर 3।",
    "faq_18_lh": (
        "Los Hombres की सेवाएँ केवल वयस्कों (18+) के लिए हैं। "
        "यदि आपकी आयु 18 से कम है, तो मैं यहाँ आपकी मदद नहीं कर सकता।"
    ),
    "faq_18_jtm": (
        "Jontattomasso का कंटेंट और सदस्यताएँ केवल वयस्कों (18+) के लिए हैं। "
        "यदि आपकी आयु 18 से कम है, तो मैं यहाँ आपकी मदद नहीं कर सकता।"
    ),
    "faq_limite_lh": (
        "Los Hombres एक मसाज स्टूडियो है: हम कैटलॉग की तकनीकों के साथ काम करते हैं, "
        "प्रत्येक सत्र से पहले सहमत स्पर्श क्षेत्रों और सीमाओं के साथ। यह एस्कॉर्ट सेवा नहीं है और इसमें सेक्स शामिल नहीं है। "
        "तकनीकें देखने के लिए, आधिकारिक सूची है https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "व्यक्तिगत मुलाकातें Jontattomasso की पेशकश का हिस्सा नहीं हैं। उनका कंटेंट ऑनलाइन है "
        "(Telegram पर VIP, OnlyFans और Privacy)। व्यक्तिगत सेवाएँ उनके ब्रांडों की हैं — "
        "टैटू (Tauroo Tattoo), फ़ोटोग्राफ़ी (Dionisio Fotografia) और मालिश (Los Hombres) — "
        "प्रत्येक अपने आधिकारिक चैनल के माध्यम से।"
    ),
    "faq_emergencia_jtm": "मुझे खेद है कि आप इससे गुज़र रहे हैं। यदि लक्षण तेज़ हैं या बने रहते हैं, तो अभी चिकित्सा सहायता लें या आपातकालीन कक्ष में जाएँ (SAMU: 192) — यहाँ जवाब का इंतज़ार न करें। यदि आपको टीम से संपर्क करना है, तो आधिकारिक चैनल है {label}: {url}। मैंने आपका संदेश पहले ही टीम के पास दर्ज कर दिया है।",
    "faq_emergencia_lh": (
        "मुझे खेद है कि आप इससे गुज़र रहे हैं। यदि लक्षण तेज़ हैं या "
        "बने रहते हैं, तो अभी चिकित्सा सहायता लें या आपातकालीन कक्ष में जाएँ (SAMU: 192) — "
        "यहाँ जवाब का इंतज़ार न करें। स्टूडियो को भी सूचित करें "
        "{label}: {url} ताकि वे आपके मामले पर नज़र रख सकें। "
        "मैंने आपका संदेश पहले ही टीम के पास दर्ज कर दिया है।"
    ),
    "faq_golpe_lh": (
        "रिपोर्ट करने के लिए धन्यवाद — यह एक धोखा है: एकमात्र आधिकारिक चैनल हैं "
        "आधिकारिक वेबसाइट https://www.loshombres.com.br/ और स्टूडियो WhatsApp ({url})। इनके बाहर कभी कुछ भुगतान न करें। यदि हो सके, तो मुझे यहाँ नकली प्रोफ़ाइल का @ या लिंक भेजें। "
        "मैंने आपकी रिपोर्ट टीम के पास दर्ज कर दी है।"
    ),
    "faq_golpe_jtm": (
        "रिपोर्ट करने के लिए धन्यवाद — यह एक धोखा है: एकमात्र आधिकारिक चैनल हैं "
        "आधिकारिक वेबसाइट https://jontattomasso.com/ और बिक्री बॉट @Jontattomasso_bot। इनके बाहर कभी कुछ भुगतान न करें। यदि हो सके, तो मुझे यहाँ नकली प्रोफ़ाइल का @ या लिंक भेजें। "
        "मैंने आपकी रिपोर्ट टीम के पास दर्ज कर दी है।"
    ),
    "faq_vazamento_jtm": (
        "रिपोर्ट करने के लिए धन्यवाद। VIP कंटेंट केवल सदस्यों के लिए है और साझा करना "
        "वर्जित है — लीक करने वालों को हटा दिया जाता है। कृपया मुझे वह लिंक या @ भेजें जहाँ आपने इसे देखा। "
        "मैंने रिपोर्ट टीम के पास दर्ज कर दी है।"
    ),
    "faq_sinal_lh": (
        "बुक करने के लिए, स्टूडियो Pix के माध्यम से R$ 30,00 से शुरू होने वाला जमा माँगता है — बाकी "
        "उसी दिन, स्टूडियो में भुगतान किया जाता है। आधिकारिक Pix कुंजी केवल बुकिंग प्रवाह के अंदर दिखाई देती है "
        "(यहाँ कभी नहीं)। अपनी बुकिंग पूरी करने के लिए, संपर्क करें "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "VIP प्लान हैं: {plans} (BRL में भी: {alt})। "
        "सदस्यता लेने के लिए, आधिकारिक बिक्री बॉट {bot} का उपयोग करें — भुगतान और समूह एक्सेस वहाँ होता है।"
    ),
    "faq_vip_jtm": (
        "VIP Jonathan का विशेष Telegram समूह है, जिसमें उनके पूर्ण वीडियो और फ़ोटो हैं "
        "— वह कंटेंट जो मुफ़्त प्रोफ़ाइलों पर नहीं जाता। "
        "प्लान: {plans}। सदस्यता लेने के लिए, बिक्री बॉट {bot} के माध्यम से।"
    ),
    "faq_horarios_lh": (
        "हमारे कार्य समय हैं: सोमवार से शुक्रवार, सुबह 9 से शाम 7; शनिवार, सुबह 9 से दोपहर 3। "
        "हम रविवार को बंद रहते हैं। सेवा केवल अपॉइंटमेंट द्वारा है — अपना समय चुनें "
        "बुकिंग प्रणाली में: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "आधिकारिक कैटलॉग से कुछ कीमतें: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400। "
        "सभी तकनीकों के साथ पूरी सूची https://www.loshombres.com.br/tabela.html पर है"
    ),
    "faq_identidade_lh": (
        "मैं Los Hombres का वर्चुअल असिस्टेंट हूँ — एक बॉट जो स्टूडियो की "
        "आधिकारिक जानकारी के साथ 24 घंटे जवाब देता है। मैं Jonathan नहीं हूँ। टीम से बात करने के लिए, "
        "{label}: {url} का उपयोग करें (कार्य समय: "
        "सोम–शुक्र सुबह 9–शाम 7, शनि सुबह 9–दोपहर 3)।"
    ),
    "faq_identidade_jtm": (
        "मैं Jontattomasso ब्रांड का वर्चुअल असिस्टेंट हूँ — एक बॉट जो 24 घंटे जवाब देता है। "
        "मैं Jonathan नहीं हूँ और वह यहाँ व्यक्तिगत रूप से जवाब नहीं देता। सदस्यताएँ और "
        "VIP एक्सेस बिक्री बॉट {bot} के माध्यम से हैं; आधिकारिक वेबसाइट https://jontattomasso.com/ है।"
    ),
    "media_lh_photo": (
        "मुझे आपकी फ़ाइल मिल गई है। यदि यह जमा/भुगतान रसीद है, तो कृपया इसे "
        "{label}: {url} के माध्यम से भी भेजें — वहीं स्टूडियो इसकी पुष्टि करता है। "
        "यदि यह कुछ और है, तो मुझे टेक्स्ट में बताएँ कि आपको क्या चाहिए।"
    ),
    "media_lh_audio": (
        "मुझे आपका ऑडियो मिल गया है, लेकिन मैं यहाँ अभी ऑडियो नहीं सुन सकता। "
        "क्या आप इसे टाइप कर सकते हैं? यदि ज़रूरी है, तो स्टूडियो WhatsApp है {url}।"
    ),
    "media_lh_video": (
        "मुझे आपका वीडियो मिल गया है, लेकिन मैं यहाँ वीडियो नहीं देख सकता। मुझे "
        "टेक्स्ट में बताएँ कि आपको क्या चाहिए — या WhatsApp पर स्टूडियो से संपर्क करें: {url}।"
    ),
    "media_lh_sticker": "मिल गया! मुझे टेक्स्ट में बताएँ कि मैं कैसे मदद कर सकता हूँ: तकनीकें, कीमतें, स्थान या बुकिंग।",
    "media_lh_generic": "मुझे आपका संदेश मिल गया है। मुझे टेक्स्ट में बताएँ कि मैं कैसे मदद कर सकता हूँ।",
    "media_jtm_photo": (
        "मुझे आपकी छवि मिल गई है। यदि यह भुगतान या एक्सेस त्रुटि का स्क्रीनशॉट है, तो "
        "कृपया टेक्स्ट में बताएँ कि क्या हुआ। सदस्यता सहायता आधिकारिक बॉट पर है "
        "{bot} — वहाँ, \"Já sou assinante\" बटन का उपयोग करें।"
    ),
    "media_jtm_audio": (
        "मुझे आपका ऑडियो मिल गया है, लेकिन मैं यहाँ अभी ऑडियो नहीं सुन सकता। "
        "क्या आप टाइप कर सकते हैं कि आपको क्या चाहिए?"
    ),
    "media_jtm_video": (
        "मुझे आपका वीडियो मिल गया है, लेकिन मैं यहाँ वीडियो न देख सकता हूँ न भेज सकता हूँ। "
        "Jonathan का आधिकारिक कंटेंट VIP, OnlyFans और Privacy पर है — "
        "वेबसाइट https://jontattomasso.com/ पर लिंक हैं।"
    ),
    "media_jtm_sticker": "मिल गया! मुझे टेक्स्ट में बताएँ कि मैं कैसे मदद कर सकता हूँ: VIP, मुफ़्त कंटेंट, टैटू या अन्य प्रोजेक्ट।",
    "media_jtm_generic": "मुझे आपका संदेश मिल गया है। मुझे टेक्स्ट में बताएँ कि मैं कैसे मदद कर सकता हूँ।",
    "ai_fallback_lh": "नमस्ते! मैं आपकी कैसे मदद कर सकता हूँ? कोई विकल्प चुनें या मुझे बताएं कि आप क्या ढूंढ रहे हैं।",
    "ai_fallback_jtm": "नमस्ते! मैं आपकी कैसे मदद कर सकता हूँ? कोई विकल्प चुनें या मुझे बताएं कि आप क्या ढूंढ रहे हैं।",
    "empty_text": "कृपया अपना सवाल टेक्स्ट में भेजें और मैं आपकी मदद करूँगा।",
    "smalltalk_thanks": "कोई बात नहीं! अगर कुछ और चाहिए तो यहीं मैसेज कर दीजिए। 😊",
    "smalltalk_bye": "फिर मिलेंगे! जब भी ज़रूरत हो, यहीं मैसेज कर दीजिए। 👋",
    "agenda_header": "{unit} के लिए, एजेंडा से सबसे अच्छी तरह मेल खाने वाली तारीखें हैं (केवल सुझाव — स्टूडियो पुष्टि करता है):",
    "agenda_line": "{marker} {date} — {units} का दिन ({note})",
    "agenda_note_none": "साझा एजेंडा में कोई अपॉइंटमेंट दर्ज नहीं",
    "agenda_note_busy": "एजेंडा में पहले से है: {titles}",
    "agenda_no_units": "कोई सेवा निर्धारित नहीं",
    "agenda_close": "\nसमय लॉक करने के लिए, आधिकारिक बुकिंग प्रणाली का उपयोग करें: https://www.loshombres.com.br/agendar — या {label}: {url}",
}

_AR: dict[str, str] = {
    "lang_chosen": "✅ ممتاز! من الآن فصاعدًا سأساعدك بـ{name}. لتغيير اللغة، ما عليك سوى إرسال /idioma.",
    "faq_parcerias_jtm": "شراكات الترويج تديرها JG Multisserviços — وهناك مساران مختلفان:\n\n📣 وظّفني — علامتك التجارية أو شركتك توظّف Jonathan كمروّج. واجهة بالملفات والأشكال والوصول: https://jontattomasso.com/parcerias/me-contrate/ · الأسعار عند الطلب · المقايضة مقبولة · المقترحات: agenciajontattomasso@gmail.com\n\n📝 سجّل قناتك — لديك قناة أو ملف وتريد أن تُستأجر للترويج لعلاماته؟ سجّل قناتك بالروابط والمجال والجمهور والمقاييس وقائمة أسعارك: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · يراجع الفريق وسيتواصل إن كان هناك توافق — التسجيل لا يضمن التوظيف ولا موعدًا.\n\nالصفحة العامة: https://jontattomasso.com/parcerias/\n\nالتعاونات والتصوير كعارض موضوع آخر: يتم عبر نموذج العارضين على الموقع الرسمي.",
    "faq_parcerias_lh": "شراكات العلامات والترويج تديرها JG Multisserviços، وليس خدمة المساج. وهي على الصفحة الرسمية https://jontattomasso.com/parcerias/ — بمسارين: توظيف Jonathan كمروّج أو تسجيل قناتك للترويج للعلامات. البوت الخاص بهذا الموضوع هو @JontattomassoIA_bot. هنا أهتم فقط بتقنيات وأسعار وحجوزات Los Hombres.",
    "handoff_parcerias_jtm": "الأسعار والتفاوض وإغلاق الشراكات يتعامل معها فريق JG Multisserviços مباشرة — وليس هذا البوت. أرسل مقترحك إلى البريد الرسمي agenciajontattomasso@gmail.com أو عبر الصفحة https://jontattomasso.com/parcerias/ — وقد سجّلت بياناتك لدى الفريق.",
    "faq_parc_contratar": "هل تريد أن يروّج Jonathan لعلامتك؟ المعرض الرسمي هو https://jontattomasso.com/parcerias/me-contrate/ — ستجد الملفات والصيغ ومدى وصول الشبكة (3,882,023 متابع). الأسعار عند الطلب (sob consulta): فريق JG Multisserviços يتولى ذلك، عبر agenciajontattomasso@gmail.com. المقايضة (permuta) مقبولة أيضًا. أرسل مقترحك إلى هناك.",
    "faq_parc_cadastro": "لتسجيل قناتك للترويج لعلامات Jonathan، استخدم النموذج الرسمي: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — القناة/الملف، الروابط، المجال، الجمهور والمقاييس، بطاقة الأسعار الخاصة بك (tabela) ووسيلة الاتصال. التسجيل سلبي: الفريق يراجع ويتواصل عند وجود توافق — التسجيل لا يضمن التوظيف ولا موعدًا.",
    "faq_parc_permuta": "المقايضة (permuta) مقبولة، نعم — وهي في المعرض الرسمي. لكن الأسعار والشروط يعالجها فريق JG Multisserviços مباشرة: agenciajontattomasso@gmail.com أو الصفحة https://jontattomasso.com/parcerias/me-contrate/. لا أُغلق الأسعار هنا.",
    "faq_parc_formatos": "صيغ الترويج في المعرض: stories (مفردة وسلاسل برابط)، Reels/TikTok/Shorts (منشوره أو محتواك الجاهز)، منشور ثابت، باقات، مراجعة/تجربة، بث مباشر/حضور، UGC مع حقوق الاستخدام ورابط في السيرة. إجمالي الوصول: 3,882,023 متابع. التفاصيل: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "لا يوجد prazo garantido (موعد مضمون): الفريق يراجع كل مقترح وتسجيل ويرد عند وجود توافق. للتسريع، أرسل كل شيء كاملًا (العلامة أو القناة، المجال، الأرقام والهدف) إلى agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "يعتمد على العلامة: Jontattomasso والمنتجات الرقمية دولية (alcance internacional)؛ Tauroo (الوشم) وDionisio (التصوير) يخدمان BH وBetim وContagem ومنطقة المترو؛ Los Hombres محلي/إقليمي. العلامات من خارج البرازيل مرحب بها في الجبهات الرقمية.",
    "faq_parc_modelos": "نماذج الشراكة: مدفوعة، تابعة (afiliado — المنتجات الرقمية، 50% عبر Kiwify)، مقايضة (permuta)، هجينة وسفير. أيها ينطبق على حالتك يحدده الفريق: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 اكتب اسم اللغة التي تريدها (مثال: Polski، Türkçe، 한국어، العربية):",
    "lang_search_choose": "وجدت أكثر من لغة بهذا الاسم — اضغط على لغتك:",
    "lang_search_not_found": "🤔 لم أجد هذه اللغة. راجع القائمة أدناه أو اضغط 🔎 بحث وجرّب اسمًا آخر:",
    "lang_search_did_you_mean": "🤔 هل كنت تقصد إحدى هذه اللغات؟ اضغط لغتك — أو 🔎 بحث لتجربة اسم آخر:",
    "start_lh": (
        "مرحباً! أهلاً بك في Los Hombres. يمكنني مساعدتك في التقنيات والأسعار "
        "والمواقع (Savassi وBetim) والحجز. كيف يمكنني مساعدتك؟\n\n"
        "أنا هنا على مدار 24 ساعة. يرد فريق الاستوديو على WhatsApp خلال ساعات العمل: "
        "الاثنين–الجمعة، 9 صباحًا–7 مساءً؛ السبت، 9 صباحًا–3 عصرًا."
    ),
    "start_jtm": (
        "مرحباً! أنا المساعد الافتراضي لـ Jontattomasso. يمكنني الإجابة عن أسئلة حول "
        "اشتراك VIP والمحتوى والوشم. كيف يمكنني مساعدتك؟\n\n"
        "أنا هنا على مدار 24 ساعة — لكنني لست Jonathan الذي يرد شخصيًا. الاشتراك "
        "والوصول إلى VIP يتم عبر بوت المبيعات @Jontattomasso_bot."
    ),
    "help_lh": (
        "يمكنني مساعدتك في:\n"
        "• التقنيات والأسعار — قائمة الأسعار الرسمية وروابط كل تقنية\n"
        "• أي تقنية تناسبك — الاختبار على https://www.loshombres.com.br/quiz.html\n"
        "• الحجز — الأوقات والمواقع (Savassi وBetim)\n"
        "• نموذج التفضيلات/السجل الصحي — رابط تقنيتك، بلغتك\n"
        "• الاسترداد النقدي والإحالات — القواعد ومنطقة العميل\n"
        "• التحدث إلى الاستوديو — WhatsApp (31) 98324-4713، الاثنين إلى الجمعة 9 صباحًا–7 مساءً والسبت 9 صباحًا–3 عصرًا\n"
        "ما عليك سوى إرسال سؤالك نصيًا."
    ),
    "help_jtm": (
        "يمكنني مساعدتك في:\n"
        "• خطط ومحتوى VIP — اسألني عن السعر أو ما يوجد في المجموعة\n"
        "• محتوى مجاني ومعاينات — القناة الرسمية والملفات المجانية\n"
        "• OnlyFans وPrivacy وX وBluesky — روابط رسمية\n"
        "• الوشم (Tauroo) — الأسعار فقط عبر WhatsApp الاستوديو (31) 99126-6270\n"
        "• التصوير (Dionisio Fotografia) — جلسات تصوير وأعياد ميلاد وحفلات زفاف\n"
        "• التدليك (Los Hombres) — البوت @LosHombresIA_bot أو WhatsApp (31) 98324-4713\n"
        "• التسجيل مع Jonathan والدورة والشراكات — عبر الموقع الرسمي\n"
        "• دعم الاشتراك (دفعت لكن لا وصول، الوصول، الاسترداد) — @Jontattomasso_bot\n"
        "الموقع الرسمي: https://jontattomasso.com/"
    ),
    "handoff_generic": "يتولى ذلك القناة الرسمية: {target}. هل يمكنني مساعدتك في أي شيء آخر؟",
    "handoff_support": (
        "هذا دعم لاشتراكك — البوت الرسمي يتولى ذلك: "
        "{label}: {url}. هناك، استخدم زر \"Já sou assinante\" و، إن وجد، أرسل إيصال الدفع. "
        "هل يمكنني مساعدتك في أي شيء آخر؟"
    ),
    "handoff_hours_note": " يرد الفريق على WhatsApp خلال ساعات العمل: الاثنين–الجمعة، 9 صباحًا–7 مساءً؛ السبت، 9 صباحًا–3 عصرًا.",
    "faq_18_lh": (
        "خدمات Los Hombres مخصصة للبالغين فقط (18+). "
        "إذا كنت دون 18 عامًا، فلا يمكنني مساعدتك هنا."
    ),
    "faq_18_jtm": (
        "محتوى واشتراكات Jontattomasso مخصصة للبالغين فقط (18+). "
        "إذا كنت دون 18 عامًا، فلا يمكنني مساعدتك هنا."
    ),
    "faq_limite_lh": (
        "Los Hombres هو استوديو تدليك: نعمل بالتقنيات الموجودة في الكتالوج، "
        "مع مناطق لمس وحدود متفق عليها قبل كل جلسة. إنه ليس خدمة مرافقة ولا يشمل الجنس. "
        "لمشاهدة التقنيات، القائمة الرسمية هي https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "اللقاءات الشخصية ليست جزءًا مما يقدمه Jontattomasso. محتواه عبر الإنترنت "
        "(VIP على Telegram وOnlyFans وPrivacy). الخدمات الشخصية هي خدمات علاماته التجارية — "
        "الوشم (Tauroo Tattoo) والتصوير (Dionisio Fotografia) والتدليك (Los Hombres) — "
        "كل منها عبر قناتها الرسمية."
    ),
    "faq_emergencia_jtm": "أنا آسف لما تمر به. إذا كانت الأعراض قوية أو مستمرة، فاطلب الرعاية الطبية أو اذهب إلى غرفة الطوارئ الآن (SAMU: 192) — لا تنتظر ردًا هنا. إذا احتجت إلى التواصل مع الفريق، فالقناة الرسمية هي {label}: {url}. لقد سجلت رسالتك لدى الفريق بالفعل.",
    "faq_emergencia_lh": (
        "أنا آسف لما تمر به. إذا كانت الأعراض قوية أو "
        "مستمرة، فاطلب الرعاية الطبية أو اذهب إلى غرفة الطوارئ الآن (SAMU: 192) — "
        "لا تنتظر ردًا هنا. أبلغ الاستوديو أيضًا عبر "
        "{label}: {url} حتى يتمكنوا من متابعة حالتك. "
        "لقد سجلت رسالتك لدى الفريق بالفعل."
    ),
    "faq_golpe_lh": (
        "شكرًا على الإبلاغ — هذه عملية احتيال: القنوات الرسمية الوحيدة هي "
        "الموقع الرسمي https://www.loshombres.com.br/ وWhatsApp الاستوديو ({url}). لا تدفع أبدًا أي شيء خارجها. إن أمكن، أرسل لي @ أو رابط الملف "
        "المزيف هنا. لقد سجلت بلاغك لدى الفريق."
    ),
    "faq_golpe_jtm": (
        "شكرًا على الإبلاغ — هذه عملية احتيال: القنوات الرسمية الوحيدة هي "
        "الموقع الرسمي https://jontattomasso.com/ وبوت المبيعات @Jontattomasso_bot. لا تدفع أبدًا أي شيء خارجها. إن أمكن، أرسل لي @ أو رابط الملف "
        "المزيف هنا. لقد سجلت بلاغك لدى الفريق."
    ),
    "faq_vazamento_jtm": (
        "شكرًا على الإبلاغ. محتوى VIP حصري للمشتركين والمشاركة "
        "محظورة — من يسرب يُزال. يرجى إرسال الرابط أو @ حيث رأيته. "
        "لقد سجلت البلاغ لدى الفريق."
    ),
    "faq_sinal_lh": (
        "للحجز، يطلب الاستوديو وديعة تبدأ من R$ 30,00 عبر Pix — الباقي "
        "يُدفع في اليوم نفسه، في الاستوديو. مفتاح Pix الرسمي يظهر فقط داخل عملية الحجز "
        "(أبدًا هنا). لإتمام حجزك، تواصل مع "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "خطط VIP هي: {plans} (متوفرة أيضًا بالريال البرازيلي: {alt}). "
        "للاشتراك، استخدم بوت المبيعات الرسمي {bot} — الدفع والوصول إلى المجموعة يتم هناك."
    ),
    "faq_vip_jtm": (
        "VIP هي مجموعة Telegram الحصرية الخاصة بـ Jonathan، مع مقاطع الفيديو والصور الكاملة الخاصة به "
        "— المحتوى الذي لا يذهب إلى الملفات المجانية. "
        "الخطط: {plans}. للاشتراك، عبر بوت المبيعات {bot}."
    ),
    "faq_horarios_lh": (
        "ساعات عملنا هي: الاثنين إلى الجمعة، من 9 صباحًا إلى 7 مساءً؛ السبت، من 9 صباحًا إلى 3 عصرًا. "
        "نحن مغلقون أيام الأحد. الخدمة بالحجز فقط — اختر وقتك "
        "في نظام الحجز: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "بعض الأسعار من الكتالوج الرسمي: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "القائمة الكاملة، مع جميع التقنيات، موجودة على https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "أنا المساعد الافتراضي لـ Los Hombres — بوت يرد على مدار 24 ساعة بمعلومات "
        "الاستوديو الرسمية. أنا لست Jonathan. للتحدث إلى الفريق، "
        "استخدم {label}: {url} (ساعات العمل: "
        "الاثنين–الجمعة 9 صباحًا–7 مساءً، السبت 9 صباحًا–3 عصرًا)."
    ),
    "faq_identidade_jtm": (
        "أنا المساعد الافتراضي لعلامة Jontattomasso — بوت يرد على مدار 24 ساعة. "
        "أنا لست Jonathan وهو لا يرد شخصيًا هنا. الاشتراكات "
        "والوصول إلى VIP عبر بوت المبيعات {bot}؛ الموقع الرسمي هو https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "لقد استلمت ملفك. إذا كان إيصال الوديعة/الدفع، يرجى إرساله أيضًا "
        "عبر {label}: {url} — هناك يؤكده الاستوديو. "
        "إذا كان شيئًا آخر، أخبرني نصيًا بما تحتاجه."
    ),
    "media_lh_audio": (
        "لقد استلمت الصوت الخاص بك، لكن لا يمكنني الاستماع إلى الرسائل الصوتية هنا بعد. "
        "هل يمكنك كتابته؟ إذا كان الأمر عاجلاً، فإن WhatsApp الاستوديو هو {url}."
    ),
    "media_lh_video": (
        "لقد استلمت الفيديو الخاص بك، لكن لا يمكنني مشاهدة مقاطع الفيديو هنا. أخبرني "
        "نصيًا بما تحتاجه — أو تواصل مع الاستوديو على WhatsApp: {url}."
    ),
    "media_lh_sticker": "تم الاستلام! أخبرني نصيًا كيف يمكنني المساعدة: التقنيات أو الأسعار أو المواقع أو الحجز.",
    "media_lh_generic": "لقد استلمت رسالتك. أخبرني نصيًا كيف يمكنني المساعدة.",
    "media_jtm_photo": (
        "لقد استلمت صورتك. إذا كانت لقطة شاشة لخطأ في الدفع أو الوصول، "
        "يرجى وصف ما حدث نصيًا. دعم الاشتراك موجود في البوت الرسمي "
        "{bot} — هناك، استخدم زر \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "لقد استلمت الصوت الخاص بك، لكن لا يمكنني الاستماع إلى الرسائل الصوتية هنا بعد. "
        "هل يمكنك كتابة ما تحتاجه؟"
    ),
    "media_jtm_video": (
        "لقد استلمت الفيديو الخاص بك، لكن لا يمكنني مشاهدة أو إرسال مقاطع الفيديو هنا. "
        "محتوى Jonathan الرسمي موجود على VIP وOnlyFans وPrivacy — "
        "الروابط على الموقع https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "تم الاستلام! أخبرني نصيًا كيف يمكنني المساعدة: VIP أو محتوى مجاني أو وشم أو مشاريع أخرى.",
    "media_jtm_generic": "لقد استلمت رسالتك. أخبرني نصيًا كيف يمكنني المساعدة.",
    "ai_fallback_lh": "مرحبًا! كيف يمكنني مساعدتك؟ اضغط على أحد الخيارات أو أخبرني بما تبحث عنه.",
    "ai_fallback_jtm": "مرحبًا! كيف يمكنني مساعدتك؟ اضغط على أحد الخيارات أو أخبرني بما تبحث عنه.",
    "empty_text": "يرجى إرسال سؤالك نصيًا وسأساعدك.",
    "smalltalk_thanks": "على الرحب والسعة! إذا احتجت أي شيء آخر، راسلني هنا. 😊",
    "smalltalk_bye": "إلى اللقاء! راسلني هنا متى احتجتني. 👋",
    "agenda_header": "بالنسبة إلى {unit}، التواريخ التي تناسب الأجندة بشكل أفضل هي (اقتراح فقط — الاستوديو يؤكد):",
    "agenda_line": "{marker} {date} — يوم {units} ({note})",
    "agenda_note_none": "لا توجد مواعيد مسجلة في الأجندة المشتركة",
    "agenda_note_busy": "الأجندة تحتوي بالفعل على: {titles}",
    "agenda_no_units": "لا توجد خدمة محددة",
    "agenda_close": "\nلتثبيت الوقت، استخدم نظام الحجز الرسمي: https://www.loshombres.com.br/agendar — أو {label}: {url}",
}

_RU: dict[str, str] = {
    "lang_chosen": "✅ Отлично! С этого момента я буду помогать вам на языке: {name}. Чтобы сменить язык, просто отправьте /idioma.",
    "faq_parcerias_jtm": "Рекламные партнёрства ведёт JG Multisserviços — и у них два разных направления:\n\n📣 НАНЯТЬ МЕНЯ — ваш бренд или компания нанимает Джонатана как промоутера. Витрина с профилями, форматами и охватом: https://jontattomasso.com/parcerias/me-contrate/ · Цены по запросу · Бартер возможен · Предложения: agenciajontattomasso@gmail.com\n\n📝 ЗАРЕГИСТРИРОВАТЬ КАНАЛ — у вас есть канал или профиль и вы хотите продвигать его бренды? Зарегистрируйте канал со ссылками, нишей, аудиторией, метриками и вашим прайсом: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Команда рассматривает и связывается при совпадении — регистрация не гарантирует найм или сроки.\n\nОбщая страница: https://jontattomasso.com/parcerias/\n\nКоллаборации и съёмки в качестве модели — другая тема: через форму модели на официальном сайте.",
    "faq_parcerias_lh": "Партнёрства брендов и реклама — это JG Multisserviços, а не массажный сервис. На официальной странице https://jontattomasso.com/parcerias/ — два направления: нанять Джонатана как промоутера или зарегистрировать свой канал для рекламы брендов. Бот по этой теме — @JontattomassoIA_bot. Здесь я занимаюсь только техниками, ценами и бронированием Los Hombres.",
    "handoff_parcerias_jtm": "Цены, переговоры и заключение партнёрств ведёт напрямую команда JG Multisserviços — не этот бот. Отправьте предложение на официальную почту agenciajontattomasso@gmail.com или через страницу https://jontattomasso.com/parcerias/ — и я уже зарегистрировал ваш контакт у команды.",
    "faq_parc_contratar": "Хотите, чтобы Jonathan продвигал ваш бренд? Официальная витрина — https://jontattomasso.com/parcerias/me-contrate/: там профили, форматы продвижения и охват сети (3 882 023 подписчика). Цены по запросу (sob consulta): этим занимается команда JG Multisserviços, почта agenciajontattomasso@gmail.com. Бартер (permuta) также принимается. Отправьте предложение туда.",
    "faq_parc_cadastro": "Чтобы зарегистрировать свой канал для продвижения брендов Jonathan, используйте официальную форму: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — канал/профиль, ссылки, ниша, аудитория и метрики, ваша таблица цен (tabela) и контакт. Регистрация пассивная: команда рассматривает и связывается при совпадении — регистрация не гарантирует найм или сроки.",
    "faq_parc_permuta": "Бартер (permuta) принимается, да — он есть на официальной витрине. Но цены и условия обсуждает напрямую команда JG Multisserviços: agenciajontattomasso@gmail.com или страница https://jontattomasso.com/parcerias/me-contrate/. Я здесь цены не закрываю.",
    "faq_parc_formatos": "Форматы продвижения на витрине: stories (одиночные и серии со ссылкой), Reels/TikTok/Shorts (его publi или ваш готовый контент), закреплённый пост, комбо, обзор/опыт, live/присутствие, UGC с правами использования и ссылка в био. Общий охват: 3 882 023 подписчика. Детали: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Гарантированного срока (prazo garantido) нет: команда рассматривает каждое предложение и регистрацию и отвечает при совпадении. Чтобы ускорить, отправьте всё полностью (бренд или канал, ниша, цифры и цель) на agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Зависит от бренда: Jontattomasso и цифровые продукты — международные (alcance internacional); Tauroo (тату) и Dionisio (фотография) обслуживают BH, Betim, Contagem и метрополию; Los Hombres — локальный/региональный. Бренды из-за пределов Бразилии приветствуются на цифровых направлениях.",
    "faq_parc_modelos": "Модели партнёрства: платная, партнёрская (afiliado — цифровые продукты, 50% через Kiwify), бартер (permuta), гибридная и амбассадор. Какая подойдёт вам, определяет команда: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Введите название нужного языка (например, Polski, Türkçe, 한국어, Русский):",
    "lang_search_choose": "Я нашёл больше одного языка с таким названием — нажмите на свой:",
    "lang_search_not_found": "🤔 Я не нашёл такой язык. Посмотрите список ниже или нажмите 🔎 Поиск и попробуйте другое название:",
    "lang_search_did_you_mean": "🤔 Вы имели в виду один из этих языков? Нажмите на свой — или 🔎 Поиск, чтобы попробовать другое название:",
    "start_lh": (
        "Здравствуйте! Добро пожаловать в Los Hombres. Я могу помочь с техниками, ценами, "
        "адресами (Savassi и Betim) и бронированием. Чем могу помочь?\n\n"
        "Я на связи круглосуточно. Команда студии отвечает в WhatsApp в рабочее время: "
        "пн–пт, 9:00–19:00; сб, 9:00–15:00."
    ),
    "start_jtm": (
        "Здравствуйте! Я виртуальный ассистент Jontattomasso. Я могу ответить на вопросы о "
        "подписке VIP, контенте и татуировках. Чем могу помочь?\n\n"
        "Я на связи круглосуточно — но я не Jonathan, отвечающий лично. Подписка и "
        "доступ к VIP оформляются через бота продаж @Jontattomasso_bot."
    ),
    "help_lh": (
        "Я могу помочь вам с:\n"
        "• Техники и цены — официальный прайс-лист и ссылки на каждую технику\n"
        "• Какая техника вам подходит — тест на https://www.loshombres.com.br/quiz.html\n"
        "• Бронирование — время и адреса (Savassi и Betim)\n"
        "• Форма предпочтений/анамнеза — ссылка на вашу технику, на вашем языке\n"
        "• Кэшбэк и рекомендации — правила и Личный кабинет\n"
        "• Связаться со студией — WhatsApp (31) 98324-4713, пн–пт 9:00–19:00 и сб 9:00–15:00\n"
        "Просто отправьте свой вопрос текстом."
    ),
    "help_jtm": (
        "Я могу помочь вам с:\n"
        "• Планы и контент VIP — спросите меня о цене или о том, что в группе\n"
        "• Бесплатный контент и превью — официальный канал и бесплатные профили\n"
        "• OnlyFans, Privacy, X и Bluesky — официальные ссылки\n"
        "• Татуировки (Tauroo) — расчёт только через WhatsApp студии (31) 99126-6270\n"
        "• Фотография (Dionisio Fotografia) — съёмки, дни рождения и свадьбы\n"
        "• Массаж (Los Hombres) — бот @LosHombresIA_bot или WhatsApp (31) 98324-4713\n"
        "• Запись с Jonathan, курс и партнёрство — через официальный сайт\n"
        "• Поддержка подписки (оплатил, но нет доступа, доступ, возврат) — @Jontattomasso_bot\n"
        "Официальный сайт: https://jontattomasso.com/"
    ),
    "handoff_generic": "Этим занимается официальный канал: {target}. Могу ли я помочь вам чем-то ещё?",
    "handoff_support": (
        "Это поддержка по вашей подписке — этим занимается официальный бот: "
        "{label}: {url}. Там используйте кнопку \"Já sou assinante\" и, если есть, отправьте чек об оплате. "
        "Могу ли я помочь вам чем-то ещё?"
    ),
    "handoff_hours_note": " Команда отвечает в WhatsApp в рабочее время: пн–пт, 9:00–19:00; сб, 9:00–15:00.",
    "faq_18_lh": (
        "Услуги Los Hombres предназначены только для взрослых (18+). "
        "Если вам меньше 18 лет, я не могу помочь вам здесь."
    ),
    "faq_18_jtm": (
        "Контент и подписки Jontattomasso предназначены только для взрослых (18+). "
        "Если вам меньше 18 лет, я не могу помочь вам здесь."
    ),
    "faq_limite_lh": (
        "Los Hombres — это массажная студия: мы работаем с техниками из каталога, "
        "с зонами прикосновений и границами, согласованными перед каждым сеансом. Это не эскорт-услуги и не включает секс. "
        "Чтобы посмотреть техники, официальный список: https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Личные встречи не входят в предложение Jontattomasso. Его контент онлайн "
        "(VIP в Telegram, OnlyFans и Privacy). Личные услуги — это услуги его брендов: "
        "татуировки (Tauroo Tattoo), фотография (Dionisio Fotografia) и массаж (Los Hombres) — "
        "каждая через свой официальный канал."
    ),
    "faq_emergencia_jtm": "Мне жаль, что вы через это проходите. Если симптомы сильные или сохраняются, обратитесь за медицинской помощью или в отделение неотложной помощи сейчас (SAMU: 192) — не ждите ответа здесь. Если нужно связаться с командой, официальный канал — {label}: {url}. Я уже зарегистрировал ваше сообщение в команде.",
    "faq_emergencia_lh": (
        "Мне жаль, что вы через это проходите. Если симптомы сильные или "
        "сохраняются, обратитесь за медицинской помощью или в отделение неотложной помощи сейчас (SAMU: 192) — "
        "не ждите ответа здесь. Также сообщите студии через "
        "{label}: {url}, чтобы они могли следить за вашим случаем. "
        "Я уже зарегистрировал ваше сообщение в команде."
    ),
    "faq_golpe_lh": (
        "Спасибо за сообщение — это мошенничество: единственные официальные каналы — "
        "официальный сайт https://www.loshombres.com.br/ и WhatsApp студии ({url}). Никогда не платите ничего вне их. Если можете, пришлите мне сюда @ или ссылку на поддельный "
        "профиль. Я зарегистрировал ваше сообщение в команде."
    ),
    "faq_golpe_jtm": (
        "Спасибо за сообщение — это мошенничество: единственные официальные каналы — "
        "официальный сайт https://jontattomasso.com/ и бот продаж @Jontattomasso_bot. Никогда не платите ничего вне их. Если можете, пришлите мне сюда @ или ссылку на поддельный "
        "профиль. Я зарегистрировал ваше сообщение в команде."
    ),
    "faq_vazamento_jtm": (
        "Спасибо за сообщение. Контент VIP предназначен исключительно для подписчиков, и делиться им "
        "запрещено — тех, кто сливает, удаляют. Пожалуйста, пришлите мне ссылку или @, где вы это видели. "
        "Я зарегистрировал сообщение в команде."
    ),
    "faq_sinal_lh": (
        "Для бронирования студия просит предоплату от R$ 30,00 через Pix — остаток "
        "оплачивается в день сеанса, в студии. Официальный ключ Pix появляется только внутри процесса бронирования "
        "(никогда здесь). Чтобы завершить бронирование, свяжитесь с "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Планы VIP: {plans} (также в BRL: {alt}). "
        "Чтобы подписаться, используйте официальный бот продаж {bot} — оплата и доступ к группе происходят там."
    ),
    "faq_vip_jtm": (
        "VIP — это эксклюзивная группа Jonathan в Telegram с его полными видео и фото "
        "— контент, который не попадает в бесплатные профили. "
        "Планы: {plans}. Чтобы подписаться, через бота продаж {bot}."
    ),
    "faq_horarios_lh": (
        "Наши часы работы: с понедельника по пятницу, с 9:00 до 19:00; в субботу, с 9:00 до 15:00. "
        "В воскресенье мы закрыты. Обслуживание только по записи — выберите своё время "
        "в системе бронирования: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Некоторые цены из официального каталога: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Полный список со всеми техниками находится на https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Я виртуальный ассистент Los Hombres — бот, который отвечает круглосуточно "
        "официальной информацией студии. Я не Jonathan. Чтобы поговорить с командой, "
        "используйте {label}: {url} (рабочее время: "
        "пн–пт 9:00–19:00, сб 9:00–15:00)."
    ),
    "faq_identidade_jtm": (
        "Я виртуальный ассистент бренда Jontattomasso — бот, который отвечает круглосуточно. "
        "Я не Jonathan, и он не отвечает здесь лично. Подписки и "
        "доступ к VIP — через бота продаж {bot}; официальный сайт — https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Я получил ваш файл. Если это чек предоплаты/оплаты, пожалуйста, отправьте его также "
        "через {label}: {url} — там студия его подтверждает. "
        "Если это что-то другое, напишите текстом, что вам нужно."
    ),
    "media_lh_audio": (
        "Я получил ваше аудио, но пока не могу прослушивать аудиосообщения здесь. "
        "Не могли бы вы написать текстом? Если это срочно, WhatsApp студии: {url}."
    ),
    "media_lh_video": (
        "Я получил ваше видео, но не могу смотреть видео здесь. Напишите "
        "текстом, что вам нужно — или свяжитесь со студией в WhatsApp: {url}."
    ),
    "media_lh_sticker": "Получил! Напишите текстом, чем я могу помочь: техники, цены, адреса или бронирование.",
    "media_lh_generic": "Я получил ваше сообщение. Напишите текстом, чем я могу помочь.",
    "media_jtm_photo": (
        "Я получил ваше изображение. Если это скриншот ошибки оплаты или доступа, "
        "пожалуйста, опишите текстом, что произошло. Поддержка подписки — в официальном боте "
        "{bot} — там используйте кнопку \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Я получил ваше аудио, но пока не могу прослушивать аудиосообщения здесь. "
        "Не могли бы вы написать текстом, что вам нужно?"
    ),
    "media_jtm_video": (
        "Я получил ваше видео, но не могу смотреть или отправлять видео здесь. "
        "Официальный контент Jonathan — в VIP, OnlyFans и Privacy — "
        "ссылки на сайте https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Получил! Напишите текстом, чем я могу помочь: VIP, бесплатный контент, татуировки или другие проекты.",
    "media_jtm_generic": "Я получил ваше сообщение. Напишите текстом, чем я могу помочь.",
    "ai_fallback_lh": "Здравствуйте! Чем могу помочь? Нажмите на вариант или напишите, что вы ищете.",
    "ai_fallback_jtm": "Здравствуйте! Чем могу помочь? Нажмите на вариант или напишите, что вы ищете.",
    "empty_text": "Пожалуйста, отправьте свой вопрос текстом, и я вам помогу.",
    "smalltalk_thanks": "Пожалуйста! Если понадобится что-то ещё, просто напишите сюда. 😊",
    "smalltalk_bye": "До встречи! Напишите сюда, когда понадоблюсь. 👋",
    "agenda_header": "Для {unit} даты, которые лучше всего подходят под расписание (только предложение — студия подтверждает):",
    "agenda_line": "{marker} {date} — день {units} ({note})",
    "agenda_note_none": "в общем календаре нет зарегистрированных записей",
    "agenda_note_busy": "в календаре уже есть: {titles}",
    "agenda_no_units": "услуга не определена",
    "agenda_close": "\nЧтобы зафиксировать время, используйте официальную систему бронирования: https://www.loshombres.com.br/agendar — или {label}: {url}",
}

_JA: dict[str, str] = {
    "lang_chosen": "✅ 完璧です！これからは{name}でお手伝いします。言語を変更するには、/idioma と送信するだけです。",
    "faq_parcerias_jtm": "プロモーション提携はJG Multisserviçosが担当し、2つの異なる窓口があります：\n\n📣 私を起用する — あなたのブランドや会社がJonathanをプロモーターとして起用します。プロフィール、形式、リーチのショーケース: https://jontattomasso.com/parcerias/me-contrate/ · 料金はお問い合わせ · 物々交換可 · 提案: agenciajontattomasso@gmail.com\n\n📝 チャンネル登録 — チャンネルやプロフィールをお持ちで、彼のブランドを宣伝したいですか？リンク、ジャンル、視聴者、指標、料金表とともにチャンネルを登録してください: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · チームが審査し、適性があれば連絡します — 登録は起用や期限を保証しません。\n\n総合ページ: https://jontattomasso.com/parcerias/\n\nコラボやモデルとしての撮影は別の話です：公式サイトのモデルフォームからどうぞ。",
    "faq_parcerias_lh": "ブランド提携とプロモーションはJG Multisserviçosの担当で、マッサージサービスではありません。公式ページ https://jontattomasso.com/parcerias/ に2つの窓口があります：Jonathanをプロモーターとして起用するか、ブランド宣伝のためにチャンネルを登録するか。この件のボットは @JontattomassoIA_bot です。ここではLos Hombresの施術、料金、予約のみ対応します。",
    "handoff_parcerias_jtm": "提携の料金、交渉、締結はJG Multisserviçosのチームが直接対応します — このボットではありません。提案は公式メール agenciajontattomasso@gmail.com またはページ https://jontattomasso.com/parcerias/ へお送りください — ご連絡先はすでにチームに登録しました。",
    "faq_parc_contratar": "Jonathanにあなたのブランドを宣伝してほしいですか？公式ショーケースは https://jontattomasso.com/parcerias/me-contrate/ です — プロフィール、宣伝フォーマット、ネットワークのリーチ（フォロワー3,882,023人）が掲載されています。料金はお問い合わせ制（sob consulta）で、JG Multisserviçosチームが agenciajontattomasso@gmail.com で対応します。物々交換（permuta）も可能です。提案はそちらへお送りください。",
    "faq_parc_cadastro": "Jonathanのブランドを宣伝するためにチャンネルを登録するには、公式フォーム https://jontattomasso.com/parcerias/cadastre-seu-canal/ をご利用ください — チャンネル/プロフィール、リンク、ジャンル、視聴者と指標、料金表（tabela）、連絡先を入力します。登録は受動的で、チームが審査し、適合すれば連絡します — 登録は採用や期限を保証しません。",
    "faq_parc_permuta": "物々交換（permuta）は可能です — 公式ショーケースに掲載されています。ただし料金と条件はJG Multisserviçosチームが直接対応します：agenciajontattomasso@gmail.com またはページ https://jontattomasso.com/parcerias/me-contrate/。ここでは料金を確定しません。",
    "faq_parc_formatos": "宣伝フォーマットはショーケースにあります：stories（単発とリンク付きシリーズ）、Reels/TikTok/Shorts（彼の投稿またはあなたの完成コンテンツ）、固定投稿、コンボ、レビュー/体験、ライブ/出演、使用権付きUGC、プロフィールのリンク。総リーチ：フォロワー3,882,023人。詳細：https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "保証された期限（prazo garantido）はありません：チームが各提案と登録を審査し、適合すれば返信します。早く進めるには、すべて揃えて（ブランドまたはチャンネル、ジャンル、数字、目的）agenciajontattomasso@gmail.com へお送りください。",
    "faq_parc_escopo": "ブランドによります：Jontattomassoとデジタル製品は国際的（alcance internacional）です；Tauroo（タトゥー）とDionisio（写真）はBH、Betim、Contagemと都市圏に対応；Los Hombresは地域限定です。ブラジル国外のブランドもデジタル分野では歓迎します。",
    "faq_parc_modelos": "提携モデル：有料、アフィリエイト（afiliado — デジタル製品、Kiwifyで50%）、交換（permuta）、ハイブリッド、アンバサダー。どれが適用されるかはチームが判断します：agenciajontattomasso@gmail.com。",
    "lang_search_ask": "🔎 ご希望の言語名を入力してください（例：Polski、Türkçe、한국어、日本語）：",
    "lang_search_choose": "その名前の言語が複数見つかりました — あなたの言語をタップしてください：",
    "lang_search_not_found": "🤔 その言語が見つかりませんでした。下のリストを確認するか、🔎 検索 をタップして別の名前でお試しください：",
    "lang_search_did_you_mean": "🤔 もしかして、これらの言語のどれかですか？ ご希望の言語をタップしてください — または 🔎 検索 で別の名前をお試しください：",
    "start_lh": (
        "こんにちは！Los Hombresへようこそ。テクニック、料金、"
        "店舗（SavassiとBetim）、ご予約についてお手伝いできます。どのようなご用件でしょうか？\n\n"
        "私は24時間対応しています。スタジオチームは営業時間内にWhatsAppで返信します："
        "月～金 9:00～19:00、土 9:00～15:00。"
    ),
    "start_jtm": (
        "こんにちは！私はJontattomassoのバーチャルアシスタントです。"
        "VIPサブスクリプション、コンテンツ、タトゥーについてのご質問にお答えできます。どのようなご用件でしょうか？\n\n"
        "私は24時間対応していますが、Jonathan本人が個人的に返信しているわけではありません。サブスクリプションと"
        "VIPアクセスは販売ボット @Jontattomasso_bot を通じて行われます。"
    ),
    "help_lh": (
        "以下のことでお手伝いできます：\n"
        "• テクニックと料金 — 公式料金表と各テクニックのリンク\n"
        "• あなたに合うテクニックは — https://www.loshombres.com.br/quiz.html のクイズ\n"
        "• ご予約 — 時間と店舗（SavassiとBetim）\n"
        "• 希望・アナムネーゼフォーム — あなたのテクニックのリンク、あなたの言語で\n"
        "• キャッシュバックと紹介 — ルールとクライアントエリア\n"
        "• スタジオと話す — WhatsApp (31) 98324-4713、月～金 9:00～19:00、土 9:00～15:00\n"
        "ご質問をテキストでお送りください。"
    ),
    "help_jtm": (
        "以下のことでお手伝いできます：\n"
        "• VIPプランとコンテンツ — 料金やグループの中身を聞いてください\n"
        "• 無料コンテンツとプレビュー — 公式チャンネルと無料プロフィール\n"
        "• OnlyFans、Privacy、X、Bluesky — 公式リンク\n"
        "• タトゥー（Tauroo） — 見積もりはスタジオのWhatsApp (31) 99126-6270 のみ\n"
        "• 写真（Dionisio Fotografia） — 撮影、誕生日、結婚式\n"
        "• マッサージ（Los Hombres） — ボット @LosHombresIA_bot またはWhatsApp (31) 98324-4713\n"
        "• Jonathanとの撮影、コース、パートナーシップ — 公式ウェブサイトから\n"
        "• サブスクリプションサポート（支払ったのにアクセスできない、アクセス、返金） — @Jontattomasso_bot\n"
        "公式ウェブサイト：https://jontattomasso.com/"
    ),
    "handoff_generic": "それは公式チャンネルが対応します：{target}。他にお手伝いできることはありますか？",
    "handoff_support": (
        "それはあなたのサブスクリプションのサポートです — 公式ボットが対応します："
        "{label}: {url}。そこで「Já sou assinante」ボタンを使い、お持ちの場合は支払い領収書をお送りください。"
        "他にお手伝いできることはありますか？"
    ),
    "handoff_hours_note": " チームは営業時間内にWhatsAppで返信します：月～金 9:00～19:00、土 9:00～15:00。",
    "faq_18_lh": (
        "Los Hombresのサービスは成人（18歳以上）限定です。"
        "18歳未満の方は、こちらではお手伝いできません。"
    ),
    "faq_18_jtm": (
        "Jontattomassoのコンテンツとサブスクリプションは成人（18歳以上）限定です。"
        "18歳未満の方は、こちらではお手伝いできません。"
    ),
    "faq_limite_lh": (
        "Los Hombresはマッサージスタジオです：カタログのテクニックを使用し、"
        "各セッション前に合意した接触部位と制限のもとで行います。エスコートサービスではなく、性行為は含まれません。"
        "テクニックを見るには、公式リストはこちらです https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "対面での面会はJontattomassoの提供内容には含まれていません。彼のコンテンツはオンラインです"
        "（TelegramのVIP、OnlyFans、Privacy）。対面サービスは彼のブランドのものです — "
        "タトゥー（Tauroo Tattoo）、写真（Dionisio Fotografia）、マッサージ（Los Hombres） — "
        "それぞれ公式チャンネルを通じて行われます。"
    ),
    "faq_emergencia_jtm": "そのような状況で大変な思いをされていること、お見舞い申し上げます。症状が強い場合や続く場合は、今すぐ医療機関を受診するか救急外来に行ってください（SAMU：192） — ここでの返信を待たないでください。チームに連絡する必要がある場合は、公式チャネルは{label}: {url} です。あなたのメッセージはすでにチームに登録しました。",
    "faq_emergencia_lh": (
        "そのような状況で大変な思いをされていること、お見舞い申し上げます。症状が強い場合や"
        "続く場合は、今すぐ医療機関を受診するか救急外来に行ってください（SAMU：192） — "
        "ここでの返信を待たないでください。また、スタジオにも"
        "{label}: {url} 経由でお知らせください。彼らがあなたのケースをフォローできます。"
        "あなたのメッセージはすでにチームに登録しました。"
    ),
    "faq_golpe_lh": (
        "ご報告ありがとうございます — それは詐欺です：公式チャンネルは"
        "公式ウェブサイト https://www.loshombres.com.br/ とスタジオのWhatsApp（{url}）のみです。それ以外には決して支払わないでください。可能であれば、偽"
        "プロフィールの @ またはリンクをこちらにお送りください。ご報告はチームに登録しました。"
    ),
    "faq_golpe_jtm": (
        "ご報告ありがとうございます — それは詐欺です：公式チャンネルは"
        "公式ウェブサイト https://jontattomasso.com/ と販売ボット @Jontattomasso_bot のみです。それ以外には決して支払わないでください。可能であれば、偽"
        "プロフィールの @ またはリンクをこちらにお送りください。ご報告はチームに登録しました。"
    ),
    "faq_vazamento_jtm": (
        "ご報告ありがとうございます。VIPコンテンツは会員限定であり、共有は"
        "禁止されています — 流出させた者は削除されます。見かけたリンクまたは @ をお送りください。"
        "報告はチームに登録しました。"
    ),
    "faq_sinal_lh": (
        "ご予約には、スタジオがPixで R$ 30,00 からのデポジットをお願いしています — 残額は"
        "当日、スタジオでお支払いいただきます。公式Pixキーは予約フローの中でのみ表示されます"
        "（ここでは決して表示されません）。ご予約を完了するには、"
        "{label}: {url} までご連絡ください。"
    ),
    "faq_preco_jtm": (
        "VIPプランはこちらです：{plans}（BRLでも利用可能：{alt}）。"
        "ご登録には、公式販売ボット {bot} をご利用ください — 支払いとグループアクセスはそこで行われます。"
    ),
    "faq_vip_jtm": (
        "VIPはJonathanの限定Telegramグループで、彼の完全な動画と写真があります"
        " — 無料プロフィールには載らないコンテンツです。"
        "プラン：{plans}。ご登録は販売ボット {bot} から。"
    ),
    "faq_horarios_lh": (
        "営業時間は：月曜日から金曜日 9:00～19:00、土曜日 9:00～15:00です。"
        "日曜日は休業です。サービスは完全予約制です — ご希望の時間を"
        "予約システムでお選びください：https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "公式カタログの料金の一部：Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400。"
        "すべてのテクニックを含む完全なリストは https://www.loshombres.com.br/tabela.html にあります"
    ),
    "faq_identidade_lh": (
        "私はLos Hombresのバーチャルアシスタントです — スタジオの"
        "公式情報で24時間返信するボットです。私はJonathanではありません。チームと話すには、"
        "{label}: {url} をご利用ください（営業時間："
        "月～金 9:00～19:00、土 9:00～15:00）。"
    ),
    "faq_identidade_jtm": (
        "私はJontattomassoブランドのバーチャルアシスタントです — 24時間返信するボットです。"
        "私はJonathanではなく、彼が個人的にここで返信することはありません。サブスクリプションと"
        "VIPアクセスは販売ボット {bot} 経由です。公式ウェブサイトは https://jontattomasso.com/ です。"
    ),
    "media_lh_photo": (
        "ファイルを受け取りました。デポジット／支払いの領収書の場合は、"
        "{label}: {url} 経由でもお送りください — スタジオはそこで確認します。"
        "別の内容の場合は、必要なことをテキストで教えてください。"
    ),
    "media_lh_audio": (
        "音声を受け取りましたが、ここではまだ音声メッセージを聞くことができません。"
        "テキストで入力していただけますか？お急ぎの場合は、スタジオのWhatsAppは {url} です。"
    ),
    "media_lh_video": (
        "動画を受け取りましたが、ここでは動画を見ることができません。必要なことを"
        "テキストで教えてください — またはWhatsAppでスタジオにご連絡ください：{url}。"
    ),
    "media_lh_sticker": "受け取りました！どのようにお手伝いできるかテキストで教えてください：テクニック、料金、店舗、ご予約。",
    "media_lh_generic": "メッセージを受け取りました。どのようにお手伝いできるかテキストで教えてください。",
    "media_jtm_photo": (
        "画像を受け取りました。支払いやアクセスのエラーのスクリーンショットの場合は、"
        "何が起きたかをテキストで説明してください。サブスクリプションサポートは公式ボット"
        "{bot} にあります — そこで「Já sou assinante」ボタンをお使いください。"
    ),
    "media_jtm_audio": (
        "音声を受け取りましたが、ここではまだ音声メッセージを聞くことができません。"
        "必要なことをテキストで入力していただけますか？"
    ),
    "media_jtm_video": (
        "動画を受け取りましたが、ここでは動画を見たり送ったりできません。"
        "Jonathanの公式コンテンツはVIP、OnlyFans、Privacyにあります — "
        "リンクはウェブサイト https://jontattomasso.com/ にあります。"
    ),
    "media_jtm_sticker": "受け取りました！どのようにお手伝いできるかテキストで教えてください：VIP、無料コンテンツ、タトゥー、その他のプロジェクト。",
    "media_jtm_generic": "メッセージを受け取りました。どのようにお手伝いできるかテキストで教えてください。",
    "ai_fallback_lh": "こんにちは！どのようにお手伝いできますか？オプションをタップするか、お探しのものを教えてください。",
    "ai_fallback_jtm": "こんにちは！どのようにお手伝いできますか？オプションをタップするか、お探しのものを教えてください。",
    "empty_text": "ご質問をテキストでお送りください。お手伝いします。",
    "smalltalk_thanks": "どういたしまして！他にも何かあれば、ここにメッセージしてください。😊",
    "smalltalk_bye": "またね！必要なときはいつでもここにメッセージしてください。👋",
    "agenda_header": "{unit}については、カレンダーに最も合う日付はこちらです（提案のみ — スタジオが確認します）：",
    "agenda_line": "{marker} {date} — {units}の日（{note}）",
    "agenda_note_none": "共有カレンダーに登録された予約はありません",
    "agenda_note_busy": "カレンダーにはすでにあります：{titles}",
    "agenda_no_units": "定義されたサービスはありません",
    "agenda_close": "\n時間を確定するには、公式予約システムをご利用ください：https://www.loshombres.com.br/agendar — または {label}: {url}",
}

_KO: dict[str, str] = {
    "lang_chosen": "✅ 완벽해요! 이제부터 {name}로 도와드리겠습니다. 언어를 바꾸려면 /idioma만 보내세요.",
    "faq_parcerias_jtm": "홍보 제휴는 JG Multisserviços가 담당하며, 두 가지 다른 경로가 있습니다:\n\n📣 저를 섭외하세요 — 귀하의 브랜드나 회사가 Jonathan을 프로모터로 섭외합니다. 프로필, 형식, 도달 범위를 보여주는 쇼케이스: https://jontattomasso.com/parcerias/me-contrate/ · 가격은 문의 시 안내 · 물물교환 가능 · 제안: agenciajontattomasso@gmail.com\n\n📝 채널 등록하기 — 채널이나 프로필이 있고 그의 브랜드를 홍보하고 싶으신가요? 링크, 분야, 시청자, 지표, 요금표와 함께 채널을 등록하세요: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · 팀이 검토 후 적합하면 연락합니다 — 등록이 섭외나 기한을 보장하지는 않습니다.\n\n전체 페이지: https://jontattomasso.com/parcerias/\n\n콜라보와 모델 촬영은 별개의 주제입니다: 공식 웹사이트의 모델 양식을 이용해 주세요.",
    "faq_parcerias_lh": "브랜드 제휴와 홍보는 JG Multisserviços의 소관이며 마사지 서비스가 아닙니다. 공식 페이지 https://jontattomasso.com/parcerias/ 에 두 가지 경로가 있습니다: Jonathan을 프로모터로 섭외하거나 브랜드 홍보를 위해 채널을 등록하는 것입니다. 이 주제의 봇은 @JontattomassoIA_bot 입니다. 여기서는 Los Hombres의 기법, 가격, 예약만 다룹니다.",
    "handoff_parcerias_jtm": "제휴 요금, 협상, 체결은 JG Multisserviços 팀이 직접 처리합니다 — 이 봇이 아닙니다. 제안은 공식 이메일 agenciajontattomasso@gmail.com 또는 페이지 https://jontattomasso.com/parcerias/ 로 보내 주세요 — 연락처는 이미 팀에 등록했습니다.",
    "faq_parc_contratar": "Jonathan이 당신의 브랜드를 홍보하길 원하시나요? 공식 쇼케이스는 https://jontattomasso.com/parcerias/me-contrate/ 입니다 — 프로필, 홍보 형식, 네트워크 도달 범위(팔로워 3,882,023명)가 있습니다. 요금은 문의制(sob consulta)이며 JG Multisserviços 팀이 agenciajontattomasso@gmail.com 에서 처리합니다. 물물교환(permuta)도 가능합니다. 제안은 그쪽으로 보내 주세요.",
    "faq_parc_cadastro": "Jonathan의 브랜드를 홍보하기 위해 채널을 등록하려면 공식 양식 https://jontattomasso.com/parcerias/cadastre-seu-canal/ 을 이용하세요 — 채널/프로필, 링크, 분야, 시청자와 지표, 요금표(tabela), 연락처를 입력합니다. 등록은 수동적입니다: 팀이 검토하고 적합하면 연락합니다 — 등록이 채용이나 기한을 보장하지 않습니다.",
    "faq_parc_permuta": "물물교환(permuta)은 가능합니다 — 공식 쇼케이스에 있습니다. 다만 요금과 조건은 JG Multisserviços 팀이 직접 처리합니다: agenciajontattomasso@gmail.com 또는 페이지 https://jontattomasso.com/parcerias/me-contrate/. 여기서는 요금을 확정하지 않습니다.",
    "faq_parc_formatos": "홍보 형식은 쇼케이스에 있습니다: stories(단일 및 링크 시리즈), Reels/TikTok/Shorts(그의 게시물 또는 당신의 완성 콘텐츠), 고정 게시물, 콤보, 리뷰/체험, 라이브/출연, 사용권 포함 UGC, 프로필 링크. 총 도달: 팔로워 3,882,023명. 자세히: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "보장된 기한(prazo garantido)은 없습니다: 팀이 각 제안과 등록을 검토하고 적합하면 답합니다. 빠르게 하려면 모든 정보(브랜드 또는 채널, 분야, 수치, 목표)를 갖춰 agenciajontattomasso@gmail.com 으로 보내 주세요.",
    "faq_parc_escopo": "브랜드에 따라 다릅니다: Jontattomasso와 디지털 제품은 국제적(alcance internacional)입니다; Tauroo(타투)와 Dionisio(사진)는 BH, Betim, Contagem 및 수도권에 서비스합니다; Los Hombres는 지역 한정입니다. 브라질 외 브랜드도 디지털 분야에서 환영합니다.",
    "faq_parc_modelos": "제휴 모델: 유료, 제휴(afiliado — 디지털 제품, Kiwify로 50%), 교환(permuta), 하이브리드, 앰배서더. 어떤 모델이 적용될지는 팀이 정합니다: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 원하는 언어의 이름을 입력하세요 (예: Polski, Türkçe, 한국어):",
    "lang_search_choose": "그 이름의 언어가 여러 개 있어요 — 본인의 언어를 탭하세요:",
    "lang_search_not_found": "🤔 그 언어를 찾지 못했어요. 아래 목록을 확인하거나 🔎 검색을 탭하고 다른 이름으로 시도해 보세요:",
    "lang_search_did_you_mean": "🤔 혹시 이 언어 중 하나인가요? 원하시는 언어를 탭하세요 — 또는 🔎 검색을 탭하고 다른 이름으로 시도해 보세요:",
    "start_lh": (
        "안녕하세요! Los Hombres에 오신 것을 환영합니다. 테크닉, 가격, "
        "지점(Savassi 및 Betim) 및 예약에 대해 도와드릴 수 있습니다. 무엇을 도와드릴까요?\n\n"
        "저는 24시간 대기 중입니다. 스튜디오 팀은 영업시간에 WhatsApp으로 답변합니다: "
        "월–금 9:00–19:00, 토 9:00–15:00."
    ),
    "start_jtm": (
        "안녕하세요! 저는 Jontattomasso의 가상 비서입니다. "
        "VIP 구독, 콘텐츠 및 타투에 관한 질문에 답변할 수 있습니다. 무엇을 도와드릴까요?\n\n"
        "저는 24시간 대기 중입니다 — 하지만 Jonathan이 직접 답변하는 것은 아닙니다. 구독 및 "
        "VIP 접근은 판매 봇 @Jontattomasso_bot을 통해 이루어집니다."
    ),
    "help_lh": (
        "다음 사항에 대해 도와드릴 수 있습니다:\n"
        "• 테크닉 및 가격 — 공식 가격표와 각 테크닉의 링크\n"
        "• 어떤 테크닉이 맞는지 — https://www.loshombres.com.br/quiz.html의 퀴즈\n"
        "• 예약 — 시간 및 지점(Savassi 및 Betim)\n"
        "• 선호도/문진 양식 — 귀하의 테크닉 링크, 귀하의 언어로\n"
        "• 캐시백 및 추천 — 규칙 및 고객 영역\n"
        "• 스튜디오와 상담 — WhatsApp (31) 98324-4713, 월요일부터 금요일 9:00–19:00, 토요일 9:00–15:00\n"
        "질문을 텍스트로 보내 주세요."
    ),
    "help_jtm": (
        "다음 사항에 대해 도와드릴 수 있습니다:\n"
        "• VIP 요금제 및 콘텐츠 — 가격이나 그룹에 무엇이 있는지 물어보세요\n"
        "• 무료 콘텐츠 및 미리보기 — 공식 채널 및 무료 프로필\n"
        "• OnlyFans, Privacy, X 및 Bluesky — 공식 링크\n"
        "• 타투(Tauroo) — 견적은 스튜디오 WhatsApp (31) 99126-6270으로만\n"
        "• 사진(Dionisio Fotografia) — 촬영, 생일 및 결혼식\n"
        "• 마사지(Los Hombres) — 봇 @LosHombresIA_bot 또는 WhatsApp (31) 98324-4713\n"
        "• Jonathan과 촬영, 강좌 및 파트너십 — 공식 웹사이트를 통해\n"
        "• 구독 지원(결제했지만 접근 불가, 접근, 환불) — @Jontattomasso_bot\n"
        "공식 웹사이트: https://jontattomasso.com/"
    ),
    "handoff_generic": "그것은 공식 채널에서 처리합니다: {target}. 다른 도움이 필요하신가요?",
    "handoff_support": (
        "그것은 구독 지원입니다 — 공식 봇이 처리합니다: "
        "{label}: {url}. 거기서 \"Já sou assinante\" 버튼을 사용하고, 있으시다면 결제 영수증을 보내 주세요. "
        "다른 도움이 필요하신가요?"
    ),
    "handoff_hours_note": " 팀은 영업시간에 WhatsApp으로 답변합니다: 월–금 9:00–19:00, 토 9:00–15:00.",
    "faq_18_lh": (
        "Los Hombres의 서비스는 성인(18세 이상) 전용입니다. "
        "18세 미만이시면 여기서 도와드릴 수 없습니다."
    ),
    "faq_18_jtm": (
        "Jontattomasso의 콘텐츠와 구독은 성인(18세 이상) 전용입니다. "
        "18세 미만이시면 여기서 도와드릴 수 없습니다."
    ),
    "faq_limite_lh": (
        "Los Hombres는 마사지 스튜디오입니다: 카탈로그의 테크닉을 사용하며, "
        "각 세션 전에 합의된 접촉 부위와 한계를 따릅니다. 에스코트 서비스가 아니며 성행위는 포함되지 않습니다. "
        "테크닉을 보려면 공식 목록은 https://www.loshombres.com.br/tabela.html입니다"
    ),
    "faq_limite_jtm": (
        "대면 만남은 Jontattomasso가 제공하는 것이 아닙니다. 그의 콘텐츠는 온라인에 있습니다"
        "(Telegram의 VIP, OnlyFans 및 Privacy). 대면 서비스는 그의 브랜드의 것입니다 — "
        "타투(Tauroo Tattoo), 사진(Dionisio Fotografia), 마사지(Los Hombres) — "
        "각각 공식 채널을 통해 제공됩니다."
    ),
    "faq_emergencia_jtm": "그런 일을 겪고 계시다니 안타깝습니다. 증상이 심하거나 지속되면 지금 바로 의료 도움을 받거나 응급실로 가세요(SAMU: 192) — 여기서 답변을 기다리지 마세요. 팀에 연락해야 한다면 공식 채널은 {label}: {url}입니다. 이미 팀에 메시지를 등록했습니다.",
    "faq_emergencia_lh": (
        "그런 일을 겪고 계시다니 안타깝습니다. 증상이 심하거나 "
        "지속되면 지금 바로 의료 도움을 받거나 응급실로 가세요(SAMU: 192) — "
        "여기서 답변을 기다리지 마세요. 또한 스튜디오에 "
        "{label}: {url}을(를) 통해 알려 주시면 사례를 추적할 수 있습니다. "
        "이미 팀에 메시지를 등록했습니다."
    ),
    "faq_golpe_lh": (
        "신고해 주셔서 감사합니다 — 그것은 사기입니다: 유일한 공식 채널은 "
        "공식 웹사이트 https://www.loshombres.com.br/와 스튜디오 WhatsApp({url})입니다. 그 외에는 절대 결제하지 마세요. 가능하시면 가짜 "
        "프로필의 @ 또는 링크를 여기로 보내 주세요. 신고를 팀에 등록했습니다."
    ),
    "faq_golpe_jtm": (
        "신고해 주셔서 감사합니다 — 그것은 사기입니다: 유일한 공식 채널은 "
        "공식 웹사이트 https://jontattomasso.com/와 판매 봇 @Jontattomasso_bot입니다. 그 외에는 절대 결제하지 마세요. 가능하시면 가짜 "
        "프로필의 @ 또는 링크를 여기로 보내 주세요. 신고를 팀에 등록했습니다."
    ),
    "faq_vazamento_jtm": (
        "신고해 주셔서 감사합니다. VIP 콘텐츠는 구독자 전용이며 공유는 "
        "금지되어 있습니다 — 유출한 사람은 제거됩니다. 보신 링크나 @를 보내 주세요. "
        "신고를 팀에 등록했습니다."
    ),
    "faq_sinal_lh": (
        "예약을 위해 스튜디오는 Pix로 R$ 30,00부터 시작하는 보증금을 요청합니다 — 나머지는 "
        "당일 스튜디오에서 결제합니다. 공식 Pix 키는 예약 절차 안에서만 표시됩니다"
        "(여기서는 절대 표시되지 않습니다). 예약을 완료하려면 "
        "{label}: {url}로 연락하세요"
    ),
    "faq_preco_jtm": (
        "VIP 요금제는 다음과 같습니다: {plans} (BRL도 가능: {alt}). "
        "구독하려면 공식 판매 봇 {bot}을 사용하세요 — 결제와 그룹 접근이 거기서 이루어집니다."
    ),
    "faq_vip_jtm": (
        "VIP는 Jonathan의 전용 Telegram 그룹으로, 그의 전체 동영상과 사진이 있습니다"
        " — 무료 프로필에는 올라가지 않는 콘텐츠입니다. "
        "요금제: {plans}. 구독은 판매 봇 {bot}을 통해 하세요."
    ),
    "faq_horarios_lh": (
        "영업시간은 다음과 같습니다: 월요일부터 금요일 9:00부터 19:00까지, 토요일 9:00부터 15:00까지. "
        "일요일은 휴무입니다. 서비스는 예약제로만 운영됩니다 — 시간을 선택하세요 "
        "예약 시스템에서: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "공식 카탈로그의 일부 가격: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "모든 테크닉이 포함된 전체 목록은 https://www.loshombres.com.br/tabela.html에 있습니다"
    ),
    "faq_identidade_lh": (
        "저는 Los Hombres의 가상 비서입니다 — 스튜디오의 "
        "공식 정보로 24시간 답변하는 봇입니다. 저는 Jonathan이 아닙니다. 팀과 이야기하려면 "
        "{label}: {url}을(를) 사용하세요 (영업시간: "
        "월–금 9:00–19:00, 토 9:00–15:00)."
    ),
    "faq_identidade_jtm": (
        "저는 Jontattomasso 브랜드의 가상 비서입니다 — 24시간 답변하는 봇입니다. "
        "저는 Jonathan이 아니며 그는 여기서 직접 답변하지 않습니다. 구독 및 "
        "VIP 접근은 판매 봇 {bot}을 통해 이루어지며, 공식 웹사이트는 https://jontattomasso.com/입니다."
    ),
    "media_lh_photo": (
        "파일을 받았습니다. 보증금/결제 영수증이라면 "
        "{label}: {url}을(를) 통해서도 보내 주세요 — 스튜디오가 거기서 확인합니다. "
        "다른 것이라면 필요한 것을 텍스트로 알려 주세요."
    ),
    "media_lh_audio": (
        "오디오를 받았지만, 여기서 아직 음성 메시지를 들을 수 없습니다. "
        "텍스트로 입력해 주시겠어요? 급하시면 스튜디오 WhatsApp은 {url}입니다."
    ),
    "media_lh_video": (
        "동영상을 받았지만, 여기서 동영상을 볼 수 없습니다. 필요한 것을 "
        "텍스트로 알려 주세요 — 또는 WhatsApp으로 스튜디오에 연락하세요: {url}."
    ),
    "media_lh_sticker": "받았습니다! 어떻게 도와드릴지 텍스트로 알려 주세요: 테크닉, 가격, 지점 또는 예약.",
    "media_lh_generic": "메시지를 받았습니다. 어떻게 도와드릴지 텍스트로 알려 주세요.",
    "media_jtm_photo": (
        "이미지를 받았습니다. 결제 또는 접근 오류의 스크린샷이라면 "
        "무슨 일이 있었는지 텍스트로 설명해 주세요. 구독 지원은 공식 봇 "
        "{bot}에 있습니다 — 거기서 \"Já sou assinante\" 버튼을 사용하세요."
    ),
    "media_jtm_audio": (
        "오디오를 받았지만, 여기서 아직 음성 메시지를 들을 수 없습니다. "
        "필요한 것을 텍스트로 입력해 주시겠어요?"
    ),
    "media_jtm_video": (
        "동영상을 받았지만, 여기서 동영상을 보거나 보낼 수 없습니다. "
        "Jonathan의 공식 콘텐츠는 VIP, OnlyFans 및 Privacy에 있습니다 — "
        "링크는 웹사이트 https://jontattomasso.com/에 있습니다."
    ),
    "media_jtm_sticker": "받았습니다! 어떻게 도와드릴지 텍스트로 알려 주세요: VIP, 무료 콘텐츠, 타투 또는 기타 프로젝트.",
    "media_jtm_generic": "메시지를 받았습니다. 어떻게 도와드릴지 텍스트로 알려 주세요.",
    "ai_fallback_lh": "안녕하세요! 무엇을 도와드릴까요? 옵션을 눌러 선택하거나 찾으시는 내용을 알려주세요.",
    "ai_fallback_jtm": "안녕하세요! 무엇을 도와드릴까요? 옵션을 눌러 선택하거나 찾으시는 내용을 알려주세요.",
    "empty_text": "질문을 텍스트로 보내 주시면 도와드리겠습니다.",
    "smalltalk_thanks": "천만에요! 다른 도움이 필요하시면 여기로 메시지 주세요. 😊",
    "smalltalk_bye": "또 봐요! 필요하실 때 언제든 여기로 메시지 주세요. 👋",
    "agenda_header": "{unit}의 경우, 일정에 가장 잘 맞는 날짜는 다음과 같습니다 (제안일 뿐입니다 — 스튜디오가 확정합니다):",
    "agenda_line": "{marker} {date} — {units}의 날 ({note})",
    "agenda_note_none": "공유 일정에 등록된 예약이 없습니다",
    "agenda_note_busy": "일정에 이미 있습니다: {titles}",
    "agenda_no_units": "정의된 서비스가 없습니다",
    "agenda_close": "\n시간을 확정하려면 공식 예약 시스템을 사용하세요: https://www.loshombres.com.br/agendar — 또는 {label}: {url}",
}

_ZH: dict[str, str] = {
    "lang_chosen": "✅ 好的！从现在起，我将用{name}为您服务。如需更改语言，只需发送 /idioma。",
    "faq_parcerias_jtm": "推广合作由 JG Multisserviços 负责——有两个不同的方向：\n\n📣 聘请我——您的品牌或公司聘请 Jonathan 作为推广人。展示页包含账号、形式和覆盖范围：https://jontattomasso.com/parcerias/me-contrate/ · 价格面议 · 接受以物易物 · 提案：agenciajontattomasso@gmail.com\n\n📝 注册您的频道——您有频道或账号，想受聘推广他的品牌？请附上链接、领域、受众、数据和您的价目表注册频道：https://jontattomasso.com/parcerias/cadastre-seu-canal/ · 团队会审核，如有匹配会联系您——注册不保证聘用或时间。\n\n总页面：https://jontattomasso.com/parcerias/\n\n合作拍摄和模特录制是另一回事：请通过官方网站的模特表单。",
    "faq_parcerias_lh": "品牌合作与推广由 JG Multisserviços 负责，不属于按摩服务。官方页面 https://jontattomasso.com/parcerias/ 有两个方向：聘请 Jonathan 作为推广人，或注册您的频道来推广品牌。该主题的机器人是 @JontattomassoIA_bot。我在这里只处理 Los Hombres 的技法、价格和预约。",
    "handoff_parcerias_jtm": "合作的价格、谈判和签约由 JG Multisserviços 团队直接处理——不是这个机器人。请将提案发送到官方邮箱 agenciajontattomasso@gmail.com 或通过页面 https://jontattomasso.com/parcerias/ ——我已将您的联系方式登记给团队。",
    "faq_parc_contratar": "想让 Jonathan 推广您的品牌吗？官方展示页是 https://jontattomasso.com/parcerias/me-contrate/ —— 上面有各账号、推广形式和网络覆盖（粉丝共 3,882,023）。价格面议（sob consulta）：由 JG Multisserviços 团队通过 agenciajontattomasso@gmail.com 处理。也接受置换（permuta）。请把提案发到那里。",
    "faq_parc_cadastro": "要注册您的频道来推广 Jonathan 的品牌，请使用官方表单：https://jontattomasso.com/parcerias/cadastre-seu-canal/ —— 需填写频道/主页、链接、领域、受众与数据、您的价格表（tabela）和联系方式。注册是被动的：团队会审核，匹配时才联系——注册不保证录用或时间。",
    "faq_parc_permuta": "置换（permuta）可以接受——官方展示页上有。但价格和条件由 JG Multisserviços 团队直接处理：agenciajontattomasso@gmail.com 或页面 https://jontattomasso.com/parcerias/me-contrate/。我在这里不定价。",
    "faq_parc_formatos": "推广形式在展示页上：stories（单条和带链接的系列）、Reels/TikTok/Shorts（他的推广或您的成品内容）、置顶帖、组合、测评/体验、直播/出席、带使用权的 UGC 和主页链接。总覆盖：粉丝 3,882,023。详情：https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "没有保证的期限（prazo garantido）：团队会审核每个提案和注册，匹配时回复。为加快进度，请把资料发全（品牌或频道、领域、数据和目标）到 agenciajontattomasso@gmail.com。",
    "faq_parc_escopo": "取决于品牌：Jontattomasso 和数字产品是国际性的（alcance internacional）；Tauroo（纹身）和 Dionisio（摄影）服务 BH、Betim、Contagem 及都市区；Los Hombres 是本地/区域性的。巴西以外的品牌在数字领域同样受欢迎。",
    "faq_parc_modelos": "合作模式：付费、联盟（afiliado —— 数字产品，经 Kiwify 50%）、置换（permuta）、混合和大使。哪种适用于您由团队决定：agenciajontattomasso@gmail.com。",
    "lang_search_ask": "🔎 输入你想要的语言名称（例如 Polski、Türkçe、한국어、中文）：",
    "lang_search_choose": "我找到了不止一种这个名称的语言——点选你的：",
    "lang_search_not_found": "🤔 没有找到这种语言。请查看下面的列表，或点击 🔎 搜索 再试一个名称：",
    "lang_search_did_you_mean": "🤔 你是想找这些语言中的一种吗？点击你的语言 — 或点击 🔎 搜索 再试一个名称：",
    "start_lh": (
        "您好！欢迎来到 Los Hombres。我可以为您提供技术、价格、"
        "门店（Savassi 和 Betim）以及预约方面的帮助。有什么可以帮您的？\n\n"
        "我全天 24 小时在线。工作室团队在营业时间内通过 WhatsApp 回复："
        "周一至周五 9:00–19:00；周六 9:00–15:00。"
    ),
    "start_jtm": (
        "您好！我是 Jontattomasso 的虚拟助手。我可以回答有关"
        "VIP 订阅、内容和纹身的问题。有什么可以帮您的？\n\n"
        "我全天 24 小时在线——但我不是 Jonathan 本人在回复。订阅和"
        "VIP 访问通过销售机器人 @Jontattomasso_bot 办理。"
    ),
    "help_lh": (
        "我可以在以下方面为您提供帮助：\n"
        "• 技术和价格 — 官方价目表和每种技术的链接\n"
        "• 哪种技术适合您 — https://www.loshombres.com.br/quiz.html 上的测试\n"
        "• 预约 — 时间和门店（Savassi 和 Betim）\n"
        "• 偏好/病史表 — 您所选技术的链接，使用您的语言\n"
        "• 现金返还和推荐 — 规则和客户区\n"
        "• 与工作室联系 — WhatsApp (31) 98324-4713，周一至周五 9:00–19:00，周六 9:00–15:00\n"
        "只需将您的问题以文字形式发送给我。"
    ),
    "help_jtm": (
        "我可以在以下方面为您提供帮助：\n"
        "• VIP 套餐和内容 — 询问我价格或群组里有什么\n"
        "• 免费内容和预览 — 官方频道和免费个人资料\n"
        "• OnlyFans、Privacy、X 和 Bluesky — 官方链接\n"
        "• 纹身 (Tauroo) — 报价仅通过工作室 WhatsApp (31) 99126-6270\n"
        "• 摄影 (Dionisio Fotografia) — 拍摄、生日和婚礼\n"
        "• 按摩 (Los Hombres) — 机器人 @LosHombresIA_bot 或 WhatsApp (31) 98324-4713\n"
        "• 与 Jonathan 拍摄、课程和合作 — 通过官方网站\n"
        "• 订阅支持（已付款但无法访问、访问问题、退款） — @Jontattomasso_bot\n"
        "官方网站：https://jontattomasso.com/"
    ),
    "handoff_generic": "这由官方渠道处理：{target}。还有什么可以帮您的吗？",
    "handoff_support": (
        "这是您的订阅支持 — 官方机器人负责处理："
        "{label}: {url}。在那里，请使用 \"Já sou assinante\" 按钮，如果有的话，请发送付款收据。"
        "还有什么可以帮您的吗？"
    ),
    "handoff_hours_note": " 团队在营业时间内通过 WhatsApp 回复：周一至周五 9:00–19:00；周六 9:00–15:00。",
    "faq_18_lh": (
        "Los Hombres 的服务仅限成年人（18 岁以上）。"
        "如果您未满 18 岁，我无法在此为您提供帮助。"
    ),
    "faq_18_jtm": (
        "Jontattomasso 的内容和订阅仅限成年人（18 岁以上）。"
        "如果您未满 18 岁，我无法在此为您提供帮助。"
    ),
    "faq_limite_lh": (
        "Los Hombres 是一家按摩工作室：我们使用目录中的技术，"
        "并在每次服务前约定接触区域和界限。这不是陪护服务，也不包括性服务。"
        "如需查看技术，官方列表为 https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "线下见面不属于 Jontattomasso 提供的服务。他的内容在线上"
        "（Telegram 上的 VIP、OnlyFans 和 Privacy）。线下服务来自他的品牌——"
        "纹身 (Tauroo Tattoo)、摄影 (Dionisio Fotografia) 和按摩 (Los Hombres)——"
        "每个都通过其官方渠道提供。"
    ),
    "faq_emergencia_jtm": "很抱歉您正在经历这些。如果症状严重或持续存在，请立即就医或前往急诊室 (SAMU: 192)——不要在这里等待回复。如需联系团队，官方渠道是 {label}: {url}。我已将您的消息登记给团队。",
    "faq_emergencia_lh": (
        "很抱歉您正在经历这些。如果症状严重或"
        "持续存在，请立即就医或前往急诊室 (SAMU: 192)——"
        "不要在这里等待回复。同时请通过 "
        "{label}: {url} 通知工作室，以便他们跟进您的情况。"
        "我已将您的消息登记给团队。"
    ),
    "faq_golpe_lh": (
        "感谢您的举报——这是诈骗：唯一的官方渠道是"
        "官方网站 https://www.loshombres.com.br/ 和工作室 WhatsApp ({url})。切勿在这些渠道之外付款。如果可以，请将假冒"
        "资料的 @ 或链接发送给我。我已将您的举报登记给团队。"
    ),
    "faq_golpe_jtm": (
        "感谢您的举报——这是诈骗：唯一的官方渠道是"
        "官方网站 https://jontattomasso.com/ 和销售机器人 @Jontattomasso_bot。切勿在这些渠道之外付款。如果可以，请将假冒"
        "资料的 @ 或链接发送给我。我已将您的举报登记给团队。"
    ),
    "faq_vazamento_jtm": (
        "感谢您的举报。VIP 内容仅供订阅者专享，禁止分享"
        "——泄露者将被移除。请将您看到的链接或 @ 发送给我。"
        "我已将举报登记给团队。"
    ),
    "faq_sinal_lh": (
        "预订时，工作室要求通过 Pix 支付 R$ 30,00 起的定金——其余款项"
        "在当天于工作室支付。官方 Pix 密钥仅在预订流程内显示"
        "（绝不会在这里显示）。如需完成预订，请联系 "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "VIP 套餐为：{plans}（也可用 BRL：{alt}）。"
        "如需订阅，请使用官方销售机器人 {bot}——付款和群组访问都在那里完成。"
    ),
    "faq_vip_jtm": (
        "VIP 是 Jonathan 的专属 Telegram 群组，包含他的完整视频和照片"
        "——这些内容不会发布到免费个人资料上。"
        "套餐：{plans}。订阅请通过销售机器人 {bot}。"
    ),
    "faq_horarios_lh": (
        "我们的营业时间是：周一至周五 9:00 至 19:00；周六 9:00 至 15:00。"
        "周日休息。服务仅限预约——请选择您的时间"
        "在预订系统中：https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "官方目录中的部分价格：Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400。"
        "包含所有技术的完整列表位于 https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "我是 Los Hombres 的虚拟助手——一个全天 24 小时用"
        "工作室官方信息回复的机器人。我不是 Jonathan。如需与团队联系，"
        "请使用 {label}: {url}（营业时间："
        "周一至周五 9:00–19:00，周六 9:00–15:00）。"
    ),
    "faq_identidade_jtm": (
        "我是 Jontattomasso 品牌的虚拟助手——一个全天 24 小时回复的机器人。"
        "我不是 Jonathan，他不会在这里亲自回复。订阅和"
        "VIP 访问通过销售机器人 {bot}；官方网站是 https://jontattomasso.com/。"
    ),
    "media_lh_photo": (
        "我已收到您的文件。如果这是定金/付款收据，也请通过 "
        "{label}: {url} 发送——工作室会在那里确认。"
        "如果是其他内容，请以文字告诉我您需要什么。"
    ),
    "media_lh_audio": (
        "我已收到您的语音，但我在这里还无法收听语音消息。"
        "您可以打字吗？如果紧急，工作室的 WhatsApp 是 {url}。"
    ),
    "media_lh_video": (
        "我已收到您的视频，但我在这里无法观看视频。请以"
        "文字告诉我您需要什么——或通过 WhatsApp 联系工作室：{url}。"
    ),
    "media_lh_sticker": "收到了！请以文字告诉我如何帮助您：技术、价格、门店或预约。",
    "media_lh_generic": "我已收到您的消息。请以文字告诉我如何帮助您。",
    "media_jtm_photo": (
        "我已收到您的图片。如果这是付款或访问错误的截图，"
        "请以文字描述发生了什么。订阅支持在官方机器人 "
        "{bot}——在那里，请使用 \"Já sou assinante\" 按钮。"
    ),
    "media_jtm_audio": (
        "我已收到您的语音，但我在这里还无法收听语音消息。"
        "您可以打字说明您需要什么吗？"
    ),
    "media_jtm_video": (
        "我已收到您的视频，但我在这里无法观看或发送视频。"
        "Jonathan 的官方内容在 VIP、OnlyFans 和 Privacy 上——"
        "链接在网站 https://jontattomasso.com/ 上。"
    ),
    "media_jtm_sticker": "收到了！请以文字告诉我如何帮助您：VIP、免费内容、纹身或其他项目。",
    "media_jtm_generic": "我已收到您的消息。请以文字告诉我如何帮助您。",
    "ai_fallback_lh": "您好！我能帮您什么？请点击一个选项，或告诉我您在找什么。",
    "ai_fallback_jtm": "您好！我能帮您什么？请点击一个选项，或告诉我您在找什么。",
    "empty_text": "请将您的问题以文字形式发送给我，我会帮助您。",
    "smalltalk_thanks": "不客气！如果还需要什么，就在这里给我发消息。😊",
    "smalltalk_bye": "再见！需要时随时在这里给我发消息。👋",
    "agenda_header": "对于 {unit}，与日程最匹配的日期是（仅为建议——由工作室确认）：",
    "agenda_line": "{marker} {date} — {units} 的日子（{note}）",
    "agenda_note_none": "共享日历中没有登记的预约",
    "agenda_note_busy": "日历中已有：{titles}",
    "agenda_no_units": "未定义服务",
    "agenda_close": "\n如需锁定时间，请使用官方预订系统：https://www.loshombres.com.br/agendar — 或 {label}: {url}",
}

_BN: dict[str, str] = {
    "lang_chosen": "✅ চমৎকার! এখন থেকে আমি আপনাকে {name} ভাষায় সাহায্য করব। ভাষা পরিবর্তন করতে শুধু /idioma পাঠান।",
    "faq_parcerias_jtm": "প্রচার অংশীদারিত্ব JG Multisserviços পরিচালনা করে — এবং এর দুটি আলাদা দিক আছে:\n\n📣 আমাকে নিয়োগ করুন — আপনার ব্র্যান্ড বা কোম্পানি Jonathan-কে প্রমোটার হিসেবে নিয়োগ করে। প্রোফাইল, ফরম্যাট ও রিচসহ শোকেস: https://jontattomasso.com/parcerias/me-contrate/ · দাম অনুরোধে · বিনিময় গ্রহণযোগ্য · প্রস্তাব: agenciajontattomasso@gmail.com\n\n📝 আপনার চ্যানেল নিবন্ধন করুন — আপনার চ্যানেল বা প্রোফাইল আছে এবং তার ব্র্যান্ড প্রচারের জন্য নিয়োগ পেতে চান? লিংক, নিশ, দর্শক, মেট্রিক্স ও আপনার মূল্য তালিকাসহ চ্যানেল নিবন্ধন করুন: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · দল পর্যালোচনা করে এবং মিল থাকলে যোগাযোগ করে — নিবন্ধন নিয়োগ বা সময়সীমার গ্যারান্টি দেয় না।\n\nসাধারণ পৃষ্ঠা: https://jontattomasso.com/parcerias/\n\nমডেল হিসেবে কোলাব ও রেকর্ডিং আলাদা বিষয়: তা অফিসিয়াল ওয়েবসাইটের মডেল ফর্মের মাধ্যমে হয়।",
    "faq_parcerias_lh": "ব্র্যান্ড অংশীদারিত্ব ও প্রচার JG Multisserviços-এর কাজ, ম্যাসাজ সেবার নয়। অফিসিয়াল পৃষ্ঠায় https://jontattomasso.com/parcerias/ — দুটি দিকসহ: Jonathan-কে প্রমোটার হিসেবে নিয়োগ করা অথবা ব্র্যান্ড প্রচারের জন্য আপনার চ্যানেল নিবন্ধন করা। ওই বিষয়ের বট হলো @JontattomassoIA_bot। এখানে আমি শুধু Los Hombres-এর কৌশল, দাম ও বুকিং দেখি।",
    "handoff_parcerias_jtm": "অংশীদারিত্বের দাম, আলোচনা ও চূড়ান্তকরণ সরাসরি JG Multisserviços-এর দল সামলায় — এই বট নয়। আপনার প্রস্তাব অফিসিয়াল ইমেইল agenciajontattomasso@gmail.com-এ অথবা পৃষ্ঠা https://jontattomasso.com/parcerias/ দিয়ে পাঠান — এবং আমি আপনার যোগাযোগ দলের কাছে নথিভুক্ত করেছি।",
    "faq_parc_contratar": "আপনি কি চান Jonathan আপনার ব্র্যান্ড প্রচার করুক? অফিসিয়াল শোকেস হলো https://jontattomasso.com/parcerias/me-contrate/ — সেখানে প্রোফাইল, প্রচারের ফরম্যাট এবং নেটওয়ার্কের পৌঁছ (3,882,023 ফলোয়ার) আছে। দাম অনুরোধে (sob consulta): JG Multisserviços দল সামলায়, agenciajontattomasso@gmail.com-এ। বিনিময় (permuta)ও গ্রহণযোগ্য। আপনার প্রস্তাব সেখানে পাঠান।",
    "faq_parc_cadastro": "Jonathan-এর ব্র্যান্ড প্রচারের জন্য আপনার চ্যানেল নিবন্ধন করতে অফিসিয়াল ফর্ম ব্যবহার করুন: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — চ্যানেল/প্রোফাইল, লিঙ্ক, নিশ, দর্শক ও মেট্রিক্স, আপনার মূল্য তালিকা (tabela) এবং যোগাযোগ। নিবন্ধন প্যাসিভ: দল পর্যালোচনা করে এবং মিল থাকলে যোগাযোগ করে — নিবন্ধন নিয়োগ বা সময়সীমার গ্যারান্টি দেয় না।",
    "faq_parc_permuta": "বিনিময় (permuta) গ্রহণযোগ্য, হ্যাঁ — এটি অফিসিয়াল শোকেসে আছে। তবে দাম ও শর্ত সরাসরি JG Multisserviços দল সামলায়: agenciajontattomasso@gmail.com অথবা পৃষ্ঠা https://jontattomasso.com/parcerias/me-contrate/। আমি এখানে দাম বন্ধ করি না।",
    "faq_parc_formatos": "প্রচারের ফরম্যাট শোকেসে আছে: stories (একক এবং লিঙ্কসহ সিরিজ), Reels/TikTok/Shorts (তার publi অথবা আপনার তৈরি কনটেন্ট), ফিক্সড পোস্ট, কম্বো, রিভিউ/অভিজ্ঞতা, লাইভ/উপস্থিতি, ব্যবহারের অধিকারসহ UGC এবং বায়োতে লিঙ্ক। মোট পৌঁছ: 3,882,023 ফলোয়ার। বিস্তারিত: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "কোনো prazo garantido (গ্যারান্টিযুক্ত সময়সীমা) নেই: দল প্রতিটি প্রস্তাব ও নিবন্ধন পর্যালোচনা করে এবং মিল থাকলে উত্তর দেয়। দ্রুত করতে সবকিছু সম্পূর্ণ পাঠান (ব্র্যান্ড বা চ্যানেল, নিশ, সংখ্যা ও লক্ষ্য) agenciajontattomasso@gmail.com-এ।",
    "faq_parc_escopo": "এটি ব্র্যান্ডের উপর নির্ভর করে: Jontattomasso এবং ডিজিটাল পণ্য আন্তর্জাতিক (alcance internacional); Tauroo (ট্যাটু) এবং Dionisio (ফটোগ্রাফি) BH, Betim, Contagem ও মেট্রো অঞ্চলে সেবা দেয়; Los Hombres স্থানীয়/আঞ্চলিক। ব্রাজিলের বাইরের ব্র্যান্ড ডিজিটাল ফ্রন্টে স্বাগত।",
    "faq_parc_modelos": "অংশীদারিত্বের মডেল: অর্থপ্রদান, অ্যাফিলিয়েট (afiliado — ডিজিটাল পণ্য, Kiwify-তে 50%), বিনিময় (permuta), হাইব্রিড এবং অ্যাম্বাসেডর। আপনার ক্ষেত্রে কোনটি প্রযোজ্য দল নির্ধারণ করে: agenciajontattomasso@gmail.com।",
    "lang_search_ask": "🔎 আপনি যে ভাষা চান তার নাম লিখুন (যেমন Polski, Türkçe, 한국어, বাংলা):",
    "lang_search_choose": "আমি এই নামের একাধিক ভাষা পেয়েছি — আপনারটিতে ট্যাপ করুন:",
    "lang_search_not_found": "🤔 আমি সেই ভাষাটি খুঁজে পাইনি। নিচের তালিকা দেখুন অথবা 🔎 খুঁজুন-এ ট্যাপ করে অন্য নাম চেষ্টা করুন:",
    "lang_search_did_you_mean": "🤔 আপনি কি এই ভাষাগুলির একটির কথা বলতে চেয়েছিলেন? আপনারটিতে ট্যাপ করুন — অথবা 🔎 খুঁজুন-এ ট্যাপ করে অন্য নাম চেষ্টা করুন:",
    "start_lh": (
        "হ্যালো! Los Hombres-এ স্বাগতম। আমি কৌশল, মূল্য, "
        "অবস্থান (Savassi এবং Betim) এবং বুকিংয়ে সাহায্য করতে পারি। কীভাবে সাহায্য করতে পারি?\n\n"
        "আমি এখানে 24 ঘণ্টা আছি। স্টুডিও টিম খোলার সময়ে WhatsApp-এ উত্তর দেয়: "
        "সোম–শুক্র, সকাল 9টা–সন্ধ্যা 7টা; শনি, সকাল 9টা–বিকেল 3টে।"
    ),
    "start_jtm": (
        "হ্যালো! আমি Jontattomasso-এর ভার্চুয়াল সহকারী। আমি "
        "VIP সাবস্ক্রিপশন, কন্টেন্ট এবং ট্যাটু সম্পর্কে প্রশ্নের উত্তর দিতে পারি। কীভাবে সাহায্য করতে পারি?\n\n"
        "আমি এখানে 24 ঘণ্টা আছি — কিন্তু আমি Jonathan নই যিনি ব্যক্তিগতভাবে উত্তর দেন। সাবস্ক্রিপশন এবং "
        "VIP অ্যাক্সেস বিক্রয় বট @Jontattomasso_bot-এর মাধ্যমে হয়।"
    ),
    "help_lh": (
        "আমি আপনাকে সাহায্য করতে পারি:\n"
        "• কৌশল এবং মূল্য — অফিসিয়াল মূল্য তালিকা এবং প্রতিটি কৌশলের লিঙ্ক\n"
        "• কোন কৌশলটি আপনার জন্য উপযুক্ত — https://www.loshombres.com.br/quiz.html-এ কুইজ\n"
        "• বুকিং — সময় এবং অবস্থান (Savassi এবং Betim)\n"
        "• পছন্দ/অ্যানামনেসিস ফর্ম — আপনার কৌশলের লিঙ্ক, আপনার ভাষায়\n"
        "• ক্যাশব্যাক এবং রেফারেল — নিয়ম এবং ক্লায়েন্ট এরিয়া\n"
        "• স্টুডিওর সাথে কথা বলুন — WhatsApp (31) 98324-4713, সোম থেকে শুক্র সকাল 9টা–সন্ধ্যা 7টা এবং শনি সকাল 9টা–বিকেল 3টে\n"
        "শুধু আপনার প্রশ্নটি টেক্সটে পাঠান।"
    ),
    "help_jtm": (
        "আমি আপনাকে সাহায্য করতে পারি:\n"
        "• VIP প্ল্যান এবং কন্টেন্ট — আমাকে মূল্য জিজ্ঞাসা করুন বা গ্রুপে কী আছে\n"
        "• বিনামূল্যে কন্টেন্ট এবং প্রিভিউ — অফিসিয়াল চ্যানেল এবং বিনামূল্যে প্রোফাইল\n"
        "• OnlyFans, Privacy, X এবং Bluesky — অফিসিয়াল লিঙ্ক\n"
        "• ট্যাটু (Tauroo) — কোট শুধুমাত্র স্টুডিও WhatsApp (31) 99126-6270 এর মাধ্যমে\n"
        "• ফটোগ্রাফি (Dionisio Fotografia) — শুট, জন্মদিন এবং বিবাহ\n"
        "• ম্যাসাজ (Los Hombres) — বট @LosHombresIA_bot অথবা WhatsApp (31) 98324-4713\n"
        "• Jonathan-এর সাথে রেকর্ডিং, কোর্স এবং পার্টনারশিপ — অফিসিয়াল ওয়েবসাইটের মাধ্যমে\n"
        "• সাবস্ক্রিপশন সাপোর্ট (পেমেন্ট করেছি কিন্তু অ্যাক্সেস নেই, অ্যাক্সেস, রিফান্ড) — @Jontattomasso_bot\n"
        "অফিসিয়াল ওয়েবসাইট: https://jontattomasso.com/"
    ),
    "handoff_generic": "এটি অফিসিয়াল চ্যানেল পরিচালনা করে: {target}। আমি কি আপনাকে অন্য কিছুতে সাহায্য করতে পারি?",
    "handoff_support": (
        "এটি আপনার সাবস্ক্রিপশনের জন্য সাপোর্ট — অফিসিয়াল বট এটি পরিচালনা করে: "
        "{label}: {url}। সেখানে, \"Já sou assinante\" বোতামটি ব্যবহার করুন এবং, যদি থাকে, পেমেন্টের রসিদ পাঠান। "
        "আমি কি আপনাকে অন্য কিছুতে সাহায্য করতে পারি?"
    ),
    "handoff_hours_note": " টিম খোলার সময়ে WhatsApp-এ উত্তর দেয়: সোম–শুক্র, সকাল 9টা–সন্ধ্যা 7টা; শনি, সকাল 9টা–বিকেল 3টে।",
    "faq_18_lh": (
        "Los Hombres-এর সেবা শুধুমাত্র প্রাপ্তবয়স্কদের জন্য (18+)। "
        "আপনার বয়স 18 বছরের কম হলে, আমি এখানে আপনাকে সাহায্য করতে পারব না।"
    ),
    "faq_18_jtm": (
        "Jontattomasso-এর কন্টেন্ট এবং সাবস্ক্রিপশন শুধুমাত্র প্রাপ্তবয়স্কদের জন্য (18+)। "
        "আপনার বয়স 18 বছরের কম হলে, আমি এখানে আপনাকে সাহায্য করতে পারব না।"
    ),
    "faq_limite_lh": (
        "Los Hombres একটি ম্যাসাজ স্টুডিও: আমরা ক্যাটালগের কৌশলগুলি নিয়ে কাজ করি, "
        "প্রতিটি সেশনের আগে সম্মত স্পর্শের ক্ষেত্র এবং সীমা সহ। এটি কোনো এসকর্ট সেবা নয় এবং এতে যৌনতা অন্তর্ভুক্ত নয়। "
        "কৌশলগুলি দেখতে, অফিসিয়াল তালিকা হল https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "ব্যক্তিগত সাক্ষাৎ Jontattomasso যা অফার করেন তার অংশ নয়। তার কন্টেন্ট অনলাইনে রয়েছে "
        "(Telegram-এ VIP, OnlyFans এবং Privacy)। ব্যক্তিগত সেবাগুলি তার ব্র্যান্ডগুলির — "
        "ট্যাটু (Tauroo Tattoo), ফটোগ্রাফি (Dionisio Fotografia) এবং ম্যাসাজ (Los Hombres) — "
        "প্রতিটি তার অফিসিয়াল চ্যানেলের মাধ্যমে।"
    ),
    "faq_emergencia_jtm": "আপনি যা অতিক্রম করছেন তার জন্য আমি দুঃখিত। যদি লক্ষণগুলি শক্তিশালী হয় বা অব্যাহত থাকে, এখনই চিকিৎসা সহায়তা নিন বা জরুরি বিভাগে যান (SAMU: 192) — এখানে উত্তরের জন্য অপেক্ষা করবেন না। আপনার যদি টিমের সাথে যোগাযোগ করতে হয়, অফিসিয়াল চ্যানেল হলো {label}: {url}। আমি ইতিমধ্যে আপনার বার্তা টিমের কাছে নথিভুক্ত করেছি।",
    "faq_emergencia_lh": (
        "আপনি যা অতিক্রম করছেন তার জন্য আমি দুঃখিত। যদি লক্ষণগুলি শক্তিশালী হয় বা "
        "অব্যাহত থাকে, এখনই চিকিৎসা সহায়তা নিন বা জরুরি বিভাগে যান (SAMU: 192) — "
        "এখানে উত্তরের জন্য অপেক্ষা করবেন না। স্টুডিওকেও জানান "
        "{label}: {url} এর মাধ্যমে যাতে তারা আপনার কেসটি অনুসরণ করতে পারে। "
        "আমি ইতিমধ্যে আপনার বার্তা টিমের কাছে নথিভুক্ত করেছি।"
    ),
    "faq_golpe_lh": (
        "রিপোর্ট করার জন্য ধন্যবাদ — এটি একটি প্রতারণা: একমাত্র অফিসিয়াল চ্যানেল হল "
        "অফিসিয়াল ওয়েবসাইট https://www.loshombres.com.br/ এবং স্টুডিও WhatsApp ({url})। এগুলির বাইরে কখনও কিছু পরিশোধ করবেন না। যদি পারেন, আমাকে এখানে ভুয়া "
        "প্রোফাইলের @ বা লিঙ্ক পাঠান। আমি আপনার রিপোর্ট টিমের কাছে নথিভুক্ত করেছি।"
    ),
    "faq_golpe_jtm": (
        "রিপোর্ট করার জন্য ধন্যবাদ — এটি একটি প্রতারণা: একমাত্র অফিসিয়াল চ্যানেল হল "
        "অফিসিয়াল ওয়েবসাইট https://jontattomasso.com/ এবং বিক্রয় বট @Jontattomasso_bot। এগুলির বাইরে কখনও কিছু পরিশোধ করবেন না। যদি পারেন, আমাকে এখানে ভুয়া "
        "প্রোফাইলের @ বা লিঙ্ক পাঠান। আমি আপনার রিপোর্ট টিমের কাছে নথিভুক্ত করেছি।"
    ),
    "faq_vazamento_jtm": (
        "রিপোর্ট করার জন্য ধন্যবাদ। VIP কন্টেন্ট শুধুমাত্র সাবস্ক্রাইবারদের জন্য এবং শেয়ার করা "
        "নিষিদ্ধ — যারা ফাঁস করে তাদের সরিয়ে দেওয়া হয়। অনুগ্রহ করে আমাকে লিঙ্ক বা @ পাঠান যেখানে আপনি এটি দেখেছেন। "
        "আমি রিপোর্টটি টিমের কাছে নথিভুক্ত করেছি।"
    ),
    "faq_sinal_lh": (
        "বুক করতে, স্টুডিও Pix-এর মাধ্যমে R$ 30,00 থেকে শুরু করে একটি আমানত চায় — বাকি অংশ "
        "সেদিনই, স্টুডিওতে পরিশোধ করা হয়। অফিসিয়াল Pix কী শুধুমাত্র বুকিং প্রক্রিয়ার ভিতরে প্রদর্শিত হয় "
        "(এখানে কখনও নয়)। আপনার বুকিং সম্পূর্ণ করতে, যোগাযোগ করুন "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "VIP প্ল্যানগুলি হল: {plans} (BRL-তেও উপলব্ধ: {alt})। "
        "সাবস্ক্রাইব করতে, অফিসিয়াল বিক্রয় বট {bot} ব্যবহার করুন — পেমেন্ট এবং গ্রুপ অ্যাক্সেস সেখানে হয়।"
    ),
    "faq_vip_jtm": (
        "VIP হল Jonathan-এর এক্সক্লুসিভ Telegram গ্রুপ, তার সম্পূর্ণ ভিডিও এবং ফটো সহ "
        "— যে কন্টেন্ট বিনামূল্যে প্রোফাইলে যায় না। "
        "প্ল্যান: {plans}। সাবস্ক্রাইব করতে, বিক্রয় বট {bot}-এর মাধ্যমে।"
    ),
    "faq_horarios_lh": (
        "আমাদের খোলার সময় হল: সোমবার থেকে শুক্রবার, সকাল 9টা থেকে সন্ধ্যা 7টা; শনিবার, সকাল 9টা থেকে বিকেল 3টে। "
        "রবিবার আমরা বন্ধ থাকি। সেবা শুধুমাত্র অ্যাপয়েন্টমেন্টের মাধ্যমে — আপনার সময় বেছে নিন "
        "বুকিং সিস্টেমে: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "অফিসিয়াল ক্যাটালগ থেকে কিছু মূল্য: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400। "
        "সমস্ত কৌশল সহ সম্পূর্ণ তালিকা https://www.loshombres.com.br/tabela.html-এ রয়েছে"
    ),
    "faq_identidade_lh": (
        "আমি Los Hombres-এর ভার্চুয়াল সহকারী — একটি বট যা স্টুডিওর "
        "অফিসিয়াল তথ্য দিয়ে 24 ঘণ্টা উত্তর দেয়। আমি Jonathan নই। টিমের সাথে কথা বলতে, "
        "{label}: {url} ব্যবহার করুন (খোলার সময়: "
        "সোম–শুক্র সকাল 9টা–সন্ধ্যা 7টা, শনি সকাল 9টা–বিকেল 3টে)।"
    ),
    "faq_identidade_jtm": (
        "আমি Jontattomasso ব্র্যান্ডের ভার্চুয়াল সহকারী — একটি বট যা 24 ঘণ্টা উত্তর দেয়। "
        "আমি Jonathan নই এবং তিনি এখানে ব্যক্তিগতভাবে উত্তর দেন না। সাবস্ক্রিপশন এবং "
        "VIP অ্যাক্সেস বিক্রয় বট {bot}-এর মাধ্যমে; অফিসিয়াল ওয়েবসাইট হল https://jontattomasso.com/।"
    ),
    "media_lh_photo": (
        "আমি আপনার ফাইল পেয়েছি। যদি এটি আমানত/পেমেন্টের রসিদ হয়, অনুগ্রহ করে এটিও পাঠান "
        "{label}: {url} এর মাধ্যমে — সেখানে স্টুডিও এটি নিশ্চিত করে। "
        "যদি এটি অন্য কিছু হয়, আমাকে টেক্সটে বলুন আপনার কী প্রয়োজন।"
    ),
    "media_lh_audio": (
        "আমি আপনার অডিও পেয়েছি, কিন্তু আমি এখনও এখানে অডিও শুনতে পারি না। "
        "আপনি কি এটি টাইপ করতে পারেন? যদি জরুরি হয়, স্টুডিও WhatsApp হল {url}।"
    ),
    "media_lh_video": (
        "আমি আপনার ভিডিও পেয়েছি, কিন্তু আমি এখানে ভিডিও দেখতে পারি না। আমাকে "
        "টেক্সটে বলুন আপনার কী প্রয়োজন — অথবা WhatsApp-এ স্টুডিওর সাথে যোগাযোগ করুন: {url}।"
    ),
    "media_lh_sticker": "পেয়েছি! আমাকে টেক্সটে বলুন কীভাবে সাহায্য করতে পারি: কৌশল, মূল্য, অবস্থান বা বুকিং।",
    "media_lh_generic": "আমি আপনার বার্তা পেয়েছি। আমাকে টেক্সটে বলুন কীভাবে সাহায্য করতে পারি।",
    "media_jtm_photo": (
        "আমি আপনার ছবি পেয়েছি। যদি এটি পেমেন্ট বা অ্যাক্সেস ত্রুটির স্ক্রিনশট হয়, "
        "অনুগ্রহ করে টেক্সটে বর্ণনা করুন কী ঘটেছে। সাবস্ক্রিপশন সাপোর্ট অফিসিয়াল বটে রয়েছে "
        "{bot} — সেখানে, \"Já sou assinante\" বোতামটি ব্যবহার করুন।"
    ),
    "media_jtm_audio": (
        "আমি আপনার অডিও পেয়েছি, কিন্তু আমি এখনও এখানে অডিও শুনতে পারি না। "
        "আপনি কি টাইপ করতে পারেন আপনার কী প্রয়োজন?"
    ),
    "media_jtm_video": (
        "আমি আপনার ভিডিও পেয়েছি, কিন্তু আমি এখানে ভিডিও দেখতে বা পাঠাতে পারি না। "
        "Jonathan-এর অফিসিয়াল কন্টেন্ট VIP, OnlyFans এবং Privacy-তে রয়েছে — "
        "ওয়েবসাইট https://jontattomasso.com/-এ লিঙ্ক রয়েছে।"
    ),
    "media_jtm_sticker": "পেয়েছি! আমাকে টেক্সটে বলুন কীভাবে সাহায্য করতে পারি: VIP, বিনামূল্যে কন্টেন্ট, ট্যাটু বা অন্যান্য প্রকল্প।",
    "media_jtm_generic": "আমি আপনার বার্তা পেয়েছি। আমাকে টেক্সটে বলুন কীভাবে সাহায্য করতে পারি।",
    "ai_fallback_lh": "হ্যালো! আমি কীভাবে সাহায্য করতে পারি? একটি বিকল্পে ট্যাপ করুন অথবা আপনি কী খুঁজছেন তা বলুন।",
    "ai_fallback_jtm": "হ্যালো! আমি কীভাবে সাহায্য করতে পারি? একটি বিকল্পে ট্যাপ করুন অথবা আপনি কী খুঁজছেন তা বলুন।",
    "empty_text": "অনুগ্রহ করে আপনার প্রশ্নটি টেক্সটে পাঠান এবং আমি আপনাকে সাহায্য করব।",
    "smalltalk_thanks": "আপনাকেও ধন্যবাদ! আর কিছু লাগলে এখানেই মেসেজ করুন। 😊",
    "smalltalk_bye": "আবার দেখা হবে! প্রয়োজন হলে এখানেই মেসেজ করুন। 👋",
    "agenda_header": "{unit}-এর জন্য, এজেন্ডার সাথে সবচেয়ে ভালো মেলে এমন তারিখগুলি হল (শুধুমাত্র পরামর্শ — স্টুডিও নিশ্চিত করে):",
    "agenda_line": "{marker} {date} — {units}-এর দিন ({note})",
    "agenda_note_none": "শেয়ার করা এজেন্ডায় কোনো অ্যাপয়েন্টমেন্ট নথিভুক্ত নেই",
    "agenda_note_busy": "এজেন্ডায় ইতিমধ্যে আছে: {titles}",
    "agenda_no_units": "কোনো সেবা নির্ধারিত নেই",
    "agenda_close": "\nসময়টি লক করতে, অফিসিয়াল বুকিং সিস্টেম ব্যবহার করুন: https://www.loshombres.com.br/agendar — অথবা {label}: {url}",
}

_UR: dict[str, str] = {
    "lang_chosen": "✅ بہترین! اب سے میں آپ کی مدد {name} میں کروں گا۔ زبان تبدیل کرنے کے لیے بس /idioma بھیجیں۔",
    "faq_parcerias_jtm": "پروموشن شراکت داری JG Multisserviços کے ذمے ہے — اور اس کے دو مختلف رخ ہیں:\n\n📣 مجھے ہائر کریں — آپ کا برانڈ یا کمپنی Jonathan کو بطور پروموٹر ہائر کرتی ہے۔ پروفائلز، فارمیٹس اور رسائی کے ساتھ شوکیس: https://jontattomasso.com/parcerias/me-contrate/ · قیمتیں درخواست پر · بارٹر قابل قبول · تجاویز: agenciajontattomasso@gmail.com\n\n📝 اپنا چینل رجسٹر کریں — آپ کے پاس چینل یا پروفائل ہے اور آپ اس کے برانڈز کی تشہیر کے لیے ہائر ہونا چاہتے ہیں؟ اپنے چینل کو لنکس، niche، سامعین، میٹرکس اور اپنی قیمت فہرست کے ساتھ رجسٹر کریں: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · ٹیم جائزہ لیتی ہے اور موزوں ہونے پر رابطہ کرتی ہے — رجسٹریشن نہ ہائرنگ کی ضمانت ہے نہ مدت کی۔\n\nعام صفحہ: https://jontattomasso.com/parcerias/\n\nماڈل کے طور پر کولاب اور ریکارڈنگ الگ موضوع ہے: وہ سرکاری ویب سائٹ کے ماڈل فارم سے ہوتا ہے۔",
    "faq_parcerias_lh": "برانڈ شراکت داری اور تشہیر JG Multisserviços کا کام ہے، مساج سروس کا نہیں۔ یہ سرکاری صفحے https://jontattomasso.com/parcerias/ پر ہے — دو محاذوں کے ساتھ: Jonathan کو پروموٹر کے طور پر ہائر کرنا یا برانڈز کی تشہیر کے لیے اپنا چینل رجسٹر کرنا۔ اس موضوع کا بوٹ @JontattomassoIA_bot ہے۔ یہاں میں صرف Los Hombres کی تکنیک، قیمتیں اور بکنگ دیکھتا ہوں۔",
    "handoff_parcerias_jtm": "شراکت داری کی شرحیں، مذاکرات اور حتمی مراحل براہ راست JG Multisserviços کی ٹیم دیکھتی ہے — یہ بوٹ نہیں۔ اپنی تجویز سرکاری ای میل agenciajontattomasso@gmail.com پر یا صفحے https://jontattomasso.com/parcerias/ کے ذریعے بھیجیں — اور میں نے آپ کا رابطہ ٹیم کے پاس درج کر دیا ہے۔",
    "faq_parc_contratar": "کیا آپ چاہتے ہیں کہ Jonathan آپ کے برانڈ کی تشہیر کرے؟ سرکاری شوکیس https://jontattomasso.com/parcerias/me-contrate/ ہے — وہاں پروفائلز، تشہیری فارمیٹس اور نیٹ ورک کی رسائی (3,882,023 فالوورز) موجود ہے۔ قیمتیں درخواست پر (sob consulta): JG Multisserviços کی ٹیم سنبھالتی ہے، agenciajontattomasso@gmail.com پر۔ تبادلہ (permuta) بھی قبول ہے۔ اپنی تجویز وہاں بھیجیں۔",
    "faq_parc_cadastro": "Jonathan کے برانڈز کی تشہیر کے لیے اپنا چینل رجسٹر کرنے کے لیے سرکاری فارم استعمال کریں: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — چینل/پروفائل، لنکس، niche، سامعین اور میٹرکس، آپ کی قیمت فہرست (tabela) اور رابطہ۔ رجسٹریشن غیر فعال ہے: ٹیم جائزہ لیتی ہے اور موزوں ہونے پر رابطہ کرتی ہے — رجسٹریشن ملازمت یا مدت کی ضمانت نہیں دیتی۔",
    "faq_parc_permuta": "تبادلہ (permuta) قبول ہے، جی ہاں — یہ سرکاری شوکیس میں ہے۔ لیکن قیمتیں اور شرائط براہ راست JG Multisserviços کی ٹیم سنبھالتی ہے: agenciajontattomasso@gmail.com یا صفحہ https://jontattomasso.com/parcerias/me-contrate/۔ میں یہاں قیمتیں بند نہیں کرتا۔",
    "faq_parc_formatos": "تشہیری فارمیٹس شوکیس میں ہیں: stories (اکیلی اور لنک والی سیریز)، Reels/TikTok/Shorts (اس کی publi یا آپ کا تیار مواد)، فکسڈ پوسٹ، کمبوز، review/تجربہ، live/حاضری، استعمال کے حقوق کے ساتھ UGC اور bio میں لنک۔ کل رسائی: 3,882,023 فالوورز۔ تفصیلات: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "کوئی prazo garantido (یقینی مدت) نہیں: ٹیم ہر تجویز اور رجسٹریشن کا جائزہ لیتی ہے اور موزوں ہونے پر جواب دیتی ہے۔ تیزی کے لیے سب کچھ مکمل بھیجیں (برانڈ یا چینل، niche، اعداد اور مقصد) agenciajontattomasso@gmail.com پر۔",
    "faq_parc_escopo": "یہ برانڈ پر منحصر ہے: Jontattomasso اور ڈیجیٹل مصنوعات بین الاقوامی ہیں (alcance internacional)؛ Tauroo (ٹیٹو) اور Dionisio (فوٹوگرافی) BH، Betim، Contagem اور میٹرو خطے میں خدمات دیتے ہیں؛ Los Hombres مقامی/علاقائی ہے۔ برازیل سے باہر کے برانڈز ڈیجیٹل محاذوں پر خوش آمدید ہیں۔",
    "faq_parc_modelos": "شراکت کے ماڈل: ادا شدہ، الحاق (afiliado — ڈیجیٹل مصنوعات، Kiwify کے ذریعے 50%)، تبادلہ (permuta)، ہائبرڈ اور سفیر۔ آپ کے کیس پر کون سا لاگو ہوتا ہے ٹیم طے کرتی ہے: agenciajontattomasso@gmail.com۔",
    "lang_search_ask": "🔎 اپنی مطلوبہ زبان کا نام لکھیں (مثلاً Polski، Türkçe، 한국어، اردو):",
    "lang_search_choose": "مجھے اس نام کی ایک سے زیادہ زبانیں ملیں — اپنی زبان پر ٹیپ کریں:",
    "lang_search_not_found": "🤔 مجھے وہ زبان نہیں ملی۔ نیچے دی گئی فہرست دیکھیں یا 🔎 تلاش پر ٹیپ کر کے کوئی اور نام آزمائیں:",
    "lang_search_did_you_mean": "🤔 کیا آپ کا مطلب ان میں سے کوئی زبان تھا؟ اپنی زبان پر ٹیپ کریں — یا 🔎 تلاش پر ٹیپ کر کے کوئی اور نام آزمائیں:",
    "start_lh": (
        "السلام علیکم! Los Hombres میں خوش آمدید۔ میں تکنیکوں، قیمتوں، "
        "مقامات (Savassi اور Betim) اور بکنگ میں مدد کر سکتا ہوں۔ میں آپ کی کیا مدد کر سکتا ہوں؟\n\n"
        "میں یہاں 24 گھنٹے موجود ہوں۔ اسٹوڈیو کی ٹیم اوقات کار میں WhatsApp پر جواب دیتی ہے: "
        "پیر–جمعہ، صبح 9–شام 7؛ ہفتہ، صبح 9–سہ پہر 3۔"
    ),
    "start_jtm": (
        "السلام علیکم! میں Jontattomasso کا ورچوئل اسسٹنٹ ہوں۔ میں "
        "VIP سبسکرپشن، مواد اور ٹیٹو کے بارے میں سوالات کے جوابات دے سکتا ہوں۔ میں آپ کی کیا مدد کر سکتا ہوں؟\n\n"
        "میں یہاں 24 گھنٹے موجود ہوں — لیکن میں Jonathan نہیں ہوں جو ذاتی طور پر جواب دے۔ سبسکرپشن اور "
        "VIP رسائی سیلز بوٹ @Jontattomasso_bot کے ذریعے ہوتی ہے۔"
    ),
    "help_lh": (
        "میں آپ کی ان میں مدد کر سکتا ہوں:\n"
        "• تکنیکیں اور قیمتیں — سرکاری قیمت کی فہرست اور ہر تکنیک کے لنکس\n"
        "• کون سی تکنیک آپ کے لیے موزوں ہے — https://www.loshombres.com.br/quiz.html پر کوئز\n"
        "• بکنگ — اوقات اور مقامات (Savassi اور Betim)\n"
        "• ترجیحات/anamnesis فارم — آپ کی تکنیک کا لنک، آپ کی زبان میں\n"
        "• کیش بیک اور ریفرلز — قواعد اور کلائنٹ ایریا\n"
        "• اسٹوڈیو سے بات کریں — WhatsApp (31) 98324-4713، پیر تا جمعہ صبح 9–شام 7 اور ہفتہ صبح 9–سہ پہر 3\n"
        "بس اپنا سوال متن میں بھیجیں۔"
    ),
    "help_jtm": (
        "میں آپ کی ان میں مدد کر سکتا ہوں:\n"
        "• VIP منصوبے اور مواد — مجھ سے قیمت پوچھیں یا گروپ میں کیا ہے\n"
        "• مفت مواد اور جھلکیاں — سرکاری چینل اور مفت پروفائلز\n"
        "• OnlyFans، Privacy، X اور Bluesky — سرکاری لنکس\n"
        "• ٹیٹو (Tauroo) — قیمتیں صرف اسٹوڈیو WhatsApp (31) 99126-6270 کے ذریعے\n"
        "• فوٹوگرافی (Dionisio Fotografia) — شوٹس، سالگرہ اور شادیاں\n"
        "• مساج (Los Hombres) — بوٹ @LosHombresIA_bot یا WhatsApp (31) 98324-4713\n"
        "• Jonathan کے ساتھ ریکارڈنگ، کورس اور شراکت داری — سرکاری ویب سائٹ کے ذریعے\n"
        "• سبسکرپشن سپورٹ (ادائیگی کی لیکن رسائی نہیں، رسائی، رقم کی واپسی) — @Jontattomasso_bot\n"
        "سرکاری ویب سائٹ: https://jontattomasso.com/"
    ),
    "handoff_generic": "اسے سرکاری چینل سنبھالتا ہے: {target}۔ کیا میں آپ کی کسی اور چیز میں مدد کر سکتا ہوں؟",
    "handoff_support": (
        "یہ آپ کی سبسکرپشن کے لیے سپورٹ ہے — سرکاری بوٹ اسے سنبھالتا ہے: "
        "{label}: {url}۔ وہاں، \"Já sou assinante\" بٹن استعمال کریں اور، اگر موجود ہو، ادائیگی کی رسید بھیجیں۔ "
        "کیا میں آپ کی کسی اور چیز میں مدد کر سکتا ہوں؟"
    ),
    "handoff_hours_note": " ٹیم اوقات کار میں WhatsApp پر جواب دیتی ہے: پیر–جمعہ، صبح 9–شام 7؛ ہفتہ، صبح 9–سہ پہر 3۔",
    "faq_18_lh": (
        "Los Hombres کی خدمات صرف بالغوں (18+) کے لیے ہیں۔ "
        "اگر آپ کی عمر 18 سال سے کم ہے، تو میں یہاں آپ کی مدد نہیں کر سکتا۔"
    ),
    "faq_18_jtm": (
        "Jontattomasso کا مواد اور سبسکرپشن صرف بالغوں (18+) کے لیے ہیں۔ "
        "اگر آپ کی عمر 18 سال سے کم ہے، تو میں یہاں آپ کی مدد نہیں کر سکتا۔"
    ),
    "faq_limite_lh": (
        "Los Hombres ایک مساج اسٹوڈیو ہے: ہم کیٹلاگ کی تکنیکوں کے ساتھ کام کرتے ہیں، "
        "ہر سیشن سے پہلے طے شدہ لمس کے علاقوں اور حدود کے ساتھ۔ یہ ایسکارٹ سروس نہیں ہے اور اس میں جنسی عمل شامل نہیں ہے۔ "
        "تکنیکیں دیکھنے کے لیے، سرکاری فہرست ہے https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "ذاتی ملاقاتیں Jontattomasso کی پیشکش کا حصہ نہیں ہیں۔ اس کا مواد آن لائن ہے "
        "(Telegram پر VIP، OnlyFans اور Privacy)۔ ذاتی خدمات اس کے برانڈز کی ہیں — "
        "ٹیٹو (Tauroo Tattoo)، فوٹوگرافی (Dionisio Fotografia) اور مساج (Los Hombres) — "
        "ہر ایک اپنے سرکاری چینل کے ذریعے۔"
    ),
    "faq_emergencia_jtm": "مجھے افسوس ہے کہ آپ اس سے گزر رہے ہیں۔ اگر علامات شدید ہیں یا برقرار رہتی ہیں، تو ابھی طبی مدد حاصل کریں یا ایمرجنسی روم جائیں (SAMU: 192) — یہاں جواب کا انتظار نہ کریں۔ اگر آپ کو ٹیم سے رابطہ کرنا ہے تو سرکاری چینل ہے {label}: {url}۔ میں نے آپ کا پیغام پہلے ہی ٹیم کے پاس درج کر دیا ہے۔",
    "faq_emergencia_lh": (
        "مجھے افسوس ہے کہ آپ اس سے گزر رہے ہیں۔ اگر علامات شدید ہیں یا "
        "برقرار رہتی ہیں، تو ابھی طبی مدد حاصل کریں یا ایمرجنسی روم جائیں (SAMU: 192) — "
        "یہاں جواب کا انتظار نہ کریں۔ اسٹوڈیو کو بھی مطلع کریں "
        "{label}: {url} کے ذریعے تاکہ وہ آپ کے کیس کی پیروی کر سکیں۔ "
        "میں نے آپ کا پیغام پہلے ہی ٹیم کے پاس درج کر دیا ہے۔"
    ),
    "faq_golpe_lh": (
        "رپورٹ کرنے کا شکریہ — یہ ایک فراڈ ہے: واحد سرکاری چینلز ہیں "
        "سرکاری ویب سائٹ https://www.loshombres.com.br/ اور اسٹوڈیو WhatsApp ({url})۔ ان کے باہر کبھی کچھ ادا نہ کریں۔ اگر ہو سکے، مجھے یہاں جعلی "
        "پروفائل کا @ یا لنک بھیجیں۔ میں نے آپ کی رپورٹ ٹیم کے پاس درج کر دی ہے۔"
    ),
    "faq_golpe_jtm": (
        "رپورٹ کرنے کا شکریہ — یہ ایک فراڈ ہے: واحد سرکاری چینلز ہیں "
        "سرکاری ویب سائٹ https://jontattomasso.com/ اور سیلز بوٹ @Jontattomasso_bot۔ ان کے باہر کبھی کچھ ادا نہ کریں۔ اگر ہو سکے، مجھے یہاں جعلی "
        "پروفائل کا @ یا لنک بھیجیں۔ میں نے آپ کی رپورٹ ٹیم کے پاس درج کر دی ہے۔"
    ),
    "faq_vazamento_jtm": (
        "رپورٹ کرنے کا شکریہ۔ VIP مواد صرف سبسکرائبرز کے لیے مخصوص ہے اور شیئر کرنا "
        "ممنوع ہے — لیک کرنے والوں کو ہٹا دیا جاتا ہے۔ براہ کرم مجھے وہ لنک یا @ بھیجیں جہاں آپ نے اسے دیکھا۔ "
        "میں نے رپورٹ ٹیم کے پاس درج کر دی ہے۔"
    ),
    "faq_sinal_lh": (
        "بکنگ کے لیے، اسٹوڈیو Pix کے ذریعے R$ 30,00 سے شروع ہونے والا ڈپازٹ مانگتا ہے — باقی "
        "اسی دن، اسٹوڈیو میں ادا کیا جاتا ہے۔ سرکاری Pix کلید صرف بکنگ کے عمل کے اندر ظاہر ہوتی ہے "
        "(یہاں کبھی نہیں)۔ اپنی بکنگ مکمل کرنے کے لیے، رابطہ کریں "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "VIP منصوبے ہیں: {plans} (BRL میں بھی دستیاب: {alt})۔ "
        "سبسکرائب کرنے کے لیے، سرکاری سیلز بوٹ {bot} استعمال کریں — ادائیگی اور گروپ رسائی وہیں ہوتی ہے۔"
    ),
    "faq_vip_jtm": (
        "VIP Jonathan کا خصوصی Telegram گروپ ہے، اس کی مکمل ویڈیوز اور تصاویر کے ساتھ "
        "— وہ مواد جو مفت پروفائلز پر نہیں جاتا۔ "
        "منصوبے: {plans}۔ سبسکرائب کرنے کے لیے، سیلز بوٹ {bot} کے ذریعے۔"
    ),
    "faq_horarios_lh": (
        "ہمارے اوقات کار ہیں: پیر سے جمعہ، صبح 9 سے شام 7؛ ہفتہ، صبح 9 سے سہ پہر 3۔ "
        "ہم اتوار کو بند رہتے ہیں۔ سروس صرف اپائنٹمنٹ سے ہے — اپنا وقت منتخب کریں "
        "بکنگ سسٹم میں: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "سرکاری کیٹلاگ سے کچھ قیمتیں: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400۔ "
        "مکمل فہرست، تمام تکنیکوں کے ساتھ، https://www.loshombres.com.br/tabela.html پر ہے"
    ),
    "faq_identidade_lh": (
        "میں Los Hombres کا ورچوئل اسسٹنٹ ہوں — ایک بوٹ جو اسٹوڈیو کی "
        "سرکاری معلومات کے ساتھ 24 گھنٹے جواب دیتا ہے۔ میں Jonathan نہیں ہوں۔ ٹیم سے بات کرنے کے لیے، "
        "{label}: {url} استعمال کریں (اوقات کار: "
        "پیر–جمعہ صبح 9–شام 7، ہفتہ صبح 9–سہ پہر 3)۔"
    ),
    "faq_identidade_jtm": (
        "میں Jontattomasso برانڈ کا ورچوئل اسسٹنٹ ہوں — ایک بوٹ جو 24 گھنٹے جواب دیتا ہے۔ "
        "میں Jonathan نہیں ہوں اور وہ یہاں ذاتی طور پر جواب نہیں دیتا۔ سبسکرپشن اور "
        "VIP رسائی سیلز بوٹ {bot} کے ذریعے ہے؛ سرکاری ویب سائٹ https://jontattomasso.com/ ہے۔"
    ),
    "media_lh_photo": (
        "مجھے آپ کی فائل موصول ہو گئی ہے۔ اگر یہ ڈپازٹ/ادائیگی کی رسید ہے، براہ کرم اسے بھی بھیجیں "
        "{label}: {url} کے ذریعے — وہیں اسٹوڈیو اس کی تصدیق کرتا ہے۔ "
        "اگر یہ کچھ اور ہے، مجھے متن میں بتائیں کہ آپ کو کیا چاہیے۔"
    ),
    "media_lh_audio": (
        "مجھے آپ کا آڈیو موصول ہو گیا ہے، لیکن میں یہاں ابھی آڈیو نہیں سن سکتا۔ "
        "کیا آپ اسے ٹائپ کر سکتے ہیں؟ اگر فوری ہے، تو اسٹوڈیو WhatsApp ہے {url}۔"
    ),
    "media_lh_video": (
        "مجھے آپ کی ویڈیو موصول ہو گئی ہے، لیکن میں یہاں ویڈیوز نہیں دیکھ سکتا۔ مجھے "
        "متن میں بتائیں کہ آپ کو کیا چاہیے — یا WhatsApp پر اسٹوڈیو سے رابطہ کریں: {url}۔"
    ),
    "media_lh_sticker": "موصول ہو گیا! مجھے متن میں بتائیں کہ میں کیسے مدد کر سکتا ہوں: تکنیکیں، قیمتیں، مقامات یا بکنگ۔",
    "media_lh_generic": "مجھے آپ کا پیغام موصول ہو گیا ہے۔ مجھے متن میں بتائیں کہ میں کیسے مدد کر سکتا ہوں۔",
    "media_jtm_photo": (
        "مجھے آپ کی تصویر موصول ہو گئی ہے۔ اگر یہ ادائیگی یا رسائی کی خرابی کا اسکرین شاٹ ہے، "
        "براہ کرم متن میں بیان کریں کہ کیا ہوا۔ سبسکرپشن سپورٹ سرکاری بوٹ پر ہے "
        "{bot} — وہاں، \"Já sou assinante\" بٹن استعمال کریں۔"
    ),
    "media_jtm_audio": (
        "مجھے آپ کا آڈیو موصول ہو گیا ہے، لیکن میں یہاں ابھی آڈیو نہیں سن سکتا۔ "
        "کیا آپ ٹائپ کر سکتے ہیں کہ آپ کو کیا چاہیے؟"
    ),
    "media_jtm_video": (
        "مجھے آپ کی ویڈیو موصول ہو گئی ہے، لیکن میں یہاں ویڈیوز نہ دیکھ سکتا ہوں نہ بھیج سکتا ہوں۔ "
        "Jonathan کا سرکاری مواد VIP، OnlyFans اور Privacy پر ہے — "
        "ویب سائٹ https://jontattomasso.com/ پر لنکس ہیں۔"
    ),
    "media_jtm_sticker": "موصول ہو گیا! مجھے متن میں بتائیں کہ میں کیسے مدد کر سکتا ہوں: VIP، مفت مواد، ٹیٹو یا دیگر منصوبے۔",
    "media_jtm_generic": "مجھے آپ کا پیغام موصول ہو گیا ہے۔ مجھے متن میں بتائیں کہ میں کیسے مدد کر سکتا ہوں۔",
    "ai_fallback_lh": "السلام علیکم! میں آپ کی کیسے مدد کر سکتا ہوں؟ کسی آپشن پر ٹیپ کریں یا مجھے بتائیں کہ آپ کیا تلاش کر رہے ہیں۔",
    "ai_fallback_jtm": "السلام علیکم! میں آپ کی کیسے مدد کر سکتا ہوں؟ کسی آپشن پر ٹیپ کریں یا مجھے بتائیں کہ آپ کیا تلاش کر رہے ہیں۔",
    "empty_text": "براہ کرم اپنا سوال متن میں بھیجیں اور میں آپ کی مدد کروں گا۔",
    "smalltalk_thanks": "خوش آمدید! اگر مزید کچھ چاہیے ہو تو یہیں پیغام بھیجیں۔ 😊",
    "smalltalk_bye": "اللہ حافظ! جب بھی ضرورت ہو، یہیں پیغام بھیجیں۔ 👋",
    "agenda_header": "{unit} کے لیے، ایجنڈے سے بہترین میل کھانے والی تاریخیں ہیں (صرف تجویز — اسٹوڈیو تصدیق کرتا ہے):",
    "agenda_line": "{marker} {date} — {units} کا دن ({note})",
    "agenda_note_none": "مشترکہ ایجنڈے میں کوئی اپائنٹمنٹ درج نہیں",
    "agenda_note_busy": "ایجنڈے میں پہلے سے ہے: {titles}",
    "agenda_no_units": "کوئی سروس متعین نہیں",
    "agenda_close": "\nوقت لاک کرنے کے لیے، سرکاری بکنگ سسٹم استعمال کریں: https://www.loshombres.com.br/agendar — یا {label}: {url}",
}

_VI: dict[str, str] = {
    "lang_chosen": "✅ Hoàn hảo! Từ bây giờ tôi sẽ hỗ trợ bạn bằng {name}. Để đổi ngôn ngữ, chỉ cần gửi /idioma.",
    "faq_parcerias_jtm": "Quan hệ đối tác quảng bá do JG Multisserviços phụ trách — và có hai hướng khác nhau:\n\n📣 THUÊ TÔI — thương hiệu hoặc công ty của bạn thuê Jonathan làm người quảng bá. Trang giới thiệu với hồ sơ, định dạng và phạm vi tiếp cận: https://jontattomasso.com/parcerias/me-contrate/ · Giá theo yêu cầu · Chấp nhận trao đổi hàng hóa · Đề xuất: agenciajontattomasso@gmail.com\n\n📝 ĐĂNG KÝ KÊNH CỦA BẠN — bạn có kênh hoặc hồ sơ và muốn được thuê để quảng bá các thương hiệu của anh ấy? Đăng ký kênh kèm liên kết, lĩnh vực, khán giả, số liệu và bảng giá của bạn: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Đội ngũ sẽ xem xét và liên hệ nếu phù hợp — đăng ký không đảm bảo được thuê hay thời hạn.\n\nTrang tổng quan: https://jontattomasso.com/parcerias/\n\nCollab và ghi hình với vai trò người mẫu là chuyện khác: qua biểu mẫu người mẫu trên trang web chính thức.",
    "faq_parcerias_lh": "Đối tác thương hiệu và quảng bá do JG Multisserviços phụ trách, không phải dịch vụ massage. Tại trang chính thức https://jontattomasso.com/parcerias/ — với hai hướng: thuê Jonathan làm người quảng bá hoặc đăng ký kênh của bạn để quảng bá các thương hiệu. Bot cho chủ đề đó là @JontattomassoIA_bot. Ở đây tôi chỉ xử lý kỹ thuật, giá và đặt lịch của Los Hombres.",
    "handoff_parcerias_jtm": "Giá cả, đàm phán và chốt hợp tác do đội ngũ JG Multisserviços trực tiếp xử lý — không phải bot này. Gửi đề xuất của bạn tới email chính thức agenciajontattomasso@gmail.com hoặc qua trang https://jontattomasso.com/parcerias/ — và tôi đã ghi lại liên hệ của bạn cho đội ngũ.",
    "faq_parc_contratar": "Bạn muốn Jonathan quảng bá thương hiệu của mình? Trang giới thiệu chính thức là https://jontattomasso.com/parcerias/me-contrate/ — có hồ sơ, các định dạng quảng bá và tầm phủ sóng của mạng lưới (3.882.023 người theo dõi). Giá theo yêu cầu (sob consulta): đội JG Multisserviços xử lý, qua agenciajontattomasso@gmail.com. Trao đổi (permuta) cũng được chấp nhận. Hãy gửi đề xuất của bạn đến đó.",
    "faq_parc_cadastro": "Để đăng ký kênh của bạn nhằm quảng bá các thương hiệu của Jonathan, hãy dùng biểu mẫu chính thức: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — kênh/hồ sơ, liên kết, lĩnh vực, khán giả và số liệu, bảng giá của bạn (tabela) và liên hệ. Đăng ký là thụ động: đội ngũ xem xét và liên hệ khi phù hợp — đăng ký không đảm bảo được thuê hay thời hạn.",
    "faq_parc_permuta": "Trao đổi (permuta) được chấp nhận, vâng — có trên trang giới thiệu chính thức. Nhưng giá và điều kiện do đội JG Multisserviços xử lý trực tiếp: agenciajontattomasso@gmail.com hoặc trang https://jontattomasso.com/parcerias/me-contrate/. Tôi không chốt giá ở đây.",
    "faq_parc_formatos": "Các định dạng quảng bá có trên trang giới thiệu: stories (đơn lẻ và chuỗi có liên kết), Reels/TikTok/Shorts (bài quảng bá của anh ấy hoặc nội dung có sẵn của bạn), bài ghim, combo, review/trải nghiệm, live/xuất hiện, UGC kèm quyền sử dụng và liên kết trong bio. Tổng tầm phủ sóng: 3.882.023 người theo dõi. Chi tiết: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Không có prazo garantido (thời hạn đảm bảo): đội ngũ xem xét từng đề xuất và đăng ký, trả lời khi phù hợp. Để nhanh hơn, gửi đầy đủ (thương hiệu hoặc kênh, lĩnh vực, số liệu và mục tiêu) tới agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Tùy thương hiệu: Jontattomasso và sản phẩm số là quốc tế (alcance internacional); Tauroo (xăm) và Dionisio (nhiếp ảnh) phục vụ BH, Betim, Contagem và vùng đô thị; Los Hombres là địa phương/khu vực. Thương hiệu ngoài Brazil được chào đón ở mảng số.",
    "faq_parc_modelos": "Các mô hình hợp tác: trả phí, liên kết (afiliado — sản phẩm số, 50% qua Kiwify), trao đổi (permuta), lai và đại sứ. Mô hình nào áp dụng cho bạn do đội ngũ quyết định: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Nhập tên ngôn ngữ bạn muốn (ví dụ: Polski, Türkçe, 한국어, Tiếng Việt):",
    "lang_search_choose": "Tôi tìm thấy nhiều hơn một ngôn ngữ có tên đó — chạm vào ngôn ngữ của bạn:",
    "lang_search_not_found": "🤔 Tôi không tìm thấy ngôn ngữ đó. Xem danh sách bên dưới hoặc chạm 🔎 Tìm kiếm và thử tên khác:",
    "lang_search_did_you_mean": "🤔 Ý bạn là một trong các ngôn ngữ này? Chạm vào ngôn ngữ của bạn — hoặc 🔎 Tìm kiếm để thử tên khác:",
    "start_lh": (
        "Xin chào! Chào mừng đến với Los Hombres. Tôi có thể giúp bạn về kỹ thuật, giá cả, "
        "địa điểm (Savassi và Betim) và đặt lịch. Tôi có thể giúp gì cho bạn?\n\n"
        "Tôi ở đây 24 giờ. Đội ngũ studio trả lời qua WhatsApp trong giờ làm việc: "
        "Thứ 2–Thứ 6, 9h–19h; Thứ 7, 9h–15h."
    ),
    "start_jtm": (
        "Xin chào! Tôi là trợ lý ảo của Jontattomasso. Tôi có thể trả lời các câu hỏi về "
        "đăng ký VIP, nội dung và hình xăm. Tôi có thể giúp gì cho bạn?\n\n"
        "Tôi ở đây 24 giờ — nhưng tôi không phải Jonathan trả lời cá nhân. Đăng ký và "
        "quyền truy cập VIP thông qua bot bán hàng @Jontattomasso_bot."
    ),
    "help_lh": (
        "Tôi có thể giúp bạn về:\n"
        "• Kỹ thuật và giá — bảng giá chính thức và liên kết của từng kỹ thuật\n"
        "• Kỹ thuật nào phù hợp với bạn — bài kiểm tra tại https://www.loshombres.com.br/quiz.html\n"
        "• Đặt lịch — thời gian và địa điểm (Savassi và Betim)\n"
        "• Biểu mẫu sở thích/hồ sơ sức khỏe — liên kết kỹ thuật của bạn, bằng ngôn ngữ của bạn\n"
        "• Cashback và giới thiệu — quy tắc và Khu vực Khách hàng\n"
        "• Nói chuyện với studio — WhatsApp (31) 98324-4713, Thứ 2 đến Thứ 6 9h–19h và Thứ 7 9h–15h\n"
        "Chỉ cần gửi câu hỏi của bạn bằng văn bản."
    ),
    "help_jtm": (
        "Tôi có thể giúp bạn về:\n"
        "• Gói VIP và nội dung — hỏi tôi giá hoặc có gì trong nhóm\n"
        "• Nội dung miễn phí và xem trước — kênh chính thức và hồ sơ miễn phí\n"
        "• OnlyFans, Privacy, X và Bluesky — liên kết chính thức\n"
        "• Hình xăm (Tauroo) — báo giá chỉ qua WhatsApp của studio (31) 99126-6270\n"
        "• Nhiếp ảnh (Dionisio Fotografia) — chụp ảnh, sinh nhật và đám cưới\n"
        "• Massage (Los Hombres) — bot @LosHombresIA_bot hoặc WhatsApp (31) 98324-4713\n"
        "• Quay phim với Jonathan, khóa học và hợp tác — qua trang web chính thức\n"
        "• Hỗ trợ đăng ký (đã thanh toán nhưng không có quyền truy cập, truy cập, hoàn tiền) — @Jontattomasso_bot\n"
        "Trang web chính thức: https://jontattomasso.com/"
    ),
    "handoff_generic": "Việc đó do kênh chính thức xử lý: {target}. Tôi có thể giúp gì khác cho bạn không?",
    "handoff_support": (
        "Đó là hỗ trợ cho đăng ký của bạn — bot chính thức xử lý việc đó: "
        "{label}: {url}. Tại đó, hãy dùng nút \"Já sou assinante\" và, nếu có, gửi biên lai thanh toán. "
        "Tôi có thể giúp gì khác cho bạn không?"
    ),
    "handoff_hours_note": " Đội ngũ trả lời qua WhatsApp trong giờ làm việc: Thứ 2–Thứ 6, 9h–19h; Thứ 7, 9h–15h.",
    "faq_18_lh": (
        "Dịch vụ của Los Hombres chỉ dành cho người lớn (18+). "
        "Nếu bạn dưới 18 tuổi, tôi không thể hỗ trợ bạn ở đây."
    ),
    "faq_18_jtm": (
        "Nội dung và đăng ký của Jontattomasso chỉ dành cho người lớn (18+). "
        "Nếu bạn dưới 18 tuổi, tôi không thể hỗ trợ bạn ở đây."
    ),
    "faq_limite_lh": (
        "Los Hombres là một studio massage: chúng tôi làm việc với các kỹ thuật trong danh mục, "
        "với các vùng tiếp xúc và giới hạn đã thỏa thuận trước mỗi buổi. Đây không phải dịch vụ hộ tống và không bao gồm tình dục. "
        "Để xem các kỹ thuật, danh sách chính thức là https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Gặp mặt trực tiếp không thuộc những gì Jontattomasso cung cấp. Nội dung của anh ấy ở trên mạng "
        "(VIP trên Telegram, OnlyFans và Privacy). Các dịch vụ trực tiếp thuộc về các thương hiệu của anh ấy — "
        "hình xăm (Tauroo Tattoo), nhiếp ảnh (Dionisio Fotografia) và massage (Los Hombres) — "
        "mỗi dịch vụ qua kênh chính thức của nó."
    ),
    "faq_emergencia_jtm": "Tôi rất tiếc vì bạn đang trải qua điều này. Nếu các triệu chứng mạnh hoặc kéo dài, hãy tìm kiếm chăm sóc y tế hoặc đến phòng cấp cứu ngay bây giờ (SAMU: 192) — đừng chờ trả lời ở đây. Nếu bạn cần liên hệ với đội ngũ, kênh chính thức là {label}: {url}. Tôi đã ghi lại tin nhắn của bạn cho đội ngũ.",
    "faq_emergencia_lh": (
        "Tôi rất tiếc vì bạn đang trải qua điều này. Nếu các triệu chứng mạnh hoặc "
        "kéo dài, hãy tìm kiếm chăm sóc y tế hoặc đến phòng cấp cứu ngay bây giờ (SAMU: 192) — "
        "đừng chờ trả lời ở đây. Cũng hãy thông báo cho studio qua "
        "{label}: {url} để họ có thể theo dõi trường hợp của bạn. "
        "Tôi đã ghi lại tin nhắn của bạn cho đội ngũ."
    ),
    "faq_golpe_lh": (
        "Cảm ơn bạn đã báo cáo — đó là lừa đảo: các kênh chính thức duy nhất là "
        "trang web chính thức https://www.loshombres.com.br/ và WhatsApp của studio ({url}). Đừng bao giờ thanh toán bất cứ thứ gì ngoài chúng. Nếu có thể, hãy gửi cho tôi @ hoặc liên kết của hồ sơ "
        "giả mạo ở đây. Tôi đã ghi lại báo cáo của bạn cho đội ngũ."
    ),
    "faq_golpe_jtm": (
        "Cảm ơn bạn đã báo cáo — đó là lừa đảo: các kênh chính thức duy nhất là "
        "trang web chính thức https://jontattomasso.com/ và bot bán hàng @Jontattomasso_bot. Đừng bao giờ thanh toán bất cứ thứ gì ngoài chúng. Nếu có thể, hãy gửi cho tôi @ hoặc liên kết của hồ sơ "
        "giả mạo ở đây. Tôi đã ghi lại báo cáo của bạn cho đội ngũ."
    ),
    "faq_vazamento_jtm": (
        "Cảm ơn bạn đã báo cáo. Nội dung VIP chỉ dành riêng cho người đăng ký và việc chia sẻ "
        "bị cấm — người rò rỉ sẽ bị loại bỏ. Vui lòng gửi cho tôi liên kết hoặc @ nơi bạn đã thấy. "
        "Tôi đã ghi lại báo cáo cho đội ngũ."
    ),
    "faq_sinal_lh": (
        "Để đặt lịch, studio yêu cầu một khoản đặt cọc bắt đầu từ R$ 30,00 qua Pix — phần còn lại "
        "được thanh toán vào ngày hẹn, tại studio. Khóa Pix chính thức chỉ xuất hiện bên trong quy trình đặt lịch "
        "(không bao giờ ở đây). Để hoàn tất việc đặt lịch, hãy liên hệ "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Các gói VIP là: {plans} (cũng có bằng BRL: {alt}). "
        "Để đăng ký, hãy dùng bot bán hàng chính thức {bot} — thanh toán và quyền truy cập nhóm diễn ra ở đó."
    ),
    "faq_vip_jtm": (
        "VIP là nhóm Telegram độc quyền của Jonathan, với các video và ảnh đầy đủ của anh ấy "
        "— nội dung không xuất hiện trên các hồ sơ miễn phí. "
        "Các gói: {plans}. Để đăng ký, qua bot bán hàng {bot}."
    ),
    "faq_horarios_lh": (
        "Giờ mở cửa của chúng tôi là: Thứ Hai đến Thứ Sáu, 9h đến 19h; Thứ Bảy, 9h đến 15h. "
        "Chúng tôi đóng cửa vào Chủ Nhật. Dịch vụ chỉ theo lịch hẹn — chọn thời gian của bạn "
        "trong hệ thống đặt lịch: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Một số giá từ danh mục chính thức: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Danh sách đầy đủ, với tất cả các kỹ thuật, có tại https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Tôi là trợ lý ảo của Los Hombres — một bot trả lời 24 giờ với "
        "thông tin chính thức của studio. Tôi không phải Jonathan. Để nói chuyện với đội ngũ, "
        "hãy dùng {label}: {url} (giờ làm việc: "
        "Thứ 2–Thứ 6 9h–19h, Thứ 7 9h–15h)."
    ),
    "faq_identidade_jtm": (
        "Tôi là trợ lý ảo của thương hiệu Jontattomasso — một bot trả lời 24 giờ. "
        "Tôi không phải Jonathan và anh ấy không trả lời cá nhân ở đây. Đăng ký và "
        "quyền truy cập VIP qua bot bán hàng {bot}; trang web chính thức là https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Tôi đã nhận được tệp của bạn. Nếu đó là biên lai đặt cọc/thanh toán, vui lòng gửi nó qua "
        "{label}: {url} nữa — studio xác nhận ở đó. "
        "Nếu là thứ khác, hãy cho tôi biết bằng văn bản bạn cần gì."
    ),
    "media_lh_audio": (
        "Tôi đã nhận được âm thanh của bạn, nhưng tôi chưa thể nghe tin nhắn thoại ở đây. "
        "Bạn có thể gõ nó ra không? Nếu khẩn cấp, WhatsApp của studio là {url}."
    ),
    "media_lh_video": (
        "Tôi đã nhận được video của bạn, nhưng tôi không thể xem video ở đây. Hãy cho tôi biết bằng "
        "văn bản bạn cần gì — hoặc liên hệ studio qua WhatsApp: {url}."
    ),
    "media_lh_sticker": "Đã nhận! Hãy cho tôi biết bằng văn bản tôi có thể giúp gì: kỹ thuật, giá, địa điểm hoặc đặt lịch.",
    "media_lh_generic": "Tôi đã nhận được tin nhắn của bạn. Hãy cho tôi biết bằng văn bản tôi có thể giúp gì.",
    "media_jtm_photo": (
        "Tôi đã nhận được hình ảnh của bạn. Nếu đó là ảnh chụp màn hình lỗi thanh toán hoặc truy cập, "
        "vui lòng mô tả bằng văn bản điều gì đã xảy ra. Hỗ trợ đăng ký ở bot chính thức "
        "{bot} — tại đó, hãy dùng nút \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Tôi đã nhận được âm thanh của bạn, nhưng tôi chưa thể nghe tin nhắn thoại ở đây. "
        "Bạn có thể gõ những gì bạn cần không?"
    ),
    "media_jtm_video": (
        "Tôi đã nhận được video của bạn, nhưng tôi không thể xem hoặc gửi video ở đây. "
        "Nội dung chính thức của Jonathan có trên VIP, OnlyFans và Privacy — "
        "liên kết tại trang web https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Đã nhận! Hãy cho tôi biết bằng văn bản tôi có thể giúp gì: VIP, nội dung miễn phí, hình xăm hoặc các dự án khác.",
    "media_jtm_generic": "Tôi đã nhận được tin nhắn của bạn. Hãy cho tôi biết bằng văn bản tôi có thể giúp gì.",
    "ai_fallback_lh": "Xin chào! Tôi có thể giúp gì cho bạn? Nhấn vào một tùy chọn hoặc cho tôi biết bạn đang tìm gì.",
    "ai_fallback_jtm": "Xin chào! Tôi có thể giúp gì cho bạn? Nhấn vào một tùy chọn hoặc cho tôi biết bạn đang tìm gì.",
    "empty_text": "Vui lòng gửi câu hỏi của bạn bằng văn bản và tôi sẽ giúp bạn.",
    "smalltalk_thanks": "Không có gì! Nếu cần thêm gì, cứ nhắn cho tôi ở đây. 😊",
    "smalltalk_bye": "Hẹn gặp lại! Khi nào cần, cứ nhắn ở đây nhé. 👋",
    "agenda_header": "Đối với {unit}, các ngày phù hợp nhất với lịch trình là (chỉ là gợi ý — studio xác nhận):",
    "agenda_line": "{marker} {date} — ngày của {units} ({note})",
    "agenda_note_none": "không có lịch hẹn nào được ghi trong lịch chung",
    "agenda_note_busy": "lịch đã có: {titles}",
    "agenda_no_units": "không có dịch vụ nào được xác định",
    "agenda_close": "\nĐể chốt thời gian, hãy dùng hệ thống đặt lịch chính thức: https://www.loshombres.com.br/agendar — hoặc {label}: {url}",
}

_TR: dict[str, str] = {
    "lang_chosen": "✅ Mükemmel! Bundan sonra size {name} dilinde yardımcı olacağım. Dili değiştirmek için /idioma göndermeniz yeterli.",
    "faq_parcerias_jtm": "Tanıtım ortaklıkları JG Multisserviços tarafından yürütülür — ve iki farklı yönü vardır:\n\n📣 BENİ İŞE ALIN — markanız veya şirketiniz Jonathan'ı tanıtımcı olarak işe alır. Profiller, formatlar ve erişim içeren vitrin: https://jontattomasso.com/parcerias/me-contrate/ · Fiyatlar talep üzerine · Takas kabul edilir · Teklifler: agenciajontattomasso@gmail.com\n\n📝 KANALINIZI KAYDEDİN — bir kanalınız veya profiliniz var ve onun markalarını tanıtmak için işe alınmak mı istiyorsunuz? Kanalınızı bağlantılar, niş, kitle, metrikler ve fiyat listenizle kaydedin: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Ekip inceler ve uygunluk varsa iletişime geçer — kayıt, işe alım veya süre garantisi vermez.\n\nGenel sayfa: https://jontattomasso.com/parcerias/\n\nModel olarak işbirlikleri ve çekimler farklı bir konudur: resmi web sitesindeki model formundan yapılır.",
    "faq_parcerias_lh": "Marka ortaklıkları ve tanıtım JG Multisserviços'a aittir, masaj hizmetine değil. Resmi sayfada https://jontattomasso.com/parcerias/ — iki yönle: Jonathan'ı tanıtımcı olarak işe almak veya markaları tanıtmak için kanalınızı kaydetmek. Bu konunun botu @JontattomassoIA_bot'tur. Burada yalnızca Los Hombres teknikleri, fiyatları ve rezervasyonlarıyla ilgileniyorum.",
    "handoff_parcerias_jtm": "Ortaklık fiyatları, müzakere ve kapanış doğrudan JG Multisserviços ekibi tarafından yürütülür — bu bot tarafından değil. Teklifinizi resmi e-posta agenciajontattomasso@gmail.com adresine veya https://jontattomasso.com/parcerias/ sayfası üzerinden gönderin — iletişim bilginizi ekibe kaydettim.",
    "faq_parc_contratar": "Jonathan'ın markanızı tanıtmasını ister misiniz? Resmi vitrin https://jontattomasso.com/parcerias/me-contrate/ — profiller, tanıtım formatları ve ağın erişimi (3.882.023 takipçi) orada. Fiyatlar talep üzerine (sob consulta): JG Multisserviços ekibi agenciajontattomasso@gmail.com üzerinden ilgilenir. Takas (permuta) da kabul edilir. Teklifinizi oraya gönderin.",
    "faq_parc_cadastro": "Jonathan'ın markalarını tanıtmak için kanalınızı kaydetmek üzere resmi formu kullanın: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — kanal/profil, bağlantılar, niş, kitle ve metrikler, fiyat tablonuz (tabela) ve iletişim. Kayıt pasiftir: ekip inceler ve uygunluk varsa iletişime geçer — kayıt, işe alımı veya süreyi garanti etmez.",
    "faq_parc_permuta": "Takas (permuta) kabul edilir, evet — resmi vitrinde var. Ancak fiyat ve koşulları doğrudan JG Multisserviços ekibi ele alır: agenciajontattomasso@gmail.com veya sayfa https://jontattomasso.com/parcerias/me-contrate/. Burada fiyat kapatmıyorum.",
    "faq_parc_formatos": "Tanıtım formatları vitrinde: stories (tekli ve bağlantılı seriler), Reels/TikTok/Shorts (onun tanıtımı veya hazır içeriğiniz), sabit gönderi, kombolar, inceleme/deneyim, canlı/katılım, kullanım haklarıyla UGC ve bio'da bağlantı. Toplam erişim: 3.882.023 takipçi. Ayrıntılar: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Prazo garantido (garantili süre) yok: ekip her teklifi ve kaydı inceler, uygunluk varsa yanıt verir. Hızlandırmak için her şeyi eksiksiz gönderin (marka veya kanal, niş, rakamlar ve hedef) agenciajontattomasso@gmail.com adresine.",
    "faq_parc_escopo": "Markaya bağlı: Jontattomasso ve dijital ürünler uluslararasıdır (alcance internacional); Tauroo (dövme) ve Dionisio (fotoğrafçılık) BH, Betim, Contagem ve metro bölgesine hizmet verir; Los Hombres yerel/bölgeseldir. Brezilya dışındaki markalar dijital cephelerde hoş karşılanır.",
    "faq_parc_modelos": "Ortaklık modelleri: ücretli, bağlı kuruluş (afiliado — dijital ürünler, Kiwify ile %50), takas (permuta), hibrit ve elçi. Hangisinin size uyacağını ekip belirler: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 İstediğiniz dilin adını yazın (örn. Polski, Türkçe, 한국어):",
    "lang_search_choose": "Bu ada sahip birden fazla dil buldum — sizinkine dokunun:",
    "lang_search_not_found": "🤔 O dili bulamadım. Aşağıdaki listeye bakın veya 🔎 Ara'ya dokunup başka bir ad deneyin:",
    "lang_search_did_you_mean": "🤔 Bu dillerden birini mi kastettiniz? Kendi dilinize dokunun — veya başka bir ad denemek için 🔎 Ara'ya dokunun:",
    "start_lh": (
        "Merhaba! Los Hombres'a hoş geldiniz. Teknikler, fiyatlar, "
        "şubeler (Savassi ve Betim) ve randevu konusunda size yardımcı olabilirim. Nasıl yardımcı olabilirim?\n\n"
        "Burada 24 saat hizmet veriyorum. Stüdyo ekibi çalışma saatlerinde WhatsApp üzerinden yanıt verir: "
        "Pzt–Cum, 9.00–19.00; Cmt, 9.00–15.00."
    ),
    "start_jtm": (
        "Merhaba! Ben Jontattomasso'nun sanal asistanıyım. "
        "VIP aboneliği, içerik ve dövmeler hakkındaki soruları yanıtlayabilirim. Nasıl yardımcı olabilirim?\n\n"
        "Burada 24 saat hizmet veriyorum — ancak kişisel olarak yanıt veren Jonathan değilim. Abonelik ve "
        "VIP erişimi satış botu @Jontattomasso_bot üzerinden yapılır."
    ),
    "help_lh": (
        "Size şu konularda yardımcı olabilirim:\n"
        "• Teknikler ve fiyatlar — resmi fiyat listesi ve her tekniğin bağlantıları\n"
        "• Hangi teknik size uygun — https://www.loshombres.com.br/quiz.html adresindeki test\n"
        "• Randevu — saatler ve şubeler (Savassi ve Betim)\n"
        "• Tercih/anamnez formu — tekniğinizin bağlantısı, kendi dilinizde\n"
        "• Cashback ve tavsiye — kurallar ve Müşteri Alanı\n"
        "• Stüdyo ile konuşun — WhatsApp (31) 98324-4713, Pzt'den Cum'a 9.00–19.00 ve Cmt 9.00–15.00\n"
        "Sorunuzu metin olarak göndermeniz yeterli."
    ),
    "help_jtm": (
        "Size şu konularda yardımcı olabilirim:\n"
        "• VIP planları ve içeriği — bana fiyatı veya grupta ne olduğunu sorun\n"
        "• Ücretsiz içerik ve önizlemeler — resmi kanal ve ücretsiz profiller\n"
        "• OnlyFans, Privacy, X ve Bluesky — resmi bağlantılar\n"
        "• Dövmeler (Tauroo) — fiyat teklifi yalnızca stüdyo WhatsApp'ı (31) 99126-6270 üzerinden\n"
        "• Fotoğrafçılık (Dionisio Fotografia) — çekimler, doğum günleri ve düğünler\n"
        "• Masaj (Los Hombres) — bot @LosHombresIA_bot veya WhatsApp (31) 98324-4713\n"
        "• Jonathan ile çekim, kurs ve ortaklıklar — resmi web sitesi üzerinden\n"
        "• Abonelik desteği (ödeme yaptım ama erişim yok, erişim, iade) — @Jontattomasso_bot\n"
        "Resmi web sitesi: https://jontattomasso.com/"
    ),
    "handoff_generic": "Bunu resmi kanal halleder: {target}. Başka bir konuda yardımcı olabilir miyim?",
    "handoff_support": (
        "Bu, aboneliğiniz için destektir — resmi bot bunu halleder: "
        "{label}: {url}. Orada, \"Já sou assinante\" düğmesini kullanın ve varsa ödeme makbuzunu gönderin. "
        "Başka bir konuda yardımcı olabilir miyim?"
    ),
    "handoff_hours_note": " Ekip, çalışma saatlerinde WhatsApp üzerinden yanıt verir: Pzt–Cum, 9.00–19.00; Cmt, 9.00–15.00.",
    "faq_18_lh": (
        "Los Hombres hizmetleri yalnızca yetişkinler (18+) içindir. "
        "18 yaşın altındaysanız, burada size yardımcı olamam."
    ),
    "faq_18_jtm": (
        "Jontattomasso içeriği ve abonelikleri yalnızca yetişkinler (18+) içindir. "
        "18 yaşın altındaysanız, burada size yardımcı olamam."
    ),
    "faq_limite_lh": (
        "Los Hombres bir masaj stüdyosudur: katalogdaki tekniklerle çalışıyoruz, "
        "her seanstan önce kararlaştırılan dokunma alanları ve sınırlarla. Bu bir eskort hizmeti değildir ve cinsellik içermez. "
        "Teknikleri görmek için resmi liste https://www.loshombres.com.br/tabela.html adresindedir"
    ),
    "faq_limite_jtm": (
        "Yüz yüze buluşmalar Jontattomasso'nun sunduklarının bir parçası değildir. İçeriği çevrimiçidir "
        "(Telegram'da VIP, OnlyFans ve Privacy). Yüz yüze hizmetler markalarına aittir — "
        "dövme (Tauroo Tattoo), fotoğrafçılık (Dionisio Fotografia) ve masaj (Los Hombres) — "
        "her biri resmi kanalı üzerinden."
    ),
    "faq_emergencia_jtm": "Bunu yaşadığınız için üzgünüm. Belirtiler güçlüyse veya devam ediyorsa, şimdi tıbbi yardım alın veya acil servise gidin (SAMU: 192) — burada yanıt beklemeyin. Ekibe ulaşmanız gerekirse, resmi kanal {label}: {url}. Mesajınızı ekibe zaten kaydettim.",
    "faq_emergencia_lh": (
        "Bunu yaşadığınız için üzgünüm. Belirtiler güçlüyse veya "
        "devam ediyorsa, şimdi tıbbi yardım alın veya acil servise gidin (SAMU: 192) — "
        "burada yanıt beklemeyin. Ayrıca stüdyoyu "
        "{label}: {url} üzerinden bilgilendirin ki durumunuzu takip edebilsinler. "
        "Mesajınızı ekibe zaten kaydettim."
    ),
    "faq_golpe_lh": (
        "Bildirdiğiniz için teşekkürler — bu bir dolandırıcılık: tek resmi kanallar "
        "resmi web sitesi https://www.loshombres.com.br/ ve stüdyo WhatsApp'ıdır ({url}). Bunların dışında asla ödeme yapmayın. Mümkünse, bana sahte "
        "profilin @ işaretini veya bağlantısını buradan gönderin. Bildiriminizi ekibe kaydettim."
    ),
    "faq_golpe_jtm": (
        "Bildirdiğiniz için teşekkürler — bu bir dolandırıcılık: tek resmi kanallar "
        "resmi web sitesi https://jontattomasso.com/ ve satış botu @Jontattomasso_bot'tur. Bunların dışında asla ödeme yapmayın. Mümkünse, bana sahte "
        "profilin @ işaretini veya bağlantısını buradan gönderin. Bildiriminizi ekibe kaydettim."
    ),
    "faq_vazamento_jtm": (
        "Bildirdiğiniz için teşekkürler. VIP içeriği yalnızca abonelere özeldir ve paylaşmak "
        "yasaktır — sızdıranlar kaldırılır. Lütfen bana gördüğünüz bağlantıyı veya @ işaretini gönderin. "
        "Bildirimi ekibe kaydettim."
    ),
    "faq_sinal_lh": (
        "Rezervasyon için stüdyo, Pix ile R$ 30,00'dan başlayan bir depozito ister — geri kalanı "
        "aynı gün, stüdyoda ödenir. Resmi Pix anahtarı yalnızca rezervasyon akışı içinde görünür "
        "(asla burada değil). Rezervasyonunuzu tamamlamak için iletişime geçin "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "VIP planları şunlardır: {plans} (BRL olarak da mevcuttur: {alt}). "
        "Abone olmak için resmi satış botu {bot}'u kullanın — ödeme ve grup erişimi orada gerçekleşir."
    ),
    "faq_vip_jtm": (
        "VIP, Jonathan'ın tam videoları ve fotoğraflarıyla özel Telegram grubudur "
        "— ücretsiz profillere gitmeyen içerik. "
        "Planlar: {plans}. Abone olmak için satış botu {bot} üzerinden."
    ),
    "faq_horarios_lh": (
        "Çalışma saatlerimiz: Pazartesi'den Cuma'ya, 9.00 ile 19.00 arası; Cumartesi, 9.00 ile 15.00 arası. "
        "Pazar günleri kapalıyız. Hizmet yalnızca randevu ile verilir — saatinizi seçin "
        "rezervasyon sisteminde: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Resmi katalogdan bazı fiyatlar: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Tüm tekniklerle tam liste https://www.loshombres.com.br/tabela.html adresindedir"
    ),
    "faq_identidade_lh": (
        "Ben Los Hombres'ın sanal asistanıyım — stüdyonun "
        "resmi bilgileriyle 24 saat yanıt veren bir botum. Ben Jonathan değilim. Ekiple konuşmak için "
        "{label}: {url} adresini kullanın (çalışma saatleri: "
        "Pzt–Cum 9.00–19.00, Cmt 9.00–15.00)."
    ),
    "faq_identidade_jtm": (
        "Ben Jontattomasso markasının sanal asistanıyım — 24 saat yanıt veren bir botum. "
        "Ben Jonathan değilim ve o burada kişisel olarak yanıt vermez. Abonelikler ve "
        "VIP erişimi satış botu {bot} üzerinden yapılır; resmi web sitesi https://jontattomasso.com/ adresidir."
    ),
    "media_lh_photo": (
        "Dosyanızı aldım. Depozito/ödeme makbuzu ise, lütfen onu ayrıca "
        "{label}: {url} üzerinden gönderin — stüdyo orada onaylar. "
        "Başka bir şeyse, neye ihtiyacınız olduğunu metin olarak söyleyin."
    ),
    "media_lh_audio": (
        "Sesinizi aldım, ancak burada henüz sesli mesajları dinleyemiyorum. "
        "Yazabilir misiniz? Acilse, stüdyo WhatsApp'ı {url} adresidir."
    ),
    "media_lh_video": (
        "Videonuzu aldım, ancak burada video izleyemiyorum. Neye ihtiyacınız olduğunu "
        "metin olarak söyleyin — veya WhatsApp üzerinden stüdyoya ulaşın: {url}."
    ),
    "media_lh_sticker": "Aldım! Nasıl yardımcı olabileceğimi metin olarak söyleyin: teknikler, fiyatlar, şubeler veya randevu.",
    "media_lh_generic": "Mesajınızı aldım. Nasıl yardımcı olabileceğimi metin olarak söyleyin.",
    "media_jtm_photo": (
        "Görüntünüzü aldım. Ödeme veya erişim hatasının ekran görüntüsü ise, "
        "lütfen ne olduğunu metin olarak açıklayın. Abonelik desteği resmi botta "
        "{bot} — orada, \"Já sou assinante\" düğmesini kullanın."
    ),
    "media_jtm_audio": (
        "Sesinizi aldım, ancak burada henüz sesli mesajları dinleyemiyorum. "
        "Neye ihtiyacınız olduğunu yazabilir misiniz?"
    ),
    "media_jtm_video": (
        "Videonuzu aldım, ancak burada video izleyemiyor veya gönderemiyorum. "
        "Jonathan'ın resmi içeriği VIP, OnlyFans ve Privacy'dedir — "
        "bağlantılar https://jontattomasso.com/ web sitesindedir."
    ),
    "media_jtm_sticker": "Aldım! Nasıl yardımcı olabileceğimi metin olarak söyleyin: VIP, ücretsiz içerik, dövmeler veya diğer projeler.",
    "media_jtm_generic": "Mesajınızı aldım. Nasıl yardımcı olabileceğimi metin olarak söyleyin.",
    "ai_fallback_lh": "Merhaba! Size nasıl yardımcı olabilirim? Bir seçeneğe dokunun veya ne aradığınızı söyleyin.",
    "ai_fallback_jtm": "Merhaba! Size nasıl yardımcı olabilirim? Bir seçeneğe dokunun veya ne aradığınızı söyleyin.",
    "empty_text": "Lütfen sorunuzu metin olarak gönderin, size yardımcı olayım.",
    "smalltalk_thanks": "Rica ederim! Başka bir şeye ihtiyacınız olursa buradan yazmanız yeterli. 😊",
    "smalltalk_bye": "Görüşmek üzere! İhtiyacınız olduğunda buradan yazın. 👋",
    "agenda_header": "{unit} için, takvime en uygun tarihler şunlardır (yalnızca öneri — stüdyo onaylar):",
    "agenda_line": "{marker} {date} — {units} günü ({note})",
    "agenda_note_none": "paylaşılan takvimde kayıtlı randevu yok",
    "agenda_note_busy": "takvimde zaten var: {titles}",
    "agenda_no_units": "tanımlanmış hizmet yok",
    "agenda_close": "\nSaati kilitlemek için resmi rezervasyon sistemini kullanın: https://www.loshombres.com.br/agendar — veya {label}: {url}",
}

_PA: dict[str, str] = {
    "lang_chosen": "✅ ਬਹੁਤ ਵਧੀਆ! ਹੁਣ ਤੋਂ ਮੈਂ ਤੁਹਾਡੀ ਮਦਦ {name} ਵਿੱਚ ਕਰਾਂਗਾ। ਭਾਸ਼ਾ ਬਦਲਣ ਲਈ ਬਸ /idioma ਭੇਜੋ।",
    "faq_parcerias_jtm": "ਪ੍ਰਚਾਰ ਸਾਂਝੇਦਾਰੀ JG Multisserviços ਵੱਲੋਂ ਸੰਭਾਲੀ ਜਾਂਦੀ ਹੈ — ਅਤੇ ਇਸਦੇ ਦੋ ਵੱਖਰੇ ਪੱਖ ਹਨ:\n\n📣 ਮੈਨੂੰ ਹਾਇਰ ਕਰੋ — ਤੁਹਾਡਾ ਬ੍ਰਾਂਡ ਜਾਂ ਕੰਪਨੀ Jonathan ਨੂੰ ਪ੍ਰਮੋਟਰ ਵਜੋਂ ਹਾਇਰ ਕਰਦੀ ਹੈ। ਪ੍ਰੋਫਾਈਲ, ਫਾਰਮੈਟ ਅਤੇ ਪਹੁੰਚ ਵਾਲਾ ਸ਼ੋਕੇਸ: https://jontattomasso.com/parcerias/me-contrate/ · ਕੀਮਤਾਂ ਬੇਨਤੀ 'ਤੇ · ਵਟਾਂਦਰਾ ਸਵੀਕਾਰ ਹੈ · ਪ੍ਰਸਤਾਵ: agenciajontattomasso@gmail.com\n\n📝 ਆਪਣਾ ਚੈਨਲ ਰਜਿਸਟਰ ਕਰੋ — ਤੁਹਾਡੇ ਕੋਲ ਚੈਨਲ ਜਾਂ ਪ੍ਰੋਫਾਈਲ ਹੈ ਅਤੇ ਤੁਸੀਂ ਉਸਦੇ ਬ੍ਰਾਂਡਾਂ ਦਾ ਪ੍ਰਚਾਰ ਕਰਨ ਲਈ ਹਾਇਰ ਹੋਣਾ ਚਾਹੁੰਦੇ ਹੋ? ਆਪਣੇ ਚੈਨਲ ਨੂੰ ਲਿੰਕ, ਖੇਤਰ, ਦਰਸ਼ਕ, ਮੈਟ੍ਰਿਕਸ ਅਤੇ ਆਪਣੀ ਦਰ-ਸੂਚੀ ਨਾਲ ਰਜਿਸਟਰ ਕਰੋ: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · ਟੀਮ ਸਮੀਖਿਆ ਕਰਦੀ ਹੈ ਅਤੇ ਢੁਕਵਾਂ ਹੋਣ 'ਤੇ ਸੰਪਰਕ ਕਰਦੀ ਹੈ — ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਨਾ ਹਾਇਰਿੰਗ ਦੀ ਗਾਰੰਟੀ ਦਿੰਦੀ ਹੈ, ਨਾ ਸਮਾਂ-ਸੀਮਾ ਦੀ।\n\nਆਮ ਪੰਨਾ: https://jontattomasso.com/parcerias/\n\nਮਾਡਲ ਵਜੋਂ ਕੋਲੈਬ ਅਤੇ ਰਿਕਾਰਡਿੰਗ ਵੱਖਰਾ ਵਿਸ਼ਾ ਹੈ: ਉਹ ਅਧਿਕਾਰਤ ਵੈੱਬਸਾਈਟ ਦੇ ਮਾਡਲ ਫਾਰਮ ਰਾਹੀਂ ਹੁੰਦਾ ਹੈ।",
    "faq_parcerias_lh": "ਬ੍ਰਾਂਡ ਸਾਂਝੇਦਾਰੀ ਅਤੇ ਪ੍ਰਚਾਰ JG Multisserviços ਦਾ ਕੰਮ ਹੈ, ਮਸਾਜ ਸੇਵਾ ਦਾ ਨਹੀਂ। ਇਹ ਅਧਿਕਾਰਤ ਪੰਨੇ https://jontattomasso.com/parcerias/ 'ਤੇ ਹੈ — ਦੋ ਪੱਖਾਂ ਨਾਲ: Jonathan ਨੂੰ ਪ੍ਰਮੋਟਰ ਵਜੋਂ ਹਾਇਰ ਕਰਨਾ ਜਾਂ ਬ੍ਰਾਂਡਾਂ ਦੇ ਪ੍ਰਚਾਰ ਲਈ ਆਪਣਾ ਚੈਨਲ ਰਜਿਸਟਰ ਕਰਨਾ। ਉਸ ਵਿਸ਼ੇ ਦਾ ਬੋਟ @JontattomassoIA_bot ਹੈ। ਇੱਥੇ ਮੈਂ ਸਿਰਫ਼ Los Hombres ਦੀਆਂ ਤਕਨੀਕਾਂ, ਕੀਮਤਾਂ ਅਤੇ ਬੁਕਿੰਗ ਸੰਭਾਲਦਾ ਹਾਂ।",
    "handoff_parcerias_jtm": "ਸਾਂਝੇਦਾਰੀ ਦੀਆਂ ਦਰਾਂ, ਗੱਲਬਾਤ ਅਤੇ ਸਮਾਪਤੀ ਸਿੱਧੇ JG Multisserviços ਦੀ ਟੀਮ ਸੰਭਾਲਦੀ ਹੈ — ਇਹ ਬੋਟ ਨਹੀਂ। ਆਪਣਾ ਪ੍ਰਸਤਾਵ ਅਧਿਕਾਰਤ ਈਮੇਲ agenciajontattomasso@gmail.com 'ਤੇ ਜਾਂ ਪੰਨੇ https://jontattomasso.com/parcerias/ ਰਾਹੀਂ ਭੇਜੋ — ਅਤੇ ਮੈਂ ਤੁਹਾਡਾ ਸੰਪਰਕ ਟੀਮ ਕੋਲ ਦਰਜ ਕਰ ਦਿੱਤਾ ਹੈ।",
    "faq_parc_contratar": "ਕੀ ਤੁਸੀਂ ਚਾਹੁੰਦੇ ਹੋ Jonathan ਤੁਹਾਡੇ ਬ੍ਰਾਂਡ ਦਾ ਪ੍ਰਚਾਰ ਕਰੇ? ਅਧਿਕਾਰਤ ਸ਼ੋਕੇਸ ਹੈ https://jontattomasso.com/parcerias/me-contrate/ — ਉੱਥੇ ਪ੍ਰੋਫਾਈਲ, ਪ੍ਰਚਾਰ ਫਾਰਮੈਟ ਅਤੇ ਨੈੱਟਵਰਕ ਦੀ ਪਹੁੰਚ (3,882,023 ਫਾਲੋਅਰ) ਹੈ। ਦਰਾਂ ਬੇਨਤੀ 'ਤੇ (sob consulta): JG Multisserviços ਦੀ ਟੀਮ ਸੰਭਾਲਦੀ ਹੈ, agenciajontattomasso@gmail.com 'ਤੇ। ਵਟਾਂਦਰਾ (permuta) ਵੀ ਸਵੀਕਾਰ ਹੈ। ਆਪਣਾ ਪ੍ਰਸਤਾਵ ਉੱਥੇ ਭੇਜੋ।",
    "faq_parc_cadastro": "Jonathan ਦੇ ਬ੍ਰਾਂਡਾਂ ਦਾ ਪ੍ਰਚਾਰ ਕਰਨ ਲਈ ਆਪਣਾ ਚੈਨਲ ਰਜਿਸਟਰ ਕਰਨ ਲਈ ਅਧਿਕਾਰਤ ਫਾਰਮ ਵਰਤੋ: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — ਚੈਨਲ/ਪ੍ਰੋਫਾਈਲ, ਲਿੰਕ, ਨੀਸ਼, ਦਰਸ਼ਕ ਅਤੇ ਮੈਟ੍ਰਿਕਸ, ਤੁਹਾਡੀ ਦਰ ਸੂਚੀ (tabela) ਅਤੇ ਸੰਪਰਕ। ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਪੈਸਿਵ ਹੈ: ਟੀਮ ਸਮੀਖਿਆ ਕਰਦੀ ਹੈ ਅਤੇ ਢੁੱਕਵਾਂ ਹੋਣ 'ਤੇ ਸੰਪਰਕ ਕਰਦੀ ਹੈ — ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਨਿਯੁਕਤੀ ਜਾਂ ਸਮਾਂ-ਸੀਮਾ ਦੀ ਗਾਰੰਟੀ ਨਹੀਂ ਦਿੰਦੀ।",
    "faq_parc_permuta": "ਵਟਾਂਦਰਾ (permuta) ਸਵੀਕਾਰ ਹੈ, ਹਾਂ — ਇਹ ਅਧਿਕਾਰਤ ਸ਼ੋਕੇਸ ਵਿੱਚ ਹੈ। ਪਰ ਦਰਾਂ ਅਤੇ ਸ਼ਰਤਾਂ ਸਿੱਧੇ JG Multisserviços ਦੀ ਟੀਮ ਸੰਭਾਲਦੀ ਹੈ: agenciajontattomasso@gmail.com ਜਾਂ ਪੰਨਾ https://jontattomasso.com/parcerias/me-contrate/। ਮੈਂ ਇੱਥੇ ਦਰਾਂ ਬੰਦ ਨਹੀਂ ਕਰਦਾ।",
    "faq_parc_formatos": "ਪ੍ਰਚਾਰ ਫਾਰਮੈਟ ਸ਼ੋਕੇਸ ਵਿੱਚ ਹਨ: stories (ਇਕੱਲੀਆਂ ਅਤੇ ਲਿੰਕ ਵਾਲੀ ਲੜੀ), Reels/TikTok/Shorts (ਉਸਦੀ publi ਜਾਂ ਤੁਹਾਡੀ ਤਿਆਰ ਸਮੱਗਰੀ), ਫਿਕਸਡ ਪੋਸਟ, ਕੰਬੋ, review/ਅਨੁਭਵ, live/ਹਾਜ਼ਰੀ, ਵਰਤੋਂ ਅਧਿਕਾਰਾਂ ਨਾਲ UGC ਅਤੇ bio ਵਿੱਚ ਲਿੰਕ। ਕੁੱਲ ਪਹੁੰਚ: 3,882,023 ਫਾਲੋਅਰ। ਵੇਰਵੇ: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "ਕੋਈ prazo garantido (ਗਾਰੰਟੀਸ਼ੁਦਾ ਸਮਾਂ-ਸੀਮਾ) ਨਹੀਂ: ਟੀਮ ਹਰ ਪ੍ਰਸਤਾਵ ਅਤੇ ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਦੀ ਸਮੀਖਿਆ ਕਰਦੀ ਹੈ ਅਤੇ ਢੁੱਕਵਾਂ ਹੋਣ 'ਤੇ ਜਵਾਬ ਦਿੰਦੀ ਹੈ। ਤੇਜ਼ੀ ਲਈ ਸਭ ਕੁਝ ਪੂਰਾ ਭੇਜੋ (ਬ੍ਰਾਂਡ ਜਾਂ ਚੈਨਲ, ਨੀਸ਼, ਅੰਕੜੇ ਅਤੇ ਟੀਚਾ) agenciajontattomasso@gmail.com 'ਤੇ।",
    "faq_parc_escopo": "ਇਹ ਬ੍ਰਾਂਡ 'ਤੇ ਨਿਰਭਰ ਹੈ: Jontattomasso ਅਤੇ ਡਿਜੀਟਲ ਉਤਪਾਦ ਅੰਤਰਰਾਸ਼ਟਰੀ ਹਨ (alcance internacional); Tauroo (ਟੈਟੂ) ਅਤੇ Dionisio (ਫੋਟੋਗ੍ਰਾਫੀ) BH, Betim, Contagem ਅਤੇ ਮੈਟਰੋ ਖੇਤਰ ਵਿੱਚ ਸੇਵਾ ਦਿੰਦੇ ਹਨ; Los Hombres ਸਥਾਨਕ/ਖੇਤਰੀ ਹੈ। ਬ੍ਰਾਜ਼ੀਲ ਤੋਂ ਬਾਹਰ ਦੇ ਬ੍ਰਾਂਡ ਡਿਜੀਟਲ ਮੋਰਚਿਆਂ 'ਤੇ ਸਵਾਗਤਯੋਗ ਹਨ।",
    "faq_parc_modelos": "ਸਾਂਝੇਦਾਰੀ ਮਾਡਲ: ਅਦਾਇਗੀ, ਐਫੀਲੀਏਟ (afiliado — ਡਿਜੀਟਲ ਉਤਪਾਦ, Kiwify ਰਾਹੀਂ 50%), ਵਟਾਂਦਰਾ (permuta), ਹਾਈਬ੍ਰਿਡ ਅਤੇ ਰਾਜਦੂਤ। ਤੁਹਾਡੇ ਕੇਸ 'ਤੇ ਕਿਹੜਾ ਲਾਗੂ ਹੁੰਦਾ ਹੈ ਟੀਮ ਤੈਅ ਕਰਦੀ ਹੈ: agenciajontattomasso@gmail.com।",
    "lang_search_ask": "🔎 ਆਪਣੀ ਪਸੰਦ ਦੀ ਭਾਸ਼ਾ ਦਾ ਨਾਂ ਲਿਖੋ (ਜਿਵੇਂ Polski, Türkçe, 한국어, ਪੰਜਾਬੀ):",
    "lang_search_choose": "ਮੈਨੂੰ ਇਸ ਨਾਂ ਦੀਆਂ ਇੱਕ ਤੋਂ ਵੱਧ ਭਾਸ਼ਾਵਾਂ ਮਿਲੀਆਂ — ਆਪਣੀ ਭਾਸ਼ਾ 'ਤੇ ਟੈਪ ਕਰੋ:",
    "lang_search_not_found": "🤔 ਮੈਨੂੰ ਉਹ ਭਾਸ਼ਾ ਨਹੀਂ ਮਿਲੀ। ਹੇਠਾਂ ਵਾਲੀ ਸੂਚੀ ਦੇਖੋ ਜਾਂ 🔎 ਖੋਜ 'ਤੇ ਟੈਪ ਕਰਕੇ ਹੋਰ ਨਾਂ ਅਜ਼ਮਾਓ:",
    "lang_search_did_you_mean": "🤔 ਕੀ ਤੁਹਾਡਾ ਮਤਲਬ ਇਹਨਾਂ ਵਿੱਚੋਂ ਕਿਸੇ ਭਾਸ਼ਾ ਤੋਂ ਸੀ? ਆਪਣੀ ਭਾਸ਼ਾ 'ਤੇ ਟੈپ ਕਰੋ — ਜਾਂ 🔎 ਖੋਜ 'ਤੇ ਟੈਪ ਕਰਕੇ ਹੋਰ ਨਾਂ ਅਜ਼ਮਾਓ:",
    "start_lh": (
        "ਸਤ ਸ੍ਰੀ ਅਕਾਲ! Los Hombres ਵਿੱਚ ਤੁਹਾਡਾ ਸਵਾਗਤ ਹੈ। ਮੈਂ ਤਕਨੀਕਾਂ, ਕੀਮਤਾਂ, "
        "ਸਥਾਨਾਂ (Savassi ਅਤੇ Betim) ਅਤੇ ਬੁਕਿੰਗ ਵਿੱਚ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ। ਮੈਂ ਤੁਹਾਡੀ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?\n\n"
        "ਮੈਂ ਇੱਥੇ 24 ਘੰਟੇ ਉਪਲਬਧ ਹਾਂ। ਸਟੂਡੀਓ ਟੀਮ ਖੁੱਲ੍ਹਣ ਦੇ ਸਮੇਂ ਦੌਰਾਨ WhatsApp 'ਤੇ ਜਵਾਬ ਦਿੰਦੀ ਹੈ: "
        "ਸੋਮ–ਸ਼ੁੱਕਰ, ਸਵੇਰੇ 9–ਸ਼ਾਮ 7; ਸ਼ਨੀ, ਸਵੇਰੇ 9–ਦੁਪਹਿਰ 3।"
    ),
    "start_jtm": (
        "ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ Jontattomasso ਦਾ ਵਰਚੁਅਲ ਸਹਾਇਕ ਹਾਂ। ਮੈਂ "
        "VIP ਸਬਸਕ੍ਰਿਪਸ਼ਨ, ਸਮੱਗਰੀ ਅਤੇ ਟੈਟੂ ਬਾਰੇ ਸਵਾਲਾਂ ਦੇ ਜਵਾਬ ਦੇ ਸਕਦਾ ਹਾਂ। ਮੈਂ ਤੁਹਾਡੀ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?\n\n"
        "ਮੈਂ ਇੱਥੇ 24 ਘੰਟੇ ਉਪਲਬਧ ਹਾਂ — ਪਰ ਮੈਂ Jonathan ਨਹੀਂ ਹਾਂ ਜੋ ਨਿੱਜੀ ਤੌਰ 'ਤੇ ਜਵਾਬ ਦਿੰਦਾ ਹੈ। ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਅਤੇ "
        "VIP ਪਹੁੰਚ ਵਿਕਰੀ ਬੋਟ @Jontattomasso_bot ਰਾਹੀਂ ਹੁੰਦੀ ਹੈ।"
    ),
    "help_lh": (
        "ਮੈਂ ਤੁਹਾਡੀ ਇਹਨਾਂ ਵਿੱਚ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ:\n"
        "• ਤਕਨੀਕਾਂ ਅਤੇ ਕੀਮਤਾਂ — ਅਧਿਕਾਰਤ ਕੀਮਤ ਸੂਚੀ ਅਤੇ ਹਰ ਤਕਨੀਕ ਦੇ ਲਿੰਕ\n"
        "• ਕਿਹੜੀ ਤਕਨੀਕ ਤੁਹਾਡੇ ਲਈ ਢੁਕਵੀਂ ਹੈ — https://www.loshombres.com.br/quiz.html 'ਤੇ ਕਵਿਜ਼\n"
        "• ਬੁਕਿੰਗ — ਸਮੇਂ ਅਤੇ ਸਥਾਨ (Savassi ਅਤੇ Betim)\n"
        "• ਤਰਜੀਹਾਂ/anamnesis ਫਾਰਮ — ਤੁਹਾਡੀ ਤਕਨੀਕ ਦਾ ਲਿੰਕ, ਤੁਹਾਡੀ ਭਾਸ਼ਾ ਵਿੱਚ\n"
        "• ਕੈਸ਼ਬੈਕ ਅਤੇ ਰੈਫਰਲ — ਨਿਯਮ ਅਤੇ ਕਲਾਇੰਟ ਏਰੀਆ\n"
        "• ਸਟੂਡੀਓ ਨਾਲ ਗੱਲ ਕਰੋ — WhatsApp (31) 98324-4713, ਸੋਮ ਤੋਂ ਸ਼ੁੱਕਰ ਸਵੇਰੇ 9–ਸ਼ਾਮ 7 ਅਤੇ ਸ਼ਨੀ ਸਵੇਰੇ 9–ਦੁਪਹਿਰ 3\n"
        "ਬਸ ਆਪਣਾ ਸਵਾਲ ਟੈਕਸਟ ਵਿੱਚ ਭੇਜੋ।"
    ),
    "help_jtm": (
        "ਮੈਂ ਤੁਹਾਡੀ ਇਹਨਾਂ ਵਿੱਚ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ:\n"
        "• VIP ਯੋਜਨਾਵਾਂ ਅਤੇ ਸਮੱਗਰੀ — ਮੈਨੂੰ ਕੀਮਤ ਪੁੱਛੋ ਜਾਂ ਸਮੂਹ ਵਿੱਚ ਕੀ ਹੈ\n"
        "• ਮੁਫ਼ਤ ਸਮੱਗਰੀ ਅਤੇ ਝਲਕ — ਅਧਿਕਾਰਤ ਚੈਨਲ ਅਤੇ ਮੁਫ਼ਤ ਪ੍ਰੋਫਾਈਲ\n"
        "• OnlyFans, Privacy, X ਅਤੇ Bluesky — ਅਧਿਕਾਰਤ ਲਿੰਕ\n"
        "• ਟੈਟੂ (Tauroo) — ਹਵਾਲੇ ਸਿਰਫ਼ ਸਟੂਡੀਓ WhatsApp (31) 99126-6270 ਰਾਹੀਂ\n"
        "• ਫੋਟੋਗ੍ਰਾਫੀ (Dionisio Fotografia) — ਸ਼ੂਟ, ਜਨਮਦਿਨ ਅਤੇ ਵਿਆਹ\n"
        "• ਮਾਲਸ਼ (Los Hombres) — ਬੋਟ @LosHombresIA_bot ਜਾਂ WhatsApp (31) 98324-4713\n"
        "• Jonathan ਨਾਲ ਰਿਕਾਰਡਿੰਗ, ਕੋਰਸ ਅਤੇ ਸਾਂਝੇਦਾਰੀ — ਅਧਿਕਾਰਤ ਵੈੱਬਸਾਈਟ ਰਾਹੀਂ\n"
        "• ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਸਹਾਇਤਾ (ਭੁਗਤਾਨ ਕੀਤਾ ਪਰ ਪਹੁੰਚ ਨਹੀਂ, ਪਹੁੰਚ, ਰਿਫੰਡ) — @Jontattomasso_bot\n"
        "ਅਧਿਕਾਰਤ ਵੈੱਬਸਾਈਟ: https://jontattomasso.com/"
    ),
    "handoff_generic": "ਇਸ ਨੂੰ ਅਧਿਕਾਰਤ ਚੈਨਲ ਸੰਭਾਲਦਾ ਹੈ: {target}। ਕੀ ਮੈਂ ਤੁਹਾਡੀ ਕਿਸੇ ਹੋਰ ਚੀਜ਼ ਵਿੱਚ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?",
    "handoff_support": (
        "ਇਹ ਤੁਹਾਡੀ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਲਈ ਸਹਾਇਤਾ ਹੈ — ਅਧਿਕਾਰਤ ਬੋਟ ਇਸ ਨੂੰ ਸੰਭਾਲਦਾ ਹੈ: "
        "{label}: {url}। ਉੱਥੇ, \"Já sou assinante\" ਬਟਨ ਦੀ ਵਰਤੋਂ ਕਰੋ ਅਤੇ, ਜੇ ਹੈ, ਤਾਂ ਭੁਗਤਾਨ ਰਸੀਦ ਭੇਜੋ। "
        "ਕੀ ਮੈਂ ਤੁਹਾਡੀ ਕਿਸੇ ਹੋਰ ਚੀਜ਼ ਵਿੱਚ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?"
    ),
    "handoff_hours_note": " ਟੀਮ ਖੁੱਲ੍ਹਣ ਦੇ ਸਮੇਂ ਦੌਰਾਨ WhatsApp 'ਤੇ ਜਵਾਬ ਦਿੰਦੀ ਹੈ: ਸੋਮ–ਸ਼ੁੱਕਰ, ਸਵੇਰੇ 9–ਸ਼ਾਮ 7; ਸ਼ਨੀ, ਸਵੇਰੇ 9–ਦੁਪਹਿਰ 3।",
    "faq_18_lh": (
        "Los Hombres ਦੀਆਂ ਸੇਵਾਵਾਂ ਸਿਰਫ਼ ਬਾਲਗਾਂ (18+) ਲਈ ਹਨ। "
        "ਜੇ ਤੁਹਾਡੀ ਉਮਰ 18 ਸਾਲ ਤੋਂ ਘੱਟ ਹੈ, ਤਾਂ ਮੈਂ ਇੱਥੇ ਤੁਹਾਡੀ ਮਦਦ ਨਹੀਂ ਕਰ ਸਕਦਾ।"
    ),
    "faq_18_jtm": (
        "Jontattomasso ਦੀ ਸਮੱਗਰੀ ਅਤੇ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਸਿਰਫ਼ ਬਾਲਗਾਂ (18+) ਲਈ ਹਨ। "
        "ਜੇ ਤੁਹਾਡੀ ਉਮਰ 18 ਸਾਲ ਤੋਂ ਘੱਟ ਹੈ, ਤਾਂ ਮੈਂ ਇੱਥੇ ਤੁਹਾਡੀ ਮਦਦ ਨਹੀਂ ਕਰ ਸਕਦਾ।"
    ),
    "faq_limite_lh": (
        "Los Hombres ਇੱਕ ਮਾਲਸ਼ ਸਟੂਡੀਓ ਹੈ: ਅਸੀਂ ਕੈਟਾਲਾਗ ਦੀਆਂ ਤਕਨੀਕਾਂ ਨਾਲ ਕੰਮ ਕਰਦੇ ਹਾਂ, "
        "ਹਰ ਸੈਸ਼ਨ ਤੋਂ ਪਹਿਲਾਂ ਸਹਿਮਤ ਛੂਹਣ ਵਾਲੇ ਖੇਤਰਾਂ ਅਤੇ ਸੀਮਾਵਾਂ ਨਾਲ। ਇਹ ਐਸਕਾਰਟ ਸੇਵਾ ਨਹੀਂ ਹੈ ਅਤੇ ਇਸ ਵਿੱਚ ਸੈਕਸ ਸ਼ਾਮਲ ਨਹੀਂ ਹੈ। "
        "ਤਕਨੀਕਾਂ ਵੇਖਣ ਲਈ, ਅਧਿਕਾਰਤ ਸੂਚੀ ਹੈ https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "ਨਿੱਜੀ ਮੁਲਾਕਾਤਾਂ Jontattomasso ਜੋ ਪੇਸ਼ ਕਰਦਾ ਹੈ ਉਸ ਦਾ ਹਿੱਸਾ ਨਹੀਂ ਹਨ। ਉਸ ਦੀ ਸਮੱਗਰੀ ਔਨਲਾਈਨ ਹੈ "
        "(Telegram 'ਤੇ VIP, OnlyFans ਅਤੇ Privacy)। ਨਿੱਜੀ ਸੇਵਾਵਾਂ ਉਸ ਦੇ ਬ੍ਰਾਂਡਾਂ ਦੀਆਂ ਹਨ — "
        "ਟੈਟੂ (Tauroo Tattoo), ਫੋਟੋਗ੍ਰਾਫੀ (Dionisio Fotografia) ਅਤੇ ਮਾਲਸ਼ (Los Hombres) — "
        "ਹਰ ਇੱਕ ਆਪਣੇ ਅਧਿਕਾਰਤ ਚੈਨਲ ਰਾਹੀਂ।"
    ),
    "faq_emergencia_jtm": "ਮੈਨੂੰ ਅਫ਼ਸੋਸ ਹੈ ਕਿ ਤੁਸੀਂ ਇਸ ਵਿੱਚੋਂ ਲੰਘ ਰਹੇ ਹੋ। ਜੇ ਲੱਛਣ ਤੇਜ਼ ਹਨ ਜਾਂ ਜਾਰੀ ਰਹਿੰਦੇ ਹਨ, ਤਾਂ ਹੁਣੇ ਡਾਕਟਰੀ ਸਹਾਇਤਾ ਲਓ ਜਾਂ ਐਮਰਜੈਂਸੀ ਰੂਮ ਵਿੱਚ ਜਾਓ (SAMU: 192) — ਇੱਥੇ ਜਵਾਬ ਦੀ ਉਡੀਕ ਨਾ ਕਰੋ। ਜੇ ਤੁਹਾਨੂੰ ਟੀਮ ਨਾਲ ਸੰਪਰਕ ਕਰਨਾ ਹੈ, ਤਾਂ ਅਧਿਕਾਰਤ ਚੈਨਲ ਹੈ {label}: {url}। ਮੈਂ ਪਹਿਲਾਂ ਹੀ ਤੁਹਾਡਾ ਸੁਨੇਹਾ ਟੀਮ ਕੋਲ ਦਰਜ ਕਰ ਦਿੱਤਾ ਹੈ।",
    "faq_emergencia_lh": (
        "ਮੈਨੂੰ ਅਫ਼ਸੋਸ ਹੈ ਕਿ ਤੁਸੀਂ ਇਸ ਵਿੱਚੋਂ ਲੰਘ ਰਹੇ ਹੋ। ਜੇ ਲੱਛਣ ਤੇਜ਼ ਹਨ ਜਾਂ "
        "ਜਾਰੀ ਰਹਿੰਦੇ ਹਨ, ਤਾਂ ਹੁਣੇ ਡਾਕਟਰੀ ਸਹਾਇਤਾ ਲਓ ਜਾਂ ਐਮਰਜੈਂਸੀ ਰੂਮ ਵਿੱਚ ਜਾਓ (SAMU: 192) — "
        "ਇੱਥੇ ਜਵਾਬ ਦੀ ਉਡੀਕ ਨਾ ਕਰੋ। ਸਟੂਡੀਓ ਨੂੰ ਵੀ ਸੂਚਿਤ ਕਰੋ "
        "{label}: {url} ਰਾਹੀਂ ਤਾਂ ਜੋ ਉਹ ਤੁਹਾਡੇ ਕੇਸ ਦਾ ਪਿੱਛਾ ਕਰ ਸਕਣ। "
        "ਮੈਂ ਪਹਿਲਾਂ ਹੀ ਤੁਹਾਡਾ ਸੁਨੇਹਾ ਟੀਮ ਕੋਲ ਦਰਜ ਕਰ ਦਿੱਤਾ ਹੈ।"
    ),
    "faq_golpe_lh": (
        "ਰਿਪੋਰਟ ਕਰਨ ਲਈ ਧੰਨਵਾਦ — ਇਹ ਇੱਕ ਧੋਖਾ ਹੈ: ਇੱਕੋ-ਇੱਕ ਅਧਿਕਾਰਤ ਚੈਨਲ ਹਨ "
        "ਅਧਿਕਾਰਤ ਵੈੱਬਸਾਈਟ https://www.loshombres.com.br/ ਅਤੇ ਸਟੂਡੀਓ WhatsApp ({url})। ਇਹਨਾਂ ਤੋਂ ਬਾਹਰ ਕਦੇ ਵੀ ਕੁਝ ਭੁਗਤਾਨ ਨਾ ਕਰੋ। ਜੇ ਹੋ ਸਕੇ, ਮੈਨੂੰ ਇੱਥੇ ਜਾਅਲੀ "
        "ਪ੍ਰੋਫਾਈਲ ਦਾ @ ਜਾਂ ਲਿੰਕ ਭੇਜੋ। ਮੈਂ ਤੁਹਾਡੀ ਰਿਪੋਰਟ ਟੀਮ ਕੋਲ ਦਰਜ ਕਰ ਦਿੱਤੀ ਹੈ।"
    ),
    "faq_golpe_jtm": (
        "ਰਿਪੋਰਟ ਕਰਨ ਲਈ ਧੰਨਵਾਦ — ਇਹ ਇੱਕ ਧੋਖਾ ਹੈ: ਇੱਕੋ-ਇੱਕ ਅਧਿਕਾਰਤ ਚੈਨਲ ਹਨ "
        "ਅਧਿਕਾਰਤ ਵੈੱਬਸਾਈਟ https://jontattomasso.com/ ਅਤੇ ਵਿਕਰੀ ਬੋਟ @Jontattomasso_bot। ਇਹਨਾਂ ਤੋਂ ਬਾਹਰ ਕਦੇ ਵੀ ਕੁਝ ਭੁਗਤਾਨ ਨਾ ਕਰੋ। ਜੇ ਹੋ ਸਕੇ, ਮੈਨੂੰ ਇੱਥੇ ਜਾਅਲੀ "
        "ਪ੍ਰੋਫਾਈਲ ਦਾ @ ਜਾਂ ਲਿੰਕ ਭੇਜੋ। ਮੈਂ ਤੁਹਾਡੀ ਰਿਪੋਰਟ ਟੀਮ ਕੋਲ ਦਰਜ ਕਰ ਦਿੱਤੀ ਹੈ।"
    ),
    "faq_vazamento_jtm": (
        "ਰਿਪੋਰਟ ਕਰਨ ਲਈ ਧੰਨਵਾਦ। VIP ਸਮੱਗਰੀ ਸਿਰਫ਼ ਸਬਸਕ੍ਰਾਈਬਰਾਂ ਲਈ ਹੈ ਅਤੇ ਸਾਂਝਾ ਕਰਨਾ "
        "ਮਨ੍ਹਾ ਹੈ — ਲੀਕ ਕਰਨ ਵਾਲਿਆਂ ਨੂੰ ਹਟਾ ਦਿੱਤਾ ਜਾਂਦਾ ਹੈ। ਕਿਰਪਾ ਕਰਕੇ ਮੈਨੂੰ ਉਹ ਲਿੰਕ ਜਾਂ @ ਭੇਜੋ ਜਿੱਥੇ ਤੁਸੀਂ ਇਹ ਵੇਖਿਆ। "
        "ਮੈਂ ਰਿਪੋਰਟ ਟੀਮ ਕੋਲ ਦਰਜ ਕਰ ਦਿੱਤੀ ਹੈ।"
    ),
    "faq_sinal_lh": (
        "ਬੁੱਕ ਕਰਨ ਲਈ, ਸਟੂਡੀਓ Pix ਰਾਹੀਂ R$ 30,00 ਤੋਂ ਸ਼ੁਰੂ ਹੋਣ ਵਾਲੀ ਜਮ੍ਹਾਂ ਰਕਮ ਮੰਗਦਾ ਹੈ — ਬਾਕੀ "
        "ਉਸੇ ਦਿਨ, ਸਟੂਡੀਓ ਵਿੱਚ ਭੁਗਤਾਨ ਕੀਤਾ ਜਾਂਦਾ ਹੈ। ਅਧਿਕਾਰਤ Pix ਕੁੰਜੀ ਸਿਰਫ਼ ਬੁਕਿੰਗ ਪ੍ਰਕਿਰਿਆ ਦੇ ਅੰਦਰ ਦਿਖਾਈ ਦਿੰਦੀ ਹੈ "
        "(ਇੱਥੇ ਕਦੇ ਨਹੀਂ)। ਆਪਣੀ ਬੁਕਿੰਗ ਪੂਰੀ ਕਰਨ ਲਈ, ਸੰਪਰਕ ਕਰੋ "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "VIP ਯੋਜਨਾਵਾਂ ਹਨ: {plans} (BRL ਵਿੱਚ ਵੀ: {alt})। "
        "ਸਬਸਕ੍ਰਾਈਬ ਕਰਨ ਲਈ, ਅਧਿਕਾਰਤ ਵਿਕਰੀ ਬੋਟ {bot} ਦੀ ਵਰਤੋਂ ਕਰੋ — ਭੁਗਤਾਨ ਅਤੇ ਸਮੂਹ ਪਹੁੰਚ ਉੱਥੇ ਹੁੰਦੀ ਹੈ।"
    ),
    "faq_vip_jtm": (
        "VIP Jonathan ਦਾ ਵਿਸ਼ੇਸ਼ Telegram ਸਮੂਹ ਹੈ, ਉਸ ਦੀਆਂ ਪੂਰੀਆਂ ਵੀਡੀਓ ਅਤੇ ਫੋਟੋਆਂ ਨਾਲ "
        "— ਉਹ ਸਮੱਗਰੀ ਜੋ ਮੁਫ਼ਤ ਪ੍ਰੋਫਾਈਲਾਂ 'ਤੇ ਨਹੀਂ ਜਾਂਦੀ। "
        "ਯੋਜਨਾਵਾਂ: {plans}। ਸਬਸਕ੍ਰਾਈਬ ਕਰਨ ਲਈ, ਵਿਕਰੀ ਬੋਟ {bot} ਰਾਹੀਂ।"
    ),
    "faq_horarios_lh": (
        "ਸਾਡੇ ਖੁੱਲ੍ਹਣ ਦੇ ਸਮੇਂ ਹਨ: ਸੋਮਵਾਰ ਤੋਂ ਸ਼ੁੱਕਰਵਾਰ, ਸਵੇਰੇ 9 ਤੋਂ ਸ਼ਾਮ 7; ਸ਼ਨੀਵਾਰ, ਸਵੇਰੇ 9 ਤੋਂ ਦੁਪਹਿਰ 3। "
        "ਅਸੀਂ ਐਤਵਾਰ ਨੂੰ ਬੰਦ ਰਹਿੰਦੇ ਹਾਂ। ਸੇਵਾ ਸਿਰਫ਼ ਮੁਲਾਕਾਤ ਦੁਆਰਾ ਹੈ — ਆਪਣਾ ਸਮਾਂ ਚੁਣੋ "
        "ਬੁਕਿੰਗ ਸਿਸਟਮ ਵਿੱਚ: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "ਅਧਿਕਾਰਤ ਕੈਟਾਲਾਗ ਤੋਂ ਕੁਝ ਕੀਮਤਾਂ: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400। "
        "ਸਾਰੀਆਂ ਤਕਨੀਕਾਂ ਨਾਲ ਪੂਰੀ ਸੂਚੀ https://www.loshombres.com.br/tabela.html 'ਤੇ ਹੈ"
    ),
    "faq_identidade_lh": (
        "ਮੈਂ Los Hombres ਦਾ ਵਰਚੁਅਲ ਸਹਾਇਕ ਹਾਂ — ਇੱਕ ਬੋਟ ਜੋ ਸਟੂਡੀਓ ਦੀ "
        "ਅਧਿਕਾਰਤ ਜਾਣਕਾਰੀ ਨਾਲ 24 ਘੰਟੇ ਜਵਾਬ ਦਿੰਦਾ ਹੈ। ਮੈਂ Jonathan ਨਹੀਂ ਹਾਂ। ਟੀਮ ਨਾਲ ਗੱਲ ਕਰਨ ਲਈ, "
        "{label}: {url} ਦੀ ਵਰਤੋਂ ਕਰੋ (ਖੁੱਲ੍ਹਣ ਦੇ ਸਮੇਂ: "
        "ਸੋਮ–ਸ਼ੁੱਕਰ ਸਵੇਰੇ 9–ਸ਼ਾਮ 7, ਸ਼ਨੀ ਸਵੇਰੇ 9–ਦੁਪਹਿਰ 3)।"
    ),
    "faq_identidade_jtm": (
        "ਮੈਂ Jontattomasso ਬ੍ਰਾਂਡ ਦਾ ਵਰਚੁਅਲ ਸਹਾਇਕ ਹਾਂ — ਇੱਕ ਬੋਟ ਜੋ 24 ਘੰਟੇ ਜਵਾਬ ਦਿੰਦਾ ਹੈ। "
        "ਮੈਂ Jonathan ਨਹੀਂ ਹਾਂ ਅਤੇ ਉਹ ਇੱਥੇ ਨਿੱਜੀ ਤੌਰ 'ਤੇ ਜਵਾਬ ਨਹੀਂ ਦਿੰਦਾ। ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਅਤੇ "
        "VIP ਪਹੁੰਚ ਵਿਕਰੀ ਬੋਟ {bot} ਰਾਹੀਂ ਹੈ; ਅਧਿਕਾਰਤ ਵੈੱਬਸਾਈਟ https://jontattomasso.com/ ਹੈ।"
    ),
    "media_lh_photo": (
        "ਮੈਨੂੰ ਤੁਹਾਡੀ ਫਾਈਲ ਮਿਲ ਗਈ ਹੈ। ਜੇ ਇਹ ਜਮ੍ਹਾਂ/ਭੁਗਤਾਨ ਰਸੀਦ ਹੈ, ਕਿਰਪਾ ਕਰਕੇ ਇਸ ਨੂੰ "
        "{label}: {url} ਰਾਹੀਂ ਵੀ ਭੇਜੋ — ਉੱਥੇ ਸਟੂਡੀਓ ਇਸ ਦੀ ਪੁਸ਼ਟੀ ਕਰਦਾ ਹੈ। "
        "ਜੇ ਇਹ ਕੁਝ ਹੋਰ ਹੈ, ਮੈਨੂੰ ਟੈਕਸਟ ਵਿੱਚ ਦੱਸੋ ਤੁਹਾਨੂੰ ਕੀ ਚਾਹੀਦਾ ਹੈ।"
    ),
    "media_lh_audio": (
        "ਮੈਨੂੰ ਤੁਹਾਡਾ ਔਡੀਓ ਮਿਲ ਗਿਆ ਹੈ, ਪਰ ਮੈਂ ਇੱਥੇ ਅਜੇ ਔਡੀਓ ਨਹੀਂ ਸੁਣ ਸਕਦਾ। "
        "ਕੀ ਤੁਸੀਂ ਇਸ ਨੂੰ ਟਾਈਪ ਕਰ ਸਕਦੇ ਹੋ? ਜੇ ਜ਼ਰੂਰੀ ਹੈ, ਸਟੂਡੀਓ WhatsApp ਹੈ {url}।"
    ),
    "media_lh_video": (
        "ਮੈਨੂੰ ਤੁਹਾਡੀ ਵੀਡੀਓ ਮਿਲ ਗਈ ਹੈ, ਪਰ ਮੈਂ ਇੱਥੇ ਵੀਡੀਓ ਨਹੀਂ ਵੇਖ ਸਕਦਾ। ਮੈਨੂੰ "
        "ਟੈਕਸਟ ਵਿੱਚ ਦੱਸੋ ਤੁਹਾਨੂੰ ਕੀ ਚਾਹੀਦਾ ਹੈ — ਜਾਂ WhatsApp 'ਤੇ ਸਟੂਡੀਓ ਨਾਲ ਸੰਪਰਕ ਕਰੋ: {url}।"
    ),
    "media_lh_sticker": "ਮਿਲ ਗਿਆ! ਮੈਨੂੰ ਟੈਕਸਟ ਵਿੱਚ ਦੱਸੋ ਮੈਂ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ: ਤਕਨੀਕਾਂ, ਕੀਮਤਾਂ, ਸਥਾਨ ਜਾਂ ਬੁਕਿੰਗ।",
    "media_lh_generic": "ਮੈਨੂੰ ਤੁਹਾਡਾ ਸੁਨੇਹਾ ਮਿਲ ਗਿਆ ਹੈ। ਮੈਨੂੰ ਟੈਕਸਟ ਵਿੱਚ ਦੱਸੋ ਮੈਂ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ।",
    "media_jtm_photo": (
        "ਮੈਨੂੰ ਤੁਹਾਡੀ ਤਸਵੀਰ ਮਿਲ ਗਈ ਹੈ। ਜੇ ਇਹ ਭੁਗਤਾਨ ਜਾਂ ਪਹੁੰਚ ਗਲਤੀ ਦਾ ਸਕ੍ਰੀਨਸ਼ਾਟ ਹੈ, "
        "ਕਿਰਪਾ ਕਰਕੇ ਟੈਕਸਟ ਵਿੱਚ ਵਰਣਨ ਕਰੋ ਕਿ ਕੀ ਹੋਇਆ। ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਸਹਾਇਤਾ ਅਧਿਕਾਰਤ ਬੋਟ 'ਤੇ ਹੈ "
        "{bot} — ਉੱਥੇ, \"Já sou assinante\" ਬਟਨ ਦੀ ਵਰਤੋਂ ਕਰੋ।"
    ),
    "media_jtm_audio": (
        "ਮੈਨੂੰ ਤੁਹਾਡਾ ਔਡੀਓ ਮਿਲ ਗਿਆ ਹੈ, ਪਰ ਮੈਂ ਇੱਥੇ ਅਜੇ ਔਡੀਓ ਨਹੀਂ ਸੁਣ ਸਕਦਾ। "
        "ਕੀ ਤੁਸੀਂ ਟਾਈਪ ਕਰ ਸਕਦੇ ਹੋ ਕਿ ਤੁਹਾਨੂੰ ਕੀ ਚਾਹੀਦਾ ਹੈ?"
    ),
    "media_jtm_video": (
        "ਮੈਨੂੰ ਤੁਹਾਡੀ ਵੀਡੀਓ ਮਿਲ ਗਈ ਹੈ, ਪਰ ਮੈਂ ਇੱਥੇ ਵੀਡੀਓ ਨਹੀਂ ਵੇਖ ਜਾਂ ਭੇਜ ਸਕਦਾ। "
        "Jonathan ਦੀ ਅਧਿਕਾਰਤ ਸਮੱਗਰੀ VIP, OnlyFans ਅਤੇ Privacy 'ਤੇ ਹੈ — "
        "ਵੈੱਬਸਾਈਟ https://jontattomasso.com/ 'ਤੇ ਲਿੰਕ ਹਨ।"
    ),
    "media_jtm_sticker": "ਮਿਲ ਗਿਆ! ਮੈਨੂੰ ਟੈਕਸਟ ਵਿੱਚ ਦੱਸੋ ਮੈਂ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ: VIP, ਮੁਫ਼ਤ ਸਮੱਗਰੀ, ਟੈਟੂ ਜਾਂ ਹੋਰ ਪ੍ਰੋਜੈਕਟ।",
    "media_jtm_generic": "ਮੈਨੂੰ ਤੁਹਾਡਾ ਸੁਨੇਹਾ ਮਿਲ ਗਿਆ ਹੈ। ਮੈਨੂੰ ਟੈਕਸਟ ਵਿੱਚ ਦੱਸੋ ਮੈਂ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ।",
    "ai_fallback_lh": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਤੁਹਾਡੀ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ? ਕੋਈ ਵਿਕਲਪ ਚੁਣੋ ਜਾਂ ਮੈਨੂੰ ਦੱਸੋ ਕਿ ਤੁਸੀਂ ਕੀ ਲੱਭ ਰਹੇ ਹੋ।",
    "ai_fallback_jtm": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਤੁਹਾਡੀ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ? ਕੋਈ ਵਿਕਲਪ ਚੁਣੋ ਜਾਂ ਮੈਨੂੰ ਦੱਸੋ ਕਿ ਤੁਸੀਂ ਕੀ ਲੱਭ ਰਹੇ ਹੋ।",
    "empty_text": "ਕਿਰਪਾ ਕਰਕੇ ਆਪਣਾ ਸਵਾਲ ਟੈਕਸਟ ਵਿੱਚ ਭੇਜੋ ਅਤੇ ਮੈਂ ਤੁਹਾਡੀ ਮਦਦ ਕਰਾਂਗਾ।",
    "smalltalk_thanks": "ਤੁਹਾਡਾ ਸਵਾਗਤ ਹੈ! ਜੇ ਹੋਰ ਕੁਝ ਚਾਹੀਦਾ ਹੋਵੇ ਤਾਂ ਇੱਥੇ ਹੀ ਸੁਨੇਹਾ ਭੇਜੋ। 😊",
    "smalltalk_bye": "ਫਿਰ ਮਿਲਾਂਗੇ! ਜਦੋਂ ਵੀ ਲੋੜ ਹੋਵੇ, ਇੱਥੇ ਸੁਨੇਹਾ ਭੇਜੋ। 👋",
    "agenda_header": "{unit} ਲਈ, ਏਜੰਡੇ ਨਾਲ ਸਭ ਤੋਂ ਵਧੀਆ ਮੇਲ ਖਾਂਦੀਆਂ ਤਾਰੀਖਾਂ ਹਨ (ਸਿਰਫ਼ ਸੁਝਾਅ — ਸਟੂਡੀਓ ਪੁਸ਼ਟੀ ਕਰਦਾ ਹੈ):",
    "agenda_line": "{marker} {date} — {units} ਦਾ ਦਿਨ ({note})",
    "agenda_note_none": "ਸਾਂਝੇ ਏਜੰਡੇ ਵਿੱਚ ਕੋਈ ਮੁਲਾਕਾਤ ਦਰਜ ਨਹੀਂ",
    "agenda_note_busy": "ਏਜੰਡੇ ਵਿੱਚ ਪਹਿਲਾਂ ਹੀ ਹੈ: {titles}",
    "agenda_no_units": "ਕੋਈ ਸੇਵਾ ਪਰਿਭਾਸ਼ਿਤ ਨਹੀਂ",
    "agenda_close": "\nਸਮਾਂ ਲੌਕ ਕਰਨ ਲਈ, ਅਧਿਕਾਰਤ ਬੁਕਿੰਗ ਸਿਸਟਮ ਦੀ ਵਰਤੋਂ ਕਰੋ: https://www.loshombres.com.br/agendar — ਜਾਂ {label}: {url}",
}

_TA: dict[str, str] = {
    "lang_chosen": "✅ சரியானது! இனிமேல் நான் உங்களுக்கு {name} இல் உதவுவேன். மொழியை மாற்ற, /idioma என்று அனுப்பினால் போதும்.",
    "faq_parcerias_jtm": "விளம்பர கூட்டாண்மைகளை JG Multisserviços கையாள்கிறது — இதில் இரண்டு வெவ்வேறு பிரிவுகள் உள்ளன:\n\n📣 என்னை வேலைக்கு அமர்த்துங்கள் — உங்கள் பிராண்ட் அல்லது நிறுவனம் Jonathan ஐ விளம்பரதாரராக அமர்த்துகிறது. சுயவிவரங்கள், வடிவங்கள் மற்றும் அடையும் திறனுடன் காட்சிப்படுத்தல்: https://jontattomasso.com/parcerias/me-contrate/ · விலைகள் கோரிக்கையின் பேரில் · பண்டமாற்று ஏற்றுக்கொள்ளப்படும் · முன்மொழிவுகள்: agenciajontattomasso@gmail.com\n\n📝 உங்கள் சேனலைப் பதிவு செய்யுங்கள் — உங்களிடம் சேனல் அல்லது சுயவிவரம் உள்ளது, அவரது பிராண்டுகளை விளம்பரப்படுத்த வேலைக்கு அமர விரும்புகிறீர்களா? இணைப்புகள், துறை, பார்வையாளர்கள், அளவீடுகள் மற்றும் உங்கள் விலைப் பட்டியலுடன் சேனலைப் பதிவு செய்யுங்கள்: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · குழு மதிப்பாய்வு செய்து பொருத்தம் இருந்தால் தொடர்பு கொள்ளும் — பதிவு வேலைவாய்ப்பையோ காலக்கெடுவையோ உறுதி செய்யாது.\n\nபொதுப் பக்கம்: https://jontattomasso.com/parcerias/\n\nமாடலாக கூட்டுப்பணி மற்றும் பதிவு செய்தல் வேறு விஷயம்: அது அதிகாரப்பூர்வ இணையதளத்தின் மாடல் படிவம் வழியாக நடைபெறும்.",
    "faq_parcerias_lh": "பிராண்ட் கூட்டாண்மை மற்றும் விளம்பரம் JG Multisserviços இன் பணி, மசாஜ் சேவையினுடையது அல்ல. அதிகாரப்பூர்வ பக்கத்தில் https://jontattomasso.com/parcerias/ — இரண்டு பிரிவுகளுடன்: Jonathan ஐ விளம்பரதாரராக அமர்த்துவது அல்லது பிராண்டுகளை விளம்பரப்படுத்த உங்கள் சேனலைப் பதிவு செய்வது. அந்த தலைப்புக்கான போட் @JontattomassoIA_bot. இங்கே நான் Los Hombres இன் நுட்பங்கள், விலைகள் மற்றும் முன்பதிவை மட்டுமே கவனிக்கிறேன்.",
    "handoff_parcerias_jtm": "கூட்டாண்மை விலைகள், பேச்சுவார்த்தை மற்றும் முடிவு ஆகியவற்றை JG Multisserviços குழு நேரடியாகக் கையாள்கிறது — இந்த போட் அல்ல. உங்கள் முன்மொழிவை அதிகாரப்பூர்வ மின்னஞ்சல் agenciajontattomasso@gmail.com க்கு அல்லது https://jontattomasso.com/parcerias/ பக்கம் வழியாக அனுப்புங்கள் — உங்கள் தொடர்பை குழுவிடம் பதிவு செய்துவிட்டேன்.",
    "faq_parc_contratar": "Jonathan உங்கள் பிராண்டை விளம்பரப்படுத்த வேண்டுமா? அதிகாரப்பூர்வ காட்சிப்பெட்டி https://jontattomasso.com/parcerias/me-contrate/ — அங்கு சுயவிவரங்கள், விளம்பர வடிவங்கள் மற்றும் நெட்வொர்க்கின் அணுகல் (3,882,023 பின்தொடர்பவர்கள்) உள்ளது. விலைகள் கோரிக்கையின் பேரில் (sob consulta): JG Multisserviços குழு agenciajontattomasso@gmail.com இல் கையாள்கிறது. பண்டமாற்று (permuta)வும் ஏற்றுக்கொள்ளப்படுகிறது. உங்கள் முன்மொழிவை அங்கே அனுப்புங்கள்.",
    "faq_parc_cadastro": "Jonathan இன் பிராண்டுகளை விளம்பரப்படுத்த உங்கள் சேனலைப் பதிவு செய்ய அதிகாரப்பூர்வ படிவத்தைப் பயன்படுத்துங்கள்: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — சேனல்/சுயவிவரம், இணைப்புகள், துறை, பார்வையாளர்கள் மற்றும் அளவீடுகள், உங்கள் விலை அட்டவணை (tabela) மற்றும் தொடர்பு. பதிவு செயலற்றது: குழு மதிப்பாய்வு செய்து பொருத்தம் இருந்தால் தொடர்பு கொள்ளும் — பதிவு வேலைவாய்ப்பு அல்லது காலக்கெடுவை உறுதி செய்யாது.",
    "faq_parc_permuta": "பண்டமாற்று (permuta) ஏற்றுக்கொள்ளப்படுகிறது, ஆம் — அது அதிகாரப்பூர்வ காட்சிப்பெட்டியில் உள்ளது. ஆனால் விலைகள் மற்றும் நிபந்தனைகளை JG Multisserviços குழு நேரடியாகக் கையாள்கிறது: agenciajontattomasso@gmail.com அல்லது பக்கம் https://jontattomasso.com/parcerias/me-contrate/. நான் இங்கே விலைகளை முடிக்கவில்லை.",
    "faq_parc_formatos": "விளம்பர வடிவங்கள் காட்சிப்பெட்டியில் உள்ளன: stories (தனி மற்றும் இணைப்புடன் தொடர்), Reels/TikTok/Shorts (அவரது publi அல்லது உங்கள் தயார் உள்ளடக்கம்), நிலையான இடுகை, காம்போக்கள், மதிப்பாய்வு/அனுபவம், நேரலை/வருகை, பயன்பாட்டு உரிமைகளுடன் UGC மற்றும் பயோவில் இணைப்பு. மொத்த அணுகல்: 3,882,023 பின்தொடர்பவர்கள். விவரங்கள்: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Prazo garantido (உறுதியான காலக்கெடு) இல்லை: குழு ஒவ்வொரு முன்மொழிவையும் பதிவையும் மதிப்பாய்வு செய்து பொருத்தம் இருந்தால் பதிலளிக்கும். வேகப்படுத்த, எல்லாவற்றையும் முழுமையாக அனுப்புங்கள் (பிராண்ட் அல்லது சேனல், துறை, எண்கள் மற்றும் இலக்கு) agenciajontattomasso@gmail.com க்கு.",
    "faq_parc_escopo": "அது பிராண்டைப் பொறுத்தது: Jontattomasso மற்றும் டிஜிட்டல் தயாரிப்புகள் சர்வதேசம் (alcance internacional); Tauroo (பச்சை) மற்றும் Dionisio (புகைப்படம்) BH, Betim, Contagem மற்றும் மெட்ரோ பகுதிக்கு சேவை செய்கின்றன; Los Hombres உள்ளூர்/பிராந்தியம். பிரேசிலுக்கு வெளியே உள்ள பிராண்டுகள் டிஜிட்டல் முனைகளில் வரவேற்கப்படுகின்றன.",
    "faq_parc_modelos": "கூட்டாண்மை மாதிரிகள்: கட்டணம், இணைப்பு (afiliado — டிஜிட்டல் தயாரிப்புகள், Kiwify வழியாக 50%), பண்டமாற்று (permuta), கலப்பினம் மற்றும் தூதர். உங்கள் வழக்கிற்கு எது பொருந்தும் என்பதை குழு தீர்மானிக்கிறது: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 நீங்கள் விரும்பும் மொழியின் பெயரைத் தட்டச்சு செய்யுங்கள் (எ.கா. Polski, Türkçe, 한국어, தமிழ்):",
    "lang_search_choose": "அந்தப் பெயரில் ஒன்றுக்கு மேற்பட்ட மொழிகளைக் கண்டேன் — உங்களுடையதைத் தட்டுங்கள்:",
    "lang_search_not_found": "🤔 அந்த மொழியைக் கண்டுபிடிக்க முடியவில்லை. கீழே உள்ள பட்டியலைப் பாருங்கள் அல்லது 🔎 தேடு என்பதைத் தட்டி வேறு பெயரை முயற்சிக்கவும்:",
    "lang_search_did_you_mean": "🤔 இந்த மொழிகளில் ஒன்றைத்தான் குறிப்பிட்டீர்களா? உங்கள் மொழியைத் தட்டவும் — அல்லது 🔎 தேடு என்பதைத் தட்டி வேறு பெயரை முயற்சிக்கவும்:",
    "start_lh": (
        "வணக்கம்! Los Hombres க்கு வரவேற்கிறோம். நுட்பங்கள், விலைகள், "
        "இடங்கள் (Savassi மற்றும் Betim) மற்றும் முன்பதிவு குறித்து நான் உதவ முடியும். நான் எப்படி உதவ முடியும்?\n\n"
        "நான் இங்கே 24 மணி நேரமும் இருக்கிறேன். ஸ்டுடியோ குழு திறந்திருக்கும் நேரங்களில் WhatsApp இல் பதிலளிக்கிறது: "
        "திங்கள்–வெள்ளி, காலை 9–மாலை 7; சனி, காலை 9–பிற்பகல் 3."
    ),
    "start_jtm": (
        "வணக்கம்! நான் Jontattomasso இன் மெய்நிகர் உதவியாளர். நான் "
        "VIP சந்தா, உள்ளடக்கம் மற்றும் பச்சை குத்துதல் பற்றிய கேள்விகளுக்கு பதிலளிக்க முடியும். நான் எப்படி உதவ முடியும்?\n\n"
        "நான் இங்கே 24 மணி நேரமும் இருக்கிறேன் — ஆனால் நான் தனிப்பட்ட முறையில் பதிலளிக்கும் Jonathan அல்ல. சந்தா மற்றும் "
        "VIP அணுகல் விற்பனை பாட் @Jontattomasso_bot வழியாக நடைபெறுகிறது."
    ),
    "help_lh": (
        "நான் உங்களுக்கு உதவ முடியும்:\n"
        "• நுட்பங்கள் மற்றும் விலைகள் — அதிகாரப்பூர்வ விலைப்பட்டியல் மற்றும் ஒவ்வொரு நுட்பத்தின் இணைப்புகள்\n"
        "• எந்த நுட்பம் உங்களுக்கு ஏற்றது — https://www.loshombres.com.br/quiz.html இல் வினாடி வினா\n"
        "• முன்பதிவு — நேரங்கள் மற்றும் இடங்கள் (Savassi மற்றும் Betim)\n"
        "• விருப்பங்கள்/அனாம்னெசிஸ் படிவம் — உங்கள் நுட்பத்தின் இணைப்பு, உங்கள் மொழியில்\n"
        "• கேஷ்பேக் மற்றும் பரிந்துரைகள் — விதிகள் மற்றும் வாடிக்கையாளர் பகுதி\n"
        "• ஸ்டுடியோவுடன் பேசுங்கள் — WhatsApp (31) 98324-4713, திங்கள் முதல் வெள்ளி காலை 9–மாலை 7 மற்றும் சனி காலை 9–பிற்பகல் 3\n"
        "உங்கள் கேள்வியை உரையாக அனுப்புங்கள்."
    ),
    "help_jtm": (
        "நான் உங்களுக்கு உதவ முடியும்:\n"
        "• VIP திட்டங்கள் மற்றும் உள்ளடக்கம் — விலையைக் கேளுங்கள் அல்லது குழுவில் என்ன இருக்கிறது என்று கேளுங்கள்\n"
        "• இலவச உள்ளடக்கம் மற்றும் முன்னோட்டங்கள் — அதிகாரப்பூர்வ சேனல் மற்றும் இலவச சுயவிவரங்கள்\n"
        "• OnlyFans, Privacy, X மற்றும் Bluesky — அதிகாரப்பூர்வ இணைப்புகள்\n"
        "• பச்சை குத்துதல் (Tauroo) — மதிப்பீடுகள் ஸ்டுடியோ WhatsApp (31) 99126-6270 வழியாக மட்டுமே\n"
        "• புகைப்படம் (Dionisio Fotografia) — படப்பிடிப்புகள், பிறந்தநாள்கள் மற்றும் திருமணங்கள்\n"
        "• மசாஜ் (Los Hombres) — பாட் @LosHombresIA_bot அல்லது WhatsApp (31) 98324-4713\n"
        "• Jonathan உடன் பதிவு செய்தல், பாடநெறி மற்றும் கூட்டாண்மைகள் — அதிகாரப்பூர்வ வலைத்தளம் வழியாக\n"
        "• சந்தா ஆதரவு (பணம் செலுத்தினேன் ஆனால் அணுகல் இல்லை, அணுகல், பணத்தைத் திரும்பப் பெறுதல்) — @Jontattomasso_bot\n"
        "அதிகாரப்பூர்வ வலைத்தளம்: https://jontattomasso.com/"
    ),
    "handoff_generic": "அதை அதிகாரப்பூர்வ சேனல் கையாளுகிறது: {target}. நான் வேறு ஏதாவது உதவ முடியுமா?",
    "handoff_support": (
        "அது உங்கள் சந்தாவிற்கான ஆதரவு — அதிகாரப்பூர்வ பாட் அதைக் கையாளுகிறது: "
        "{label}: {url}. அங்கே, \"Já sou assinante\" பொத்தானைப் பயன்படுத்துங்கள், இருந்தால், கட்டண ரசீதை அனுப்புங்கள். "
        "நான் வேறு ஏதாவது உதவ முடியுமா?"
    ),
    "handoff_hours_note": " குழு திறந்திருக்கும் நேரங்களில் WhatsApp இல் பதிலளிக்கிறது: திங்கள்–வெள்ளி, காலை 9–மாலை 7; சனி, காலை 9–பிற்பகல் 3.",
    "faq_18_lh": (
        "Los Hombres இன் சேவைகள் பெரியவர்களுக்கு மட்டுமே (18+). "
        "நீங்கள் 18 வயதுக்குட்பட்டவராக இருந்தால், நான் இங்கே உங்களுக்கு உதவ முடியாது."
    ),
    "faq_18_jtm": (
        "Jontattomasso இன் உள்ளடக்கம் மற்றும் சந்தாக்கள் பெரியவர்களுக்கு மட்டுமே (18+). "
        "நீங்கள் 18 வயதுக்குட்பட்டவராக இருந்தால், நான் இங்கே உங்களுக்கு உதவ முடியாது."
    ),
    "faq_limite_lh": (
        "Los Hombres ஒரு மசாஜ் ஸ்டுடியோ: நாங்கள் பட்டியலில் உள்ள நுட்பங்களுடன் வேலை செய்கிறோம், "
        "ஒவ்வொரு அமர்வுக்கு முன்பும் ஒப்புக்கொள்ளப்பட்ட தொடும் பகுதிகள் மற்றும் வரம்புகளுடன். இது ஒரு துணைச் சேவை அல்ல, பாலியல் இதில் இல்லை. "
        "நுட்பங்களைப் பார்க்க, அதிகாரப்பூர்வ பட்டியல் https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "நேரில் சந்திப்பது Jontattomasso வழங்குவதில் ஒரு பகுதி அல்ல. அவரது உள்ளடக்கம் ஆன்லைனில் உள்ளது "
        "(Telegram இல் VIP, OnlyFans மற்றும் Privacy). நேரடி சேவைகள் அவரது பிராண்டுகளுடையவை — "
        "பச்சை குத்துதல் (Tauroo Tattoo), புகைப்படம் (Dionisio Fotografia) மற்றும் மசாஜ் (Los Hombres) — "
        "ஒவ்வொன்றும் அதன் அதிகாரப்பூர்வ சேனல் வழியாக."
    ),
    "faq_emergencia_jtm": "நீங்கள் இதை அனுபவிப்பதற்கு வருந்துகிறேன். அறிகுறிகள் வலுவாக இருந்தால் அல்லது தொடர்ந்தால், இப்போதே மருத்துவ உதவியை நாடுங்கள் அல்லது அவசர அறைக்குச் செல்லுங்கள் (SAMU: 192) — இங்கே பதிலுக்காகக் காத்திருக்காதீர்கள். நீங்கள் குழுவைத் தொடர்பு கொள்ள வேண்டுமானால், அதிகாரப்பூர்வ சேனல் {label}: {url}. நான் ஏற்கனவே உங்கள் செய்தியை குழுவிடம் பதிவு செய்துவிட்டேன்.",
    "faq_emergencia_lh": (
        "நீங்கள் இதை அனுபவிப்பதற்கு வருந்துகிறேன். அறிகுறிகள் வலுவாக இருந்தால் அல்லது "
        "தொடர்ந்தால், இப்போதே மருத்துவ உதவியை நாடுங்கள் அல்லது அவசர அறைக்குச் செல்லுங்கள் (SAMU: 192) — "
        "இங்கே பதிலுக்காகக் காத்திருக்காதீர்கள். ஸ்டுடியோவுக்கும் தெரிவிக்கவும் "
        "{label}: {url} வழியாக, அவர்கள் உங்கள் வழக்கைப் பின்தொடர முடியும். "
        "நான் ஏற்கனவே உங்கள் செய்தியை குழுவிடம் பதிவு செய்துவிட்டேன்."
    ),
    "faq_golpe_lh": (
        "புகாரளித்ததற்கு நன்றி — அது ஒரு மோசடி: ஒரே அதிகாரப்பூர்வ சேனல்கள் "
        "அதிகாரப்பூர்வ வலைத்தளம் https://www.loshombres.com.br/ மற்றும் ஸ்டுடியோ WhatsApp ({url}). அவற்றுக்கு வெளியே எதையும் ஒருபோதும் செலுத்தாதீர்கள். முடிந்தால், போலி "
        "சுயவிவரத்தின் @ அல்லது இணைப்பை இங்கே எனக்கு அனுப்புங்கள். உங்கள் புகாரை குழுவிடம் பதிவு செய்துவிட்டேன்."
    ),
    "faq_golpe_jtm": (
        "புகாரளித்ததற்கு நன்றி — அது ஒரு மோசடி: ஒரே அதிகாரப்பூர்வ சேனல்கள் "
        "அதிகாரப்பூர்வ வலைத்தளம் https://jontattomasso.com/ மற்றும் விற்பனை பாட் @Jontattomasso_bot. அவற்றுக்கு வெளியே எதையும் ஒருபோதும் செலுத்தாதீர்கள். முடிந்தால், போலி "
        "சுயவிவரத்தின் @ அல்லது இணைப்பை இங்கே எனக்கு அனுப்புங்கள். உங்கள் புகாரை குழுவிடம் பதிவு செய்துவிட்டேன்."
    ),
    "faq_vazamento_jtm": (
        "புகாரளித்ததற்கு நன்றி. VIP உள்ளடக்கம் சந்தாதாரர்களுக்கு மட்டுமே பிரத்யேகமானது மற்றும் பகிர்வது "
        "தடைசெய்யப்பட்டுள்ளது — கசியவிடுபவர்கள் நீக்கப்படுவார்கள். நீங்கள் அதைப் பார்த்த இணைப்பு அல்லது @ ஐ எனக்கு அனுப்புங்கள். "
        "புகாரை குழுவிடம் பதிவு செய்துவிட்டேன்."
    ),
    "faq_sinal_lh": (
        "முன்பதிவு செய்ய, ஸ்டுடியோ Pix வழியாக R$ 30,00 இலிருந்து தொடங்கும் முன்பணத்தைக் கேட்கிறது — மீதமுள்ளது "
        "அன்றைய தினம், ஸ்டுடியோவில் செலுத்தப்படுகிறது. அதிகாரப்பூர்வ Pix விசை முன்பதிவு ஓட்டத்திற்குள் மட்டுமே தோன்றும் "
        "(இங்கே ஒருபோதும் இல்லை). உங்கள் முன்பதிவை முடிக்க, தொடர்பு கொள்ளுங்கள் "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "VIP திட்டங்கள்: {plans} (BRL இலும் கிடைக்கிறது: {alt}). "
        "சந்தா செலுத்த, அதிகாரப்பூர்வ விற்பனை பாட் {bot} ஐப் பயன்படுத்துங்கள் — கட்டணம் மற்றும் குழு அணுகல் அங்கே நடைபெறுகிறது."
    ),
    "faq_vip_jtm": (
        "VIP என்பது Jonathan இன் பிரத்யேக Telegram குழு, அவரது முழு வீடியோக்கள் மற்றும் புகைப்படங்களுடன் "
        "— இலவச சுயவிவரங்களுக்குச் செல்லாத உள்ளடக்கம். "
        "திட்டங்கள்: {plans}. சந்தா செலுத்த, விற்பனை பாட் {bot} வழியாக."
    ),
    "faq_horarios_lh": (
        "எங்கள் திறந்திருக்கும் நேரங்கள்: திங்கள் முதல் வெள்ளி வரை, காலை 9 முதல் மாலை 7 வரை; சனி, காலை 9 முதல் பிற்பகல் 3 வரை. "
        "ஞாயிற்றுக்கிழமைகளில் நாங்கள் மூடியிருக்கிறோம். சேவை முன்பதிவு மூலம் மட்டுமே — உங்கள் நேரத்தைத் தேர்ந்தெடுக்கவும் "
        "முன்பதிவு அமைப்பில்: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "அதிகாரப்பூர்வ பட்டியலிலிருந்து சில விலைகள்: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "அனைத்து நுட்பங்களுடன் முழு பட்டியல் https://www.loshombres.com.br/tabela.html இல் உள்ளது"
    ),
    "faq_identidade_lh": (
        "நான் Los Hombres இன் மெய்நிகர் உதவியாளர் — ஸ்டுடியோவின் "
        "அதிகாரப்பூர்வ தகவலுடன் 24 மணி நேரமும் பதிலளிக்கும் ஒரு பாட். நான் Jonathan அல்ல. குழுவுடன் பேச, "
        "{label}: {url} ஐப் பயன்படுத்தவும் (திறந்திருக்கும் நேரங்கள்: "
        "திங்கள்–வெள்ளி காலை 9–மாலை 7, சனி காலை 9–பிற்பகல் 3)."
    ),
    "faq_identidade_jtm": (
        "நான் Jontattomasso பிராண்டின் மெய்நிகர் உதவியாளர் — 24 மணி நேரமும் பதிலளிக்கும் ஒரு பாட். "
        "நான் Jonathan அல்ல, அவர் இங்கே தனிப்பட்ட முறையில் பதிலளிப்பதில்லை. சந்தாக்கள் மற்றும் "
        "VIP அணுகல் விற்பனை பாட் {bot} வழியாக; அதிகாரப்பூர்வ வலைத்தளம் https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "உங்கள் கோப்பைப் பெற்றேன். அது முன்பணம்/கட்டண ரசீதாக இருந்தால், அதை "
        "{label}: {url} வழியாகவும் அனுப்புங்கள் — ஸ்டுடியோ அங்கே அதை உறுதிப்படுத்துகிறது. "
        "அது வேறு ஏதாவது என்றால், உங்களுக்கு என்ன தேவை என்று உரையில் சொல்லுங்கள்."
    ),
    "media_lh_audio": (
        "உங்கள் ஆடியோவைப் பெற்றேன், ஆனால் நான் இங்கே இன்னும் ஆடியோவைக் கேட்க முடியாது. "
        "அதைத் தட்டச்சு செய்ய முடியுமா? அவசரமாக இருந்தால், ஸ்டுடியோ WhatsApp {url}."
    ),
    "media_lh_video": (
        "உங்கள் வீடியோவைப் பெற்றேன், ஆனால் நான் இங்கே வீடியோக்களைப் பார்க்க முடியாது. என்னிடம் "
        "உரையில் சொல்லுங்கள் உங்களுக்கு என்ன தேவை — அல்லது WhatsApp இல் ஸ்டுடியோவைத் தொடர்பு கொள்ளுங்கள்: {url}."
    ),
    "media_lh_sticker": "கிடைத்தது! நான் எப்படி உதவ முடியும் என்று உரையில் சொல்லுங்கள்: நுட்பங்கள், விலைகள், இடங்கள் அல்லது முன்பதிவு.",
    "media_lh_generic": "உங்கள் செய்தியைப் பெற்றேன். நான் எப்படி உதவ முடியும் என்று உரையில் சொல்லுங்கள்.",
    "media_jtm_photo": (
        "உங்கள் படத்தைப் பெற்றேன். அது கட்டணம் அல்லது அணுகல் பிழையின் ஸ்கிரீன்ஷாட்டாக இருந்தால், "
        "என்ன நடந்தது என்று உரையில் விவரிக்கவும். சந்தா ஆதரவு அதிகாரப்பூர்வ பாட்டில் உள்ளது "
        "{bot} — அங்கே, \"Já sou assinante\" பொத்தானைப் பயன்படுத்தவும்."
    ),
    "media_jtm_audio": (
        "உங்கள் ஆடியோவைப் பெற்றேன், ஆனால் நான் இங்கே இன்னும் ஆடியோவைக் கேட்க முடியாது. "
        "உங்களுக்கு என்ன தேவை என்று தட்டச்சு செய்ய முடியுமா?"
    ),
    "media_jtm_video": (
        "உங்கள் வீடியோவைப் பெற்றேன், ஆனால் நான் இங்கே வீடியோக்களைப் பார்க்கவோ அனுப்பவோ முடியாது. "
        "Jonathan இன் அதிகாரப்பூர்வ உள்ளடக்கம் VIP, OnlyFans மற்றும் Privacy இல் உள்ளது — "
        "வலைத்தளம் https://jontattomasso.com/ இல் இணைப்புகள்."
    ),
    "media_jtm_sticker": "கிடைத்தது! நான் எப்படி உதவ முடியும் என்று உரையில் சொல்லுங்கள்: VIP, இலவச உள்ளடக்கம், பச்சை குத்துதல் அல்லது பிற திட்டங்கள்.",
    "media_jtm_generic": "உங்கள் செய்தியைப் பெற்றேன். நான் எப்படி உதவ முடியும் என்று உரையில் சொல்லுங்கள்.",
    "ai_fallback_lh": "வணக்கம்! நான் உங்களுக்கு எப்படி உதவ முடியும்? ஒரு விருப்பத்தைத் தட்டவும் அல்லது நீங்கள் தேடுவதைச் சொல்லவும்.",
    "ai_fallback_jtm": "வணக்கம்! நான் உங்களுக்கு எப்படி உதவ முடியும்? ஒரு விருப்பத்தைத் தட்டவும் அல்லது நீங்கள் தேடுவதைச் சொல்லவும்.",
    "empty_text": "உங்கள் கேள்வியை உரையாக அனுப்புங்கள், நான் உங்களுக்கு உதவுவேன்.",
    "smalltalk_thanks": "உங்களுக்கு நன்றி! வேறு ஏதாவது தேவைப்பட்டால் இங்கேயே செய்தி அனுப்புங்கள். 😊",
    "smalltalk_bye": "மீண்டும் சந்திப்போம்! தேவைப்படும்போது இங்கே செய்தி அனுப்புங்கள். 👋",
    "agenda_header": "{unit} க்கு, நிகழ்ச்சி நிரலுடன் சிறப்பாகப் பொருந்தும் தேதிகள் (பரிந்துரை மட்டுமே — ஸ்டுடியோ உறுதிப்படுத்துகிறது):",
    "agenda_line": "{marker} {date} — {units} இன் நாள் ({note})",
    "agenda_note_none": "பகிரப்பட்ட நிகழ்ச்சி நிரலில் எந்த சந்திப்பும் பதிவு செய்யப்படவில்லை",
    "agenda_note_busy": "நிகழ்ச்சி நிரலில் ஏற்கனவே உள்ளது: {titles}",
    "agenda_no_units": "வரையறுக்கப்பட்ட சேவை இல்லை",
    "agenda_close": "\nநேரத்தைப் பூட்ட, அதிகாரப்பூர்வ முன்பதிவு அமைப்பைப் பயன்படுத்தவும்: https://www.loshombres.com.br/agendar — அல்லது {label}: {url}",
}

_FA: dict[str, str] = {
    "lang_chosen": "✅ عالی شد! از این به بعد به زبان {name} به شما کمک می‌کنم. برای تغییر زبان، کافی است /idioma را ارسال کنید.",
    "faq_parcerias_jtm": "مشارکت‌های تبلیغاتی توسط JG Multisserviços مدیریت می‌شود — و دو مسیر متفاوت دارد:\n\n📣 من را استخدام کنید — برند یا شرکت شما Jonathan را به‌عنوان مروّج استخدام می‌کند. ویترین با پروفایل‌ها، قالب‌ها و دامنه دسترسی: https://jontattomasso.com/parcerias/me-contrate/ · قیمت‌ها با درخواست · مبادله پذیرفته می‌شود · پیشنهادها: agenciajontattomasso@gmail.com\n\n📝 کانال خود را ثبت کنید — کانال یا پروفایلی دارید و می‌خواهید برای تبلیغ برندهای او استخدام شوید؟ کانال خود را با پیوندها، حوزه، مخاطب، معیارها و فهرست قیمت خود ثبت کنید: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · تیم بررسی می‌کند و در صورت تناسب تماس می‌گیرد — ثبت‌نام نه استخدام را تضمین می‌کند نه مهلت را.\n\nصفحه عمومی: https://jontattomasso.com/parcerias/\n\nهمکاری و ضبط به‌عنوان مدل موضوع دیگری است: از طریق فرم مدل در وب‌سایت رسمی انجام می‌شود.",
    "faq_parcerias_lh": "مشارکت برندها و تبلیغات بر عهده JG Multisserviços است، نه خدمات ماساژ. در صفحه رسمی https://jontattomasso.com/parcerias/ — با دو مسیر: استخدام Jonathan به‌عنوان مروّج یا ثبت کانال شما برای تبلیغ برندها. ربات آن موضوع @JontattomassoIA_bot است. اینجا فقط تکنیک‌ها، قیمت‌ها و رزرو Los Hombres را پوشش می‌دهم.",
    "handoff_parcerias_jtm": "قیمت‌ها، مذاکره و نهایی‌سازی مشارکت مستقیماً توسط تیم JG Multisserviços انجام می‌شود — نه این ربات. پیشنهاد خود را به ایمیل رسمی agenciajontattomasso@gmail.com یا از طریق صفحه https://jontattomasso.com/parcerias/ ارسال کنید — و من اطلاعات تماس شما را نزد تیم ثبت کردم.",
    "faq_parc_contratar": "می‌خواهید Jonathan برند شما را تبلیغ کند؟ ویترین رسمی https://jontattomasso.com/parcerias/me-contrate/ است — پروفایل‌ها، قالب‌های تبلیغ و دسترسی شبکه (3,882,023 دنبال‌کننده) آنجاست. قیمت‌ها با درخواست (sob consulta) است: تیم JG Multisserviços از طریق agenciajontattomasso@gmail.com رسیدگی می‌کند. مبادله (permuta) هم پذیرفته می‌شود. پیشنهاد خود را به آنجا بفرستید.",
    "faq_parc_cadastro": "برای ثبت کانال خود جهت تبلیغ برندهای Jonathan از فرم رسمی استفاده کنید: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — کانال/پروفایل، پیوندها، حوزه، مخاطب و معیارها، جدول قیمت شما (tabela) و تماس. ثبت‌نام غیرفعال است: تیم بررسی می‌کند و در صورت تناسب تماس می‌گیرد — ثبت‌نام استخدام یا مهلت را تضمین نمی‌کند.",
    "faq_parc_permuta": "مبادله (permuta) پذیرفته می‌شود، بله — در ویترین رسمی هست. اما قیمت‌ها و شرایط را مستقیماً تیم JG Multisserviços رسیدگی می‌کند: agenciajontattomasso@gmail.com یا صفحه https://jontattomasso.com/parcerias/me-contrate/. من اینجا قیمت نمی‌بندم.",
    "faq_parc_formatos": "قالب‌های تبلیغ در ویترین هستند: stories (تکی و سری با پیوند)، Reels/TikTok/Shorts (تبلیغ او یا محتوای آماده شما)، پست ثابت، کمبوها، بررسی/تجربه، لایو/حضور، UGC با حق استفاده و پیوند در بیو. دسترسی کل: 3,882,023 دنبال‌کننده. جزئیات: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Prazo garantido (مهلت تضمینی) وجود ندارد: تیم هر پیشنهاد و ثبت‌نام را بررسی می‌کند و در صورت تناسب پاسخ می‌دهد. برای سرعت، همه چیز را کامل بفرستید (برند یا کانال، حوزه، اعداد و هدف) به agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "بستگی به برند دارد: Jontattomasso و محصولات دیجیتال بین‌المللی هستند (alcance internacional)؛ Tauroo (تاتو) و Dionisio (عکاسی) به BH، Betim، Contagem و منطقه مترو خدمات می‌دهند؛ Los Hombres محلی/منطقه‌ای است. برندهای خارج از برزیل در جبهه‌های دیجیتال پذیرفته می‌شوند.",
    "faq_parc_modelos": "مدل‌های مشارکت: پولی، وابسته (afiliado — محصولات دیجیتال، 50٪ از طریق Kiwify)، مبادله (permuta)، ترکیبی و سفیر. اینکه کدام برای شما صدق می‌کند را تیم تعیین می‌کند: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 نام زبانی را که می‌خواهید بنویسید (مثلاً Polski، Türkçe، 한국어، فارسی):",
    "lang_search_choose": "بیش از یک زبان با این نام پیدا کردم — روی زبان خودتان بزنید:",
    "lang_search_not_found": "🤔 آن زبان را پیدا نکردم. فهرست زیر را ببینید یا روی 🔎 جستجو بزنید و نام دیگری را امتحان کنید:",
    "lang_search_did_you_mean": "🤔 منظورتان یکی از این زبان‌ها بود؟ روی زبان خودتان بزنید — یا برای امتحان نامی دیگر روی 🔎 جستجو بزنید:",
    "start_lh": (
        "سلام! به Los Hombres خوش آمدید. می‌توانم در مورد تکنیک‌ها، قیمت‌ها، "
        "مکان‌ها (Savassi و Betim) و رزرو به شما کمک کنم. چطور می‌توانم کمک کنم؟\n\n"
        "من ۲۴ ساعته اینجا هستم. تیم استودیو در ساعات کاری از طریق واتس‌اپ پاسخ می‌دهد: "
        "دوشنبه تا جمعه، ۹ صبح تا ۷ عصر؛ شنبه، ۹ صبح تا ۳ بعد از ظهر."
    ),
    "start_jtm": (
        "سلام! من دستیار مجازی Jontattomasso هستم. می‌توانم به سؤالات مربوط به "
        "اشتراک VIP، محتوا و تاتو پاسخ دهم. چطور می‌توانم کمک کنم؟\n\n"
        "من ۲۴ ساعته اینجا هستم — اما من Jonathan نیستم که شخصاً پاسخ دهد. اشتراک و "
        "دسترسی VIP از طریق ربات فروش @Jontattomasso_bot انجام می‌شود."
    ),
    "help_lh": (
        "می‌توانم در این موارد به شما کمک کنم:\n"
        "• تکنیک‌ها و قیمت‌ها — فهرست رسمی قیمت‌ها و پیوندهای هر تکنیک\n"
        "• کدام تکنیک برای شما مناسب است — آزمون در https://www.loshombres.com.br/quiz.html\n"
        "• رزرو — زمان‌ها و مکان‌ها (Savassi و Betim)\n"
        "• فرم ترجیحات/سوابق پزشکی — پیوند تکنیک شما، به زبان شما\n"
        "• بازگشت وجه و معرفی — قوانین و ناحیه مشتری\n"
        "• صحبت با استودیو — واتس‌اپ (31) 98324-4713، دوشنبه تا جمعه ۹ صبح تا ۷ عصر و شنبه ۹ صبح تا ۳ بعد از ظهر\n"
        "فقط سؤال خود را به صورت متن ارسال کنید."
    ),
    "help_jtm": (
        "می‌توانم در این موارد به شما کمک کنم:\n"
        "• طرح‌ها و محتوای VIP — از من قیمت یا محتوای گروه را بپرسید\n"
        "• محتوای رایگان و پیش‌نمایش‌ها — کانال رسمی و پروفایل‌های رایگان\n"
        "• OnlyFans، Privacy، X و Bluesky — پیوندهای رسمی\n"
        "• تاتو (Tauroo) — قیمت فقط از طریق واتس‌اپ استودیو (31) 99126-6270\n"
        "• عکاسی (Dionisio Fotografia) — عکاسی، تولدها و عروسی‌ها\n"
        "• ماساژ (Los Hombres) — ربات @LosHombresIA_bot یا واتس‌اپ (31) 98324-4713\n"
        "• ضبط با Jonathan، دوره و همکاری‌ها — از طریق وب‌سایت رسمی\n"
        "• پشتیبانی اشتراک (پرداخت کردم اما دسترسی ندارم، دسترسی، بازپرداخت) — @Jontattomasso_bot\n"
        "وب‌سایت رسمی: https://jontattomasso.com/"
    ),
    "handoff_generic": "آن را کانال رسمی انجام می‌دهد: {target}. آیا می‌توانم در مورد دیگری به شما کمک کنم؟",
    "handoff_support": (
        "این پشتیبانی اشتراک شماست — ربات رسمی آن را انجام می‌دهد: "
        "{label}: {url}. در آنجا، از دکمه \"Já sou assinante\" استفاده کنید و اگر دارید، رسید پرداخت را ارسال کنید. "
        "آیا می‌توانم در مورد دیگری به شما کمک کنم؟"
    ),
    "handoff_hours_note": " تیم در ساعات کاری از طریق واتس‌اپ پاسخ می‌دهد: دوشنبه تا جمعه، ۹ صبح تا ۷ عصر؛ شنبه، ۹ صبح تا ۳ بعد از ظهر.",
    "faq_18_lh": (
        "خدمات Los Hombres فقط برای بزرگسالان (۱۸+) است. "
        "اگر زیر ۱۸ سال هستید، نمی‌توانم اینجا به شما کمک کنم."
    ),
    "faq_18_jtm": (
        "محتوا و اشتراک‌های Jontattomasso فقط برای بزرگسالان (۱۸+) است. "
        "اگر زیر ۱۸ سال هستید، نمی‌توانم اینجا به شما کمک کنم."
    ),
    "faq_limite_lh": (
        "Los Hombres یک استودیوی ماساژ است: ما با تکنیک‌های کاتالوگ کار می‌کنیم، "
        "با نواحی لمس و محدودیت‌هایی که قبل از هر جلسه توافق شده است. این سرویس اسکورت نیست و شامل رابطه جنسی نمی‌شود. "
        "برای مشاهده تکنیک‌ها، فهرست رسمی این است https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "ملاقات‌های حضوری بخشی از آنچه Jontattomasso ارائه می‌دهد نیست. محتوای او آنلاین است "
        "(VIP در تلگرام، OnlyFans و Privacy). خدمات حضوری متعلق به برندهای اوست — "
        "تاتو (Tauroo Tattoo)، عکاسی (Dionisio Fotografia) و ماساژ (Los Hombres) — "
        "هر کدام از طریق کانال رسمی خود."
    ),
    "faq_emergencia_jtm": "متأسفم که این را تجربه می‌کنید. اگر علائم شدید هستند یا ادامه دارند، همین حالا به دنبال مراقبت پزشکی باشید یا به اورژانس بروید (SAMU: 192) — منتظر پاسخ اینجا نمانید. اگر نیاز دارید با تیم در تماس باشید، کانال رسمی {label}: {url} است. من قبلاً پیام شما را نزد تیم ثبت کرده‌ام.",
    "faq_emergencia_lh": (
        "متأسفم که این را تجربه می‌کنید. اگر علائم شدید هستند یا "
        "ادامه دارند، همین حالا به دنبال مراقبت پزشکی باشید یا به اورژانس بروید (SAMU: 192) — "
        "منتظر پاسخ اینجا نمانید. همچنین استودیو را از طریق "
        "{label}: {url} مطلع کنید تا بتوانند پرونده شما را پیگیری کنند. "
        "من قبلاً پیام شما را نزد تیم ثبت کرده‌ام."
    ),
    "faq_golpe_lh": (
        "از گزارش شما متشکرم — این یک کلاهبرداری است: تنها کانال‌های رسمی "
        "وب‌سایت رسمی https://www.loshombres.com.br/ و واتس‌اپ استودیو ({url}) هستند. هرگز خارج از آنها چیزی پرداخت نکنید. اگر می‌توانید، @ یا پیوند پروفایل "
        "جعلی را اینجا برای من ارسال کنید. من گزارش شما را نزد تیم ثبت کرده‌ام."
    ),
    "faq_golpe_jtm": (
        "از گزارش شما متشکرم — این یک کلاهبرداری است: تنها کانال‌های رسمی "
        "وب‌سایت رسمی https://jontattomasso.com/ و ربات فروش @Jontattomasso_bot هستند. هرگز خارج از آنها چیزی پرداخت نکنید. اگر می‌توانید، @ یا پیوند پروفایل "
        "جعلی را اینجا برای من ارسال کنید. من گزارش شما را نزد تیم ثبت کرده‌ام."
    ),
    "faq_vazamento_jtm": (
        "از گزارش شما متشکرم. محتوای VIP منحصراً برای مشترکان است و اشتراک‌گذاری "
        "ممنوع است — کسانی که نشت می‌دهند حذف می‌شوند. لطفاً پیوند یا @ جایی که آن را دیده‌اید برای من ارسال کنید. "
        "من گزارش را نزد تیم ثبت کرده‌ام."
    ),
    "faq_sinal_lh": (
        "برای رزرو، استودیو ودیعه‌ای از R$ 30,00 از طریق Pix درخواست می‌کند — بقیه "
        "در همان روز، در استودیو پرداخت می‌شود. کلید رسمی Pix فقط در داخل فرآیند رزرو ظاهر می‌شود "
        "(هرگز اینجا نیست). برای تکمیل رزرو خود، تماس بگیرید با "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "طرح‌های VIP عبارتند از: {plans} (به BRL نیز موجود است: {alt}). "
        "برای اشتراک، از ربات فروش رسمی {bot} استفاده کنید — پرداخت و دسترسی به گروه در آنجا انجام می‌شود."
    ),
    "faq_vip_jtm": (
        "VIP گروه تلگرام انحصاری Jonathan است، با ویدیوها و عکس‌های کامل او "
        "— محتوایی که به پروفایل‌های رایگان نمی‌رود. "
        "طرح‌ها: {plans}. برای اشتراک، از طریق ربات فروش {bot}."
    ),
    "faq_horarios_lh": (
        "ساعات کاری ما: دوشنبه تا جمعه، از ۹ صبح تا ۷ عصر؛ شنبه، از ۹ صبح تا ۳ بعد از ظهر است. "
        "یکشنبه‌ها تعطیل هستیم. خدمات فقط با قرار قبلی است — زمان خود را انتخاب کنید "
        "در سیستم رزرو: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "برخی قیمت‌ها از کاتالوگ رسمی: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "فهرست کامل، با تمام تکنیک‌ها، در https://www.loshombres.com.br/tabela.html است"
    ),
    "faq_identidade_lh": (
        "من دستیار مجازی Los Hombres هستم — رباتی که ۲۴ ساعته با "
        "اطلاعات رسمی استودیو پاسخ می‌دهد. من Jonathan نیستم. برای صحبت با تیم، "
        "از {label}: {url} استفاده کنید (ساعات کاری: "
        "دوشنبه تا جمعه ۹ صبح تا ۷ عصر، شنبه ۹ صبح تا ۳ بعد از ظهر)."
    ),
    "faq_identidade_jtm": (
        "من دستیار مجازی برند Jontattomasso هستم — رباتی که ۲۴ ساعته پاسخ می‌دهد. "
        "من Jonathan نیستم و او شخصاً اینجا پاسخ نمی‌دهد. اشتراک‌ها و "
        "دسترسی VIP از طریق ربات فروش {bot} است؛ وب‌سایت رسمی https://jontattomasso.com/ است."
    ),
    "media_lh_photo": (
        "فایل شما را دریافت کردم. اگر رسید ودیعه/پرداخت است، لطفاً آن را همچنین "
        "از طریق {label}: {url} ارسال کنید — استودیو در آنجا آن را تأیید می‌کند. "
        "اگر چیز دیگری است، به صورت متن به من بگویید چه چیزی نیاز دارید."
    ),
    "media_lh_audio": (
        "صدای شما را دریافت کردم، اما هنوز نمی‌توانم اینجا به پیام‌های صوتی گوش دهم. "
        "می‌توانید آن را تایپ کنید؟ اگر فوری است، واتس‌اپ استودیو {url} است."
    ),
    "media_lh_video": (
        "ویدیوی شما را دریافت کردم، اما نمی‌توانم اینجا ویدیو تماشا کنم. به من "
        "به صورت متن بگویید چه چیزی نیاز دارید — یا از طریق واتس‌اپ با استودیو تماس بگیرید: {url}."
    ),
    "media_lh_sticker": "دریافت شد! به صورت متن به من بگویید چطور می‌توانم کمک کنم: تکنیک‌ها، قیمت‌ها، مکان‌ها یا رزرو.",
    "media_lh_generic": "پیام شما را دریافت کردم. به صورت متن به من بگویید چطور می‌توانم کمک کنم.",
    "media_jtm_photo": (
        "تصویر شما را دریافت کردم. اگر اسکرین‌شات خطای پرداخت یا دسترسی است، "
        "لطفاً به صورت متن توضیح دهید چه اتفاقی افتاده است. پشتیبانی اشتراک در ربات رسمی "
        "{bot} است — در آنجا، از دکمه \"Já sou assinante\" استفاده کنید."
    ),
    "media_jtm_audio": (
        "صدای شما را دریافت کردم، اما هنوز نمی‌توانم اینجا به پیام‌های صوتی گوش دهم. "
        "می‌توانید آنچه نیاز دارید را تایپ کنید؟"
    ),
    "media_jtm_video": (
        "ویدیوی شما را دریافت کردم، اما نمی‌توانم اینجا ویدیو تماشا کنم یا ارسال کنم. "
        "محتوای رسمی Jonathan در VIP، OnlyFans و Privacy است — "
        "پیوندها در وب‌سایت https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "دریافت شد! به صورت متن به من بگویید چطور می‌توانم کمک کنم: VIP، محتوای رایگان، تاتو یا پروژه‌های دیگر.",
    "media_jtm_generic": "پیام شما را دریافت کردم. به صورت متن به من بگویید چطور می‌توانم کمک کنم.",
    "ai_fallback_lh": "سلام! چطور می‌توانم کمکتان کنم؟ روی یکی از گزینه‌ها بزنید یا بگویید دنبال چه هستید.",
    "ai_fallback_jtm": "سلام! چطور می‌توانم کمکتان کنم؟ روی یکی از گزینه‌ها بزنید یا بگویید دنبال چه هستید.",
    "empty_text": "لطفاً سؤال خود را به صورت متن ارسال کنید و من به شما کمک خواهم کرد.",
    "smalltalk_thanks": "خواهش می‌کنم! اگر چیز دیگری نیاز داشتید، همینجا پیام بدهید. 😊",
    "smalltalk_bye": "به امید دیدار! هر وقت نیاز داشتید همینجا پیام بدهید. 👋",
    "agenda_header": "برای {unit}، تاریخ‌هایی که بهترین تطابق را با برنامه دارند عبارتند از (فقط پیشنهاد — استودیو تأیید می‌کند):",
    "agenda_line": "{marker} {date} — روز {units} ({note})",
    "agenda_note_none": "هیچ قرار ملاقاتی در تقویم مشترک ثبت نشده است",
    "agenda_note_busy": "تقویم از قبل دارد: {titles}",
    "agenda_no_units": "هیچ خدمتی تعریف نشده است",
    "agenda_close": "\nبرای قفل کردن زمان، از سیستم رزرو رسمی استفاده کنید: https://www.loshombres.com.br/agendar — یا {label}: {url}",
}

_MR: dict[str, str] = {
    "lang_chosen": "✅ छान! आतापासून मी तुम्हाला {name} मध्ये मदत करेन. भाषा बदलण्यासाठी फक्त /idioma पाठवा.",
    "faq_parcerias_jtm": "प्रचार भागीदारी JG Multisserviços हाताळते — आणि त्याचे दोन वेगळे भाग आहेत:\n\n📣 मला कामावर घ्या — तुमचा ब्रँड किंवा कंपनी Jonathan ला प्रमोटर म्हणून कामावर घेते. प्रोफाइल, स्वरूप आणि पोहोच असलेले प्रदर्शन: https://jontattomasso.com/parcerias/me-contrate/ · किंमती विनंतीवर · वस्तुविनिमय स्वीकार्य · प्रस्ताव: agenciajontattomasso@gmail.com\n\n📝 तुमचे चॅनेल नोंदवा — तुमच्याकडे चॅनेल किंवा प्रोफाइल आहे आणि तुम्हाला त्याच्या ब्रँडचा प्रचार करण्यासाठी कामावर घेतले जावे असे वाटते? तुमचे चॅनेल दुवे, क्षेत्र, प्रेक्षक, मेट्रिक्स आणि तुमच्या दरयादीसह नोंदवा: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · संघ पुनरावलोकन करतो आणि जुळणी असल्यास संपर्क करतो — नोंदणी कामावर घेण्याची किंवा मुदतीची हमी देत नाही.\n\nसामान्य पृष्ठ: https://jontattomasso.com/parcerias/\n\nमॉडेल म्हणून सहयोग आणि चित्रीकरण हा वेगळा विषय आहे: तो अधिकृत वेबसाइटवरील मॉडेल फॉर्मद्वारे होतो.",
    "faq_parcerias_lh": "ब्रँड भागीदारी आणि प्रचार हे JG Multisserviços चे काम आहे, मसाज सेवेचे नाही. अधिकृत पृष्ठावर https://jontattomasso.com/parcerias/ — दोन भागांसह: Jonathan ला प्रमोटर म्हणून कामावर घेणे किंवा ब्रँडच्या प्रचारासाठी तुमचे चॅनेल नोंदवणे. त्या विषयाचा बॉट @JontattomassoIA_bot आहे. येथे मी फक्त Los Hombres च्या तंत्र, किंमती आणि बुकिंग पाहतो.",
    "handoff_parcerias_jtm": "भागीदारीचे दर, वाटाघाटी आणि अंतिमीकरण थेट JG Multisserviços चा संघ हाताळतो — हा बॉट नाही. तुमचा प्रस्ताव अधिकृत ईमेल agenciajontattomasso@gmail.com वर किंवा https://jontattomasso.com/parcerias/ पृष्ठाद्वारे पाठवा — आणि मी तुमचा संपर्क संघाकडे नोंदवला आहे.",
    "faq_parc_contratar": "Jonathan ने तुमच्या ब्रँडची जाहिरात करावी असे वाटते का? अधिकृत शोकेस आहे https://jontattomasso.com/parcerias/me-contrate/ — तिथे प्रोफाइल, जाहिरात स्वरूपे आणि नेटवर्कची पोहोच (3,882,023 फॉलोअर्स) आहे. दर विनंतीवर (sob consulta): JG Multisserviços चा संघ agenciajontattomasso@gmail.com वर हाताळतो. देवाणघेवाण (permuta) देखील स्वीकारली जाते. तुमचा प्रस्ताव तिथे पाठवा.",
    "faq_parc_cadastro": "Jonathan च्या ब्रँडची जाहिरात करण्यासाठी तुमचे चॅनेल नोंदवण्यासाठी अधिकृत फॉर्म वापरा: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — चॅनेल/प्रोफाइल, दुवे, क्षेत्र, प्रेक्षक आणि मेट्रिक्स, तुमची दर यादी (tabela) आणि संपर्क. नोंदणी निष्क्रिय आहे: संघ पुनरावलोकन करतो आणि जुळणी असल्यास संपर्क साधतो — नोंदणी नोकरी किंवा मुदतीची हमी देत नाही.",
    "faq_parc_permuta": "देवाणघेवाण (permuta) स्वीकारली जाते, हो — ती अधिकृत शोकेसमध्ये आहे. पण दर आणि अटी थेट JG Multisserviços चा संघ हाताळतो: agenciajontattomasso@gmail.com किंवा पृष्ठ https://jontattomasso.com/parcerias/me-contrate/. मी इथे दर बंद करत नाही.",
    "faq_parc_formatos": "जाहिरात स्वरूपे शोकेसमध्ये आहेत: stories (एकल आणि दुव्यासह मालिका), Reels/TikTok/Shorts (त्याची publi किंवा तुमची तयार सामग्री), निश्चित पोस्ट, कॉम्बो, पुनरावलोकन/अनुभव, लाइव्ह/उपस्थिती, वापर हक्कांसह UGC आणि बायोमध्ये दुवा. एकूण पोहोच: 3,882,023 फॉलोअर्स. तपशील: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Prazo garantido (हमीची मुदत) नाही: संघ प्रत्येक प्रस्ताव आणि नोंदणीचे पुनरावलोकन करतो आणि जुळणी असल्यास उत्तर देतो. गतीसाठी सर्व काही पूर्ण पाठवा (ब्रँड किंवा चॅनेल, क्षेत्र, आकडे आणि उद्दिष्ट) agenciajontattomasso@gmail.com वर.",
    "faq_parc_escopo": "ते ब्रँडवर अवलंबून आहे: Jontattomasso आणि डिजिटल उत्पादने आंतरराष्ट्रीय आहेत (alcance internacional); Tauroo (टॅटू) आणि Dionisio (छायाचित्रण) BH, Betim, Contagem आणि मेट्रो प्रदेशात सेवा देतात; Los Hombres स्थानिक/प्रादेशिक आहे. ब्राझीलबाहेरील ब्रँड डिजिटल आघाड्यांवर स्वागतार्ह आहेत.",
    "faq_parc_modelos": "भागीदारी मॉडेल: सशुल्क, संलग्न (afiliado — डिजिटल उत्पादने, Kiwify द्वारे 50%), देवाणघेवाण (permuta), संकरित आणि राजदूत. तुमच्या प्रकरणात कोणते लागू होते हे संघ ठरवतो: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 तुम्हाला हव्या असलेल्या भाषेचे नाव लिहा (उदा. Polski, Türkçe, 한국어, मराठी):",
    "lang_search_choose": "मला त्या नावाच्या एकापेक्षा जास्त भाषा सापडल्या — तुमच्या भाषेवर टॅप करा:",
    "lang_search_not_found": "🤔 मला ती भाषा सापडली नाही. खालील यादी पाहा किंवा 🔎 शोधा वर टॅप करून दुसरे नाव वापरून पाहा:",
    "lang_search_did_you_mean": "🤔 तुमचा अर्थ यांपैकी एखादी भाषा होता का? तुमच्या भाषेवर टॅप करा — किंवा 🔎 शोधा वर टॅप करून दुसरे नाव वापरून पाहा:",
    "start_lh": (
        "नमस्कार! Los Hombres मध्ये तुमचे स्वागत आहे. मी तंत्रे, किंमती, "
        "स्थाने (Savassi आणि Betim) आणि बुकिंगबाबत मदत करू शकतो. मी तुमची कशी मदत करू शकतो?\n\n"
        "मी येथे २४ तास उपलब्ध आहे. स्टुडिओ टीम उघडण्याच्या वेळेत WhatsApp वर उत्तर देते: "
        "सोम–शुक्र, सकाळी ९–संध्याकाळी ७; शनि, सकाळी ९–दुपारी ३."
    ),
    "start_jtm": (
        "नमस्कार! मी Jontattomasso चा व्हर्च्युअल असिस्टंट आहे. मी "
        "VIP सबस्क्रिप्शन, कंटेंट आणि टॅटूबद्दलच्या प्रश्नांची उत्तरे देऊ शकतो. मी तुमची कशी मदत करू शकतो?\n\n"
        "मी येथे २४ तास उपलब्ध आहे — पण मी Jonathan नाही जो वैयक्तिकरित्या उत्तर देतो. सबस्क्रिप्शन आणि "
        "VIP प्रवेश विक्री बॉट @Jontattomasso_bot द्वारे होतो."
    ),
    "help_lh": (
        "मी तुम्हाला यामध्ये मदत करू शकतो:\n"
        "• तंत्रे आणि किंमती — अधिकृत किंमत यादी आणि प्रत्येक तंत्राच्या लिंक्स\n"
        "• कोणते तंत्र तुमच्यासाठी योग्य आहे — https://www.loshombres.com.br/quiz.html वरील क्विझ\n"
        "• बुकिंग — वेळा आणि स्थाने (Savassi आणि Betim)\n"
        "• पसंती/anamnesis फॉर्म — तुमच्या तंत्राची लिंक, तुमच्या भाषेत\n"
        "• कॅशबॅक आणि रेफरल — नियम आणि क्लायंट एरिया\n"
        "• स्टुडिओशी बोला — WhatsApp (31) 98324-4713, सोम ते शुक्र सकाळी ९–संध्याकाळी ७ आणि शनि सकाळी ९–दुपारी ३\n"
        "फक्त तुमचा प्रश्न मजकुरात पाठवा."
    ),
    "help_jtm": (
        "मी तुम्हाला यामध्ये मदत करू शकतो:\n"
        "• VIP योजना आणि कंटेंट — मला किंमत विचारा किंवा गटात काय आहे\n"
        "• मोफत कंटेंट आणि पूर्वावलोकने — अधिकृत चॅनेल आणि मोफत प्रोफाइल\n"
        "• OnlyFans, Privacy, X आणि Bluesky — अधिकृत लिंक्स\n"
        "• टॅटू (Tauroo) — कोट फक्त स्टुडिओ WhatsApp (31) 99126-6270 द्वारे\n"
        "• छायाचित्रण (Dionisio Fotografia) — शूट, वाढदिवस आणि लग्ने\n"
        "• मसाज (Los Hombres) — बॉट @LosHombresIA_bot किंवा WhatsApp (31) 98324-4713\n"
        "• Jonathan सोबत रेकॉर्डिंग, अभ्यासक्रम आणि भागीदारी — अधिकृत वेबसाइटद्वारे\n"
        "• सबस्क्रिप्शन समर्थन (पैसे दिले पण प्रवेश नाही, प्रवेश, परतावा) — @Jontattomasso_bot\n"
        "अधिकृत वेबसाइट: https://jontattomasso.com/"
    ),
    "handoff_generic": "ते अधिकृत चॅनेल हाताळते: {target}. मी तुम्हाला आणखी कशात मदत करू शकतो?",
    "handoff_support": (
        "ते तुमच्या सबस्क्रिप्शनसाठी समर्थन आहे — अधिकृत बॉट ते हाताळतो: "
        "{label}: {url}. तिथे, \"Já sou assinante\" बटण वापरा आणि, असल्यास, पेमेंट पावती पाठवा. "
        "मी तुम्हाला आणखी कशात मदत करू शकतो?"
    ),
    "handoff_hours_note": " टीम उघडण्याच्या वेळेत WhatsApp वर उत्तर देते: सोम–शुक्र, सकाळी ९–संध्याकाळी ७; शनि, सकाळी ९–दुपारी ३.",
    "faq_18_lh": (
        "Los Hombres च्या सेवा फक्त प्रौढांसाठी (१८+) आहेत. "
        "जर तुमचे वय १८ वर्षांपेक्षा कमी असेल, तर मी येथे तुम्हाला मदत करू शकत नाही."
    ),
    "faq_18_jtm": (
        "Jontattomasso चा कंटेंट आणि सबस्क्रिप्शन फक्त प्रौढांसाठी (१८+) आहेत. "
        "जर तुमचे वय १८ वर्षांपेक्षा कमी असेल, तर मी येथे तुम्हाला मदत करू शकत नाही."
    ),
    "faq_limite_lh": (
        "Los Hombres हा एक मसाज स्टुडिओ आहे: आम्ही कॅटलॉगमधील तंत्रांसह काम करतो, "
        "प्रत्येक सत्रापूर्वी मान्य केलेल्या स्पर्श क्षेत्रे आणि मर्यादांसह. ही एस्कॉर्ट सेवा नाही आणि यात लैंगिक संबंध समाविष्ट नाहीत. "
        "तंत्रे पाहण्यासाठी, अधिकृत यादी आहे https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "वैयक्तिक भेटी Jontattomasso जे ऑफर करतो त्याचा भाग नाहीत. त्याचा कंटेंट ऑनलाइन आहे "
        "(Telegram वर VIP, OnlyFans आणि Privacy). वैयक्तिक सेवा त्याच्या ब्रँडच्या आहेत — "
        "टॅटू (Tauroo Tattoo), छायाचित्रण (Dionisio Fotografia) आणि मसाज (Los Hombres) — "
        "प्रत्येक त्याच्या अधिकृत चॅनेलद्वारे."
    ),
    "faq_emergencia_jtm": "तुम्ही यातून जात आहात याबद्दल मला खेद आहे. जर लक्षणे तीव्र असतील किंवा कायम राहिली, तर आताच वैद्यकीय मदत घ्या किंवा आपत्कालीन कक्षात जा (SAMU: 192) — येथे उत्तराची वाट पाहू नका. तुम्हाला टीमशी संपर्क साधायचा असल्यास, अधिकृत चॅनेल आहे {label}: {url}. मी तुमचा संदेश आधीच टीमकडे नोंदवला आहे.",
    "faq_emergencia_lh": (
        "तुम्ही यातून जात आहात याबद्दल मला खेद आहे. जर लक्षणे तीव्र असतील किंवा "
        "कायम राहिली, तर आताच वैद्यकीय मदत घ्या किंवा आपत्कालीन कक्षात जा (SAMU: 192) — "
        "येथे उत्तराची वाट पाहू नका. स्टुडिओला देखील कळवा "
        "{label}: {url} द्वारे जेणेकरून ते तुमच्या केसचा पाठपुरावा करू शकतील. "
        "मी तुमचा संदेश आधीच टीमकडे नोंदवला आहे."
    ),
    "faq_golpe_lh": (
        "अहवाल दिल्याबद्दल धन्यवाद — हा एक घोटाळा आहे: एकमेव अधिकृत चॅनेल आहेत "
        "अधिकृत वेबसाइट https://www.loshombres.com.br/ आणि स्टुडिओ WhatsApp ({url}). त्यांच्या बाहेर कधीही काहीही पैसे देऊ नका. शक्य असल्यास, मला येथे बनावट "
        "प्रोफाइलचा @ किंवा लिंक पाठवा. मी तुमचा अहवाल टीमकडे नोंदवला आहे."
    ),
    "faq_golpe_jtm": (
        "अहवाल दिल्याबद्दल धन्यवाद — हा एक घोटाळा आहे: एकमेव अधिकृत चॅनेल आहेत "
        "अधिकृत वेबसाइट https://jontattomasso.com/ आणि विक्री बॉट @Jontattomasso_bot. त्यांच्या बाहेर कधीही काहीही पैसे देऊ नका. शक्य असल्यास, मला येथे बनावट "
        "प्रोफाइलचा @ किंवा लिंक पाठवा. मी तुमचा अहवाल टीमकडे नोंदवला आहे."
    ),
    "faq_vazamento_jtm": (
        "अहवाल दिल्याबद्दल धन्यवाद. VIP कंटेंट फक्त सदस्यांसाठी आहे आणि शेअर करणे "
        "प्रतिबंधित आहे — गळती करणाऱ्यांना काढून टाकले जाते. कृपया मला लिंक किंवा @ पाठवा जिथे तुम्ही ते पाहिले. "
        "मी अहवाल टीमकडे नोंदवला आहे."
    ),
    "faq_sinal_lh": (
        "बुक करण्यासाठी, स्टुडिओ Pix द्वारे R$ 30,00 पासून सुरू होणारी ठेव मागतो — उर्वरित "
        "त्याच दिवशी, स्टुडिओमध्ये दिले जाते. अधिकृत Pix की फक्त बुकिंग प्रवाहाच्या आत दिसते "
        "(येथे कधीही नाही). तुमचे बुकिंग पूर्ण करण्यासाठी, संपर्क साधा "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "VIP योजना आहेत: {plans} (BRL मध्ये देखील: {alt}). "
        "सबस्क्राइब करण्यासाठी, अधिकृत विक्री बॉट {bot} वापरा — पेमेंट आणि गट प्रवेश तिथे होतो."
    ),
    "faq_vip_jtm": (
        "VIP हा Jonathan चा विशेष Telegram गट आहे, त्याच्या संपूर्ण व्हिडिओ आणि फोटोसह "
        "— जो कंटेंट मोफत प्रोफाइलवर जात नाही. "
        "योजना: {plans}. सबस्क्राइब करण्यासाठी, विक्री बॉट {bot} द्वारे."
    ),
    "faq_horarios_lh": (
        "आमच्या उघडण्याच्या वेळा आहेत: सोमवार ते शुक्रवार, सकाळी ९ ते संध्याकाळी ७; शनिवार, सकाळी ९ ते दुपारी ३. "
        "आम्ही रविवारी बंद असतो. सेवा फक्त अपॉइंटमेंटद्वारे आहे — तुमची वेळ निवडा "
        "बुकिंग प्रणालीमध्ये: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "अधिकृत कॅटलॉगमधील काही किंमती: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "सर्व तंत्रांसह संपूर्ण यादी https://www.loshombres.com.br/tabela.html वर आहे"
    ),
    "faq_identidade_lh": (
        "मी Los Hombres चा व्हर्च्युअल असिस्टंट आहे — एक बॉट जो स्टुडिओच्या "
        "अधिकृत माहितीसह २४ तास उत्तर देतो. मी Jonathan नाही. टीमशी बोलण्यासाठी, "
        "{label}: {url} वापरा (उघडण्याच्या वेळा: "
        "सोम–शुक्र सकाळी ९–संध्याकाळी ७, शनि सकाळी ९–दुपारी ३)."
    ),
    "faq_identidade_jtm": (
        "मी Jontattomasso ब्रँडचा व्हर्च्युअल असिस्टंट आहे — एक बॉट जो २४ तास उत्तर देतो. "
        "मी Jonathan नाही आणि तो येथे वैयक्तिकरित्या उत्तर देत नाही. सबस्क्रिप्शन आणि "
        "VIP प्रवेश विक्री बॉट {bot} द्वारे आहे; अधिकृत वेबसाइट https://jontattomasso.com/ आहे."
    ),
    "media_lh_photo": (
        "मला तुमची फाइल मिळाली आहे. जर ती ठेव/पेमेंट पावती असेल, कृपया ती देखील पाठवा "
        "{label}: {url} द्वारे — तिथे स्टुडिओ ती निश्चित करतो. "
        "जर ती दुसरे काही असेल, मला मजकुरात सांगा तुम्हाला काय हवे आहे."
    ),
    "media_lh_audio": (
        "मला तुमचा ऑडिओ मिळाला आहे, पण मी येथे अजून ऑडिओ ऐकू शकत नाही. "
        "तुम्ही ते टाइप करू शकता का? जर तातडीचे असेल, स्टुडिओ WhatsApp आहे {url}."
    ),
    "media_lh_video": (
        "मला तुमचा व्हिडिओ मिळाला आहे, पण मी येथे व्हिडिओ पाहू शकत नाही. मला "
        "मजकुरात सांगा तुम्हाला काय हवे आहे — किंवा WhatsApp वर स्टुडिओशी संपर्क साधा: {url}."
    ),
    "media_lh_sticker": "मिळाले! मला मजकुरात सांगा मी कशी मदत करू शकतो: तंत्रे, किंमती, स्थाने किंवा बुकिंग.",
    "media_lh_generic": "मला तुमचा संदेश मिळाला आहे. मला मजकुरात सांगा मी कशी मदत करू शकतो.",
    "media_jtm_photo": (
        "मला तुमची प्रतिमा मिळाली आहे. जर ती पेमेंट किंवा प्रवेश त्रुटीचा स्क्रीनशॉट असेल, "
        "कृपया मजकुरात वर्णन करा काय झाले. सबस्क्रिप्शन समर्थन अधिकृत बॉटवर आहे "
        "{bot} — तिथे, \"Já sou assinante\" बटण वापरा."
    ),
    "media_jtm_audio": (
        "मला तुमचा ऑडिओ मिळाला आहे, पण मी येथे अजून ऑडिओ ऐकू शकत नाही. "
        "तुम्ही टाइप करू शकता का तुम्हाला काय हवे आहे?"
    ),
    "media_jtm_video": (
        "मला तुमचा व्हिडिओ मिळाला आहे, पण मी येथे व्हिडिओ पाहू किंवा पाठवू शकत नाही. "
        "Jonathan चा अधिकृत कंटेंट VIP, OnlyFans आणि Privacy वर आहे — "
        "वेबसाइट https://jontattomasso.com/ वर लिंक्स आहेत."
    ),
    "media_jtm_sticker": "मिळाले! मला मजकुरात सांगा मी कशी मदत करू शकतो: VIP, मोफत कंटेंट, टॅटू किंवा इतर प्रकल्प.",
    "media_jtm_generic": "मला तुमचा संदेश मिळाला आहे. मला मजकुरात सांगा मी कशी मदत करू शकतो.",
    "ai_fallback_lh": "नमस्कार! मी तुमची कशी मदत करू शकतो? एखादा पर्याय निवडा किंवा तुम्ही काय शोधत आहात ते मला सांगा.",
    "ai_fallback_jtm": "नमस्कार! मी तुमची कशी मदत करू शकतो? एखादा पर्याय निवडा किंवा तुम्ही काय शोधत आहात ते मला सांगा.",
    "empty_text": "कृपया तुमचा प्रश्न मजकुरात पाठवा आणि मी तुम्हाला मदत करेन.",
    "smalltalk_thanks": "तुमचं स्वागत आहे! आणखी काही हवं असल्यास इथेच संदेश पाठवा. 😊",
    "smalltalk_bye": "पुन्हा भेटू! गरज असेल तेव्हा इथेच संदेश पाठवा. 👋",
    "agenda_header": "{unit} साठी, अजेंडाशी सर्वोत्तम जुळणाऱ्या तारखा आहेत (फक्त सूचना — स्टुडिओ निश्चित करतो):",
    "agenda_line": "{marker} {date} — {units} चा दिवस ({note})",
    "agenda_note_none": "सामायिक अजेंडामध्ये कोणतीही अपॉइंटमेंट नोंदवलेली नाही",
    "agenda_note_busy": "अजेंडामध्ये आधीच आहे: {titles}",
    "agenda_no_units": "कोणतीही सेवा परिभाषित नाही",
    "agenda_close": "\nवेळ लॉक करण्यासाठी, अधिकृत बुकिंग प्रणाली वापरा: https://www.loshombres.com.br/agendar — किंवा {label}: {url}",
}

_TE: dict[str, str] = {
    "lang_chosen": "✅ పర్ఫెక్ట్! ఇక నుండి నేను మీకు {name}లో సహాయం చేస్తాను. భాషను మార్చడానికి, /idioma పంపితే చాలు.",
    "faq_parcerias_jtm": "ప్రచార భాగస్వామ్యాలను JG Multisserviços నిర్వహిస్తుంది — దీనికి రెండు వేర్వేరు విభాగాలు ఉన్నాయి:\n\n📣 నన్ను నియమించండి — మీ బ్రాండ్ లేదా కంపెనీ Jonathan ను ప్రమోటర్‌గా నియమిస్తుంది. ప్రొఫైళ్లు, ఫార్మాట్‌లు మరియు రీచ్‌తో షోకేస్: https://jontattomasso.com/parcerias/me-contrate/ · ధరలు అభ్యర్థనపై · మార్పిడి అంగీకరించబడుతుంది · ప్రతిపాదనలు: agenciajontattomasso@gmail.com\n\n📝 మీ ఛానెల్‌ను నమోదు చేయండి — మీకు ఛానెల్ లేదా ప్రొఫైల్ ఉంది, అతని బ్రాండ్‌లను ప్రచారం చేయడానికి నియమించబడాలనుకుంటున్నారా? లింక్‌లు, రంగం, ప్రేక్షకులు, కొలమానాలు మరియు మీ ధరల పట్టికతో మీ ఛానెల్‌ను నమోదు చేయండి: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · బృందం సమీక్షించి సరిపోలిక ఉంటే సంప్రదిస్తుంది — నమోదు నియామకానికి లేదా గడువుకు హామీ ఇవ్వదు.\n\nసాధారణ పేజీ: https://jontattomasso.com/parcerias/\n\nమోడల్‌గా కొలాబ్‌లు మరియు రికార్డింగ్ వేరే విషయం: అది అధికారిక వెబ్‌సైట్‌లోని మోడల్ ఫారమ్ ద్వారా జరుగుతుంది.",
    "faq_parcerias_lh": "బ్రాండ్ భాగస్వామ్యాలు మరియు ప్రచారం JG Multisserviços పని, మసాజ్ సేవది కాదు. అధికారిక పేజీలో https://jontattomasso.com/parcerias/ — రెండు విభాగాలతో: Jonathan ను ప్రమోటర్‌గా నియమించడం లేదా బ్రాండ్‌లను ప్రచారం చేయడానికి మీ ఛానెల్‌ను నమోదు చేయడం. ఆ అంశానికి బాట్ @JontattomassoIA_bot. ఇక్కడ నేను Los Hombres పద్ధతులు, ధరలు మరియు బుకింగ్ మాత్రమే చూస్తాను.",
    "handoff_parcerias_jtm": "భాగస్వామ్య ధరలు, చర్చలు మరియు ముగింపును JG Multisserviços బృందం నేరుగా నిర్వహిస్తుంది — ఈ బాట్ కాదు. మీ ప్రతిపాదనను అధికారిక ఇమెయిల్ agenciajontattomasso@gmail.com కు లేదా https://jontattomasso.com/parcerias/ పేజీ ద్వారా పంపండి — మీ సంప్రదింపును బృందం వద్ద నమోదు చేశాను.",
    "faq_parc_contratar": "Jonathan మీ బ్రాండ్‌ను ప్రచారం చేయాలని కోరుకుంటున్నారా? అధికారిక షోకేస్ https://jontattomasso.com/parcerias/me-contrate/ — అక్కడ ప్రొఫైల్‌లు, ప్రచార ఫార్మాట్‌లు మరియు నెట్‌వర్క్ రీచ్ (3,882,023 ఫాలోవర్లు) ఉన్నాయి. ధరలు అభ్యర్థనపై (sob consulta): JG Multisserviços బృందం agenciajontattomasso@gmail.com వద్ద నిర్వహిస్తుంది. మార్పిడి (permuta) కూడా అంగీకరించబడుతుంది. మీ ప్రతిపాదనను అక్కడికి పంపండి.",
    "faq_parc_cadastro": "Jonathan బ్రాండ్‌లను ప్రచారం చేయడానికి మీ ఛానెల్‌ను నమోదు చేయడానికి అధికారిక ఫారమ్‌ను ఉపయోగించండి: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — ఛానెల్/ప్రొఫైల్, లింక్‌లు, నిచ్, ప్రేక్షకులు మరియు మెట్రిక్‌లు, మీ ధరల పట్టిక (tabela) మరియు సంప్రదింపు. నమోదు నిష్క్రియం: బృందం సమీక్షించి సరిపోలిక ఉంటే సంప్రదిస్తుంది — నమోదు నియామకం లేదా గడువుకు హామీ ఇవ్వదు.",
    "faq_parc_permuta": "మార్పిడి (permuta) అంగీకరించబడుతుంది, అవును — అది అధికారిక షోకేస్‌లో ఉంది. కానీ ధరలు మరియు షరతులను JG Multisserviços బృందం నేరుగా నిర్వహిస్తుంది: agenciajontattomasso@gmail.com లేదా పేజీ https://jontattomasso.com/parcerias/me-contrate/. నేను ఇక్కడ ధరలు మూసివేయను.",
    "faq_parc_formatos": "ప్రచార ఫార్మాట్‌లు షోకేస్‌లో ఉన్నాయి: stories (ఒంటరి మరియు లింక్‌తో సిరీస్), Reels/TikTok/Shorts (అతని publi లేదా మీ సిద్ధమైన కంటెంట్), స్థిర పోస్ట్, కాంబోలు, సమీక్ష/అనుభవం, లైవ్/హాజరు, వినియోగ హక్కులతో UGC మరియు బయోలో లింక్. మొత్తం రీచ్: 3,882,023 ఫాలోవర్లు. వివరాలు: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Prazo garantido (హామీ గడువు) లేదు: బృందం ప్రతి ప్రతిపాదన మరియు నమోదును సమీక్షించి సరిపోలిక ఉంటే ప్రతిస్పందిస్తుంది. వేగవంతం చేయడానికి అన్నీ పూర్తిగా పంపండి (బ్రాండ్ లేదా ఛానెల్, నిచ్, సంఖ్యలు మరియు లక్ష్యం) agenciajontattomasso@gmail.com కు.",
    "faq_parc_escopo": "అది బ్రాండ్‌పై ఆధారపడి ఉంటుంది: Jontattomasso మరియు డిజిటల్ ఉత్పత్తులు అంతర్జాతీయం (alcance internacional); Tauroo (టాటూ) మరియు Dionisio (ఫోటోగ్రఫీ) BH, Betim, Contagem మరియు మెట్రో ప్రాంతానికి సేవ చేస్తాయి; Los Hombres స్థానిక/ప్రాంతీయం. బ్రెజిల్ వెలుపలి బ్రాండ్‌లు డిజిటల్ రంగాల్లో స్వాగతించబడతాయి.",
    "faq_parc_modelos": "భాగస్వామ్య నమూనాలు: చెల్లింపు, అనుబంధ (afiliado — డిజిటల్ ఉత్పత్తులు, Kiwify ద్వారా 50%), మార్పిడి (permuta), హైబ్రిడ్ మరియు రాయబారి. మీ కేసుకు ఏది వర్తిస్తుందో బృందం నిర్ణయిస్తుంది: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 మీకు కావలసిన భాష పేరును టైప్ చేయండి (ఉదా. Polski, Türkçe, 한국어, తెలుగు):",
    "lang_search_choose": "ఆ పేరుతో ఒకటి కంటే ఎక్కువ భాషలు దొరికాయి — మీ భాషను నొక్కండి:",
    "lang_search_not_found": "🤔 ఆ భాష కనబడలేదు. క్రింది జాబితాను చూడండి లేదా 🔎 వెతకండి నొక్కి వేరే పేరు ప్రయత్నించండి:",
    "lang_search_did_you_mean": "🤔 మీరు ఈ భాషల్లో ఒకదాని గురించి చెప్పాలనుకున్నారా? మీ భాషను నొక్కండి — లేదా 🔎 వెతకండి నొక్కి వేరే పేరు ప్రయత్నించండి:",
    "start_lh": (
        "నమస్కారం! Los Hombres కు స్వాగతం. నేను పద్ధతులు, ధరలు, "
        "స్థానాలు (Savassi మరియు Betim) మరియు బుకింగ్‌లో సహాయం చేయగలను. నేను ఎలా సహాయం చేయగలను?\n\n"
        "నేను ఇక్కడ 24 గంటలు అందుబాటులో ఉన్నాను. స్టూడియో బృందం తెరిచే సమయాల్లో WhatsApp లో స్పందిస్తుంది: "
        "సోమ–శుక్ర, ఉదయం 9–సాయంత్రం 7; శని, ఉదయం 9–మధ్యాహ్నం 3."
    ),
    "start_jtm": (
        "నమస్కారం! నేను Jontattomasso యొక్క వర్చువల్ అసిస్టెంట్‌ని. నేను "
        "VIP సబ్‌స్క్రిప్షన్, కంటెంట్ మరియు టాటూల గురించి ప్రశ్నలకు సమాధానం ఇవ్వగలను. నేను ఎలా సహాయం చేయగలను?\n\n"
        "నేను ఇక్కడ 24 గంటలు అందుబాటులో ఉన్నాను — కానీ నేను వ్యక్తిగతంగా స్పందించే Jonathan కాదు. సబ్‌స్క్రిప్షన్ మరియు "
        "VIP యాక్సెస్ అమ్మకాల బాట్ @Jontattomasso_bot ద్వారా జరుగుతుంది."
    ),
    "help_lh": (
        "నేను మీకు వీటిలో సహాయం చేయగలను:\n"
        "• పద్ధతులు మరియు ధరలు — అధికారిక ధరల జాబితా మరియు ప్రతి పద్ధతి లింక్‌లు\n"
        "• ఏ పద్ధతి మీకు సరిపోతుంది — https://www.loshombres.com.br/quiz.html లో క్విజ్\n"
        "• బుకింగ్ — సమయాలు మరియు స్థానాలు (Savassi మరియు Betim)\n"
        "• ప్రాధాన్యతలు/అనామ్నెసిస్ ఫారం — మీ పద్ధతి లింక్, మీ భాషలో\n"
        "• క్యాష్‌బ్యాక్ మరియు రెఫరల్‌లు — నియమాలు మరియు క్లయింట్ ఏరియా\n"
        "• స్టూడియోతో మాట్లాడండి — WhatsApp (31) 98324-4713, సోమ నుండి శుక్ర ఉదయం 9–సాయంత్రం 7 మరియు శని ఉదయం 9–మధ్యాహ్నం 3\n"
        "మీ ప్రశ్నను టెక్స్ట్‌గా పంపండి."
    ),
    "help_jtm": (
        "నేను మీకు వీటిలో సహాయం చేయగలను:\n"
        "• VIP ప్లాన్‌లు మరియు కంటెంట్ — ధరను లేదా గ్రూప్‌లో ఏముందో నన్ను అడగండి\n"
        "• ఉచిత కంటెంట్ మరియు ప్రివ్యూలు — అధికారిక ఛానెల్ మరియు ఉచిత ప్రొఫైల్‌లు\n"
        "• OnlyFans, Privacy, X మరియు Bluesky — అధికారిక లింక్‌లు\n"
        "• టాటూలు (Tauroo) — కొటేషన్‌లు స్టూడియో WhatsApp (31) 99126-6270 ద్వారా మాత్రమే\n"
        "• ఫోటోగ్రఫీ (Dionisio Fotografia) — షూట్‌లు, పుట్టినరోజులు మరియు వివాహాలు\n"
        "• మసాజ్ (Los Hombres) — బాట్ @LosHombresIA_bot లేదా WhatsApp (31) 98324-4713\n"
        "• Jonathan తో రికార్డింగ్, కోర్సు మరియు భాగస్వామ్యాలు — అధికారిక వెబ్‌సైట్ ద్వారా\n"
        "• సబ్‌స్క్రిప్షన్ మద్దతు (చెల్లించాను కానీ యాక్సెస్ లేదు, యాక్సెస్, రీఫండ్) — @Jontattomasso_bot\n"
        "అధికారిక వెబ్‌సైట్: https://jontattomasso.com/"
    ),
    "handoff_generic": "దానిని అధికారిక ఛానెల్ నిర్వహిస్తుంది: {target}. నేను మీకు మరేదైనా సహాయం చేయగలనా?",
    "handoff_support": (
        "అది మీ సబ్‌స్క్రిప్షన్ కోసం మద్దతు — అధికారిక బాట్ దానిని నిర్వహిస్తుంది: "
        "{label}: {url}. అక్కడ, \"Já sou assinante\" బటన్‌ను ఉపయోగించండి మరియు, ఉంటే, చెల్లింపు రసీదును పంపండి. "
        "నేను మీకు మరేదైనా సహాయం చేయగలనా?"
    ),
    "handoff_hours_note": " బృందం తెరిచే సమయాల్లో WhatsApp లో స్పందిస్తుంది: సోమ–శుక్ర, ఉదయం 9–సాయంత్రం 7; శని, ఉదయం 9–మధ్యాహ్నం 3.",
    "faq_18_lh": (
        "Los Hombres సేవలు వయోజనులకు మాత్రమే (18+). "
        "మీరు 18 సంవత్సరాల కంటే తక్కువ వయస్సు గలవారైతే, నేను ఇక్కడ మీకు సహాయం చేయలేను."
    ),
    "faq_18_jtm": (
        "Jontattomasso కంటెంట్ మరియు సబ్‌స్క్రిప్షన్‌లు వయోజనులకు మాత్రమే (18+). "
        "మీరు 18 సంవత్సరాల కంటే తక్కువ వయస్సు గలవారైతే, నేను ఇక్కడ మీకు సహాయం చేయలేను."
    ),
    "faq_limite_lh": (
        "Los Hombres ఒక మసాజ్ స్టూడియో: మేము కేటలాగ్‌లోని పద్ధతులతో పని చేస్తాము, "
        "ప్రతి సెషన్‌కు ముందు అంగీకరించిన స్పర్శ ప్రాంతాలు మరియు పరిమితులతో. ఇది ఎస్కార్ట్ సేవ కాదు మరియు సెక్స్ ఇందులో లేదు. "
        "పద్ధతులను చూడటానికి, అధికారిక జాబితా https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "వ్యక్తిగత సమావేశాలు Jontattomasso అందించే వాటిలో భాగం కాదు. అతని కంటెంట్ ఆన్‌లైన్‌లో ఉంది "
        "(Telegram లో VIP, OnlyFans మరియు Privacy). వ్యక్తిగత సేవలు అతని బ్రాండ్‌లవి — "
        "టాటూ (Tauroo Tattoo), ఫోటోగ్రఫీ (Dionisio Fotografia) మరియు మసాజ్ (Los Hombres) — "
        "ప్రతి ఒక్కటి దాని అధికారిక ఛానెల్ ద్వారా."
    ),
    "faq_emergencia_jtm": "మీరు దీనిని ఎదుర్కొంటున్నందుకు నేను చింతిస్తున్నాను. లక్షణాలు బలంగా ఉంటే లేదా కొనసాగితే, ఇప్పుడే వైద్య సహాయం పొందండి లేదా అత్యవసర గదికి వెళ్లండి (SAMU: 192) — ఇక్కడ సమాధానం కోసం వేచి ఉండకండి. మీరు బృందాన్ని సంప్రదించాల్సి వస్తే, అధికారిక ఛానెల్ {label}: {url}. నేను ఇప్పటికే మీ సందేశాన్ని బృందానికి నమోదు చేశాను.",
    "faq_emergencia_lh": (
        "మీరు దీనిని ఎదుర్కొంటున్నందుకు నేను చింతిస్తున్నాను. లక్షణాలు బలంగా ఉంటే లేదా "
        "కొనసాగితే, ఇప్పుడే వైద్య సహాయం పొందండి లేదా అత్యవసర గదికి వెళ్లండి (SAMU: 192) — "
        "ఇక్కడ సమాధానం కోసం వేచి ఉండకండి. స్టూడియోకు కూడా తెలియజేయండి "
        "{label}: {url} ద్వారా, తద్వారా వారు మీ కేసును అనుసరించగలరు. "
        "నేను ఇప్పటికే మీ సందేశాన్ని బృందానికి నమోదు చేశాను."
    ),
    "faq_golpe_lh": (
        "నివేదించినందుకు ధన్యవాదాలు — అది ఒక మోసం: ఏకైక అధికారిక ఛానెల్‌లు "
        "అధికారిక వెబ్‌సైట్ https://www.loshombres.com.br/ మరియు స్టూడియో WhatsApp ({url}). వాటి వెలుపల ఎప్పుడూ దేనినీ చెల్లించవద్దు. వీలైతే, నకిలీ "
        "ప్రొఫైల్ యొక్క @ లేదా లింక్‌ను ఇక్కడ నాకు పంపండి. నేను మీ నివేదికను బృందానికి నమోదు చేశాను."
    ),
    "faq_golpe_jtm": (
        "నివేదించినందుకు ధన్యవాదాలు — అది ఒక మోసం: ఏకైక అధికారిక ఛానెల్‌లు "
        "అధికారిక వెబ్‌సైట్ https://jontattomasso.com/ మరియు అమ్మకాల బాట్ @Jontattomasso_bot. వాటి వెలుపల ఎప్పుడూ దేనినీ చెల్లించవద్దు. వీలైతే, నకిలీ "
        "ప్రొఫైల్ యొక్క @ లేదా లింక్‌ను ఇక్కడ నాకు పంపండి. నేను మీ నివేదికను బృందానికి నమోదు చేశాను."
    ),
    "faq_vazamento_jtm": (
        "నివేదించినందుకు ధన్యవాదాలు. VIP కంటెంట్ సబ్‌స్క్రైబర్‌లకు మాత్రమే ప్రత్యేకం మరియు షేర్ చేయడం "
        "నిషేధించబడింది — లీక్ చేసేవారు తొలగించబడతారు. దయచేసి మీరు చూసిన లింక్ లేదా @ ను నాకు పంపండి. "
        "నేను నివేదికను బృందానికి నమోదు చేశాను."
    ),
    "faq_sinal_lh": (
        "బుక్ చేయడానికి, స్టూడియో Pix ద్వారా R$ 30,00 నుండి ప్రారంభమయ్యే డిపాజిట్‌ను అడుగుతుంది — మిగిలినది "
        "అదే రోజు, స్టూడియోలో చెల్లించబడుతుంది. అధికారిక Pix కీ బుకింగ్ ప్రవాహం లోపల మాత్రమే కనిపిస్తుంది "
        "(ఇక్కడ ఎప్పుడూ కాదు). మీ బుకింగ్‌ను పూర్తి చేయడానికి, సంప్రదించండి "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "VIP ప్లాన్‌లు: {plans} (BRL లో కూడా: {alt}). "
        "సబ్‌స్క్రైబ్ చేయడానికి, అధికారిక అమ్మకాల బాట్ {bot} ను ఉపయోగించండి — చెల్లింపు మరియు గ్రూప్ యాక్సెస్ అక్కడ జరుగుతుంది."
    ),
    "faq_vip_jtm": (
        "VIP అనేది Jonathan యొక్క ప్రత్యేక Telegram గ్రూప్, అతని పూర్తి వీడియోలు మరియు ఫోటోలతో "
        "— ఉచిత ప్రొఫైల్‌లకు వెళ్లని కంటెంట్. "
        "ప్లాన్‌లు: {plans}. సబ్‌స్క్రైబ్ చేయడానికి, అమ్మకాల బాట్ {bot} ద్వారా."
    ),
    "faq_horarios_lh": (
        "మా తెరిచే సమయాలు: సోమవారం నుండి శుక్రవారం వరకు, ఉదయం 9 నుండి సాయంత్రం 7 వరకు; శనివారం, ఉదయం 9 నుండి మధ్యాహ్నం 3 వరకు. "
        "మేము ఆదివారాల్లో మూసివేస్తాము. సేవ అపాయింట్‌మెంట్ ద్వారా మాత్రమే — మీ సమయాన్ని ఎంచుకోండి "
        "బుకింగ్ సిస్టమ్‌లో: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "అధికారిక కేటలాగ్ నుండి కొన్ని ధరలు: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "అన్ని పద్ధతులతో పూర్తి జాబితా https://www.loshombres.com.br/tabela.html లో ఉంది"
    ),
    "faq_identidade_lh": (
        "నేను Los Hombres యొక్క వర్చువల్ అసిస్టెంట్‌ని — స్టూడియో యొక్క "
        "అధికారిక సమాచారంతో 24 గంటలు స్పందించే బాట్‌ని. నేను Jonathan కాదు. బృందంతో మాట్లాడటానికి, "
        "{label}: {url} ను ఉపయోగించండి (తెరిచే సమయాలు: "
        "సోమ–శుక్ర ఉదయం 9–సాయంత్రం 7, శని ఉదయం 9–మధ్యాహ్నం 3)."
    ),
    "faq_identidade_jtm": (
        "నేను Jontattomasso బ్రాండ్ యొక్క వర్చువల్ అసిస్టెంట్‌ని — 24 గంటలు స్పందించే బాట్‌ని. "
        "నేను Jonathan కాదు మరియు అతను ఇక్కడ వ్యక్తిగతంగా స్పందించడు. సబ్‌స్క్రిప్షన్‌లు మరియు "
        "VIP యాక్సెస్ అమ్మకాల బాట్ {bot} ద్వారా; అధికారిక వెబ్‌సైట్ https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "నేను మీ ఫైల్‌ను స్వీకరించాను. అది డిపాజిట్/చెల్లింపు రసీదు అయితే, దయచేసి దానిని కూడా పంపండి "
        "{label}: {url} ద్వారా — స్టూడియో అక్కడ దానిని నిర్ధారిస్తుంది. "
        "అది వేరేదైతే, మీకు ఏమి కావాలో టెక్స్ట్‌లో చెప్పండి."
    ),
    "media_lh_audio": (
        "నేను మీ ఆడియోను స్వీకరించాను, కానీ నేను ఇక్కడ ఇంకా ఆడియో వినలేను. "
        "మీరు దానిని టైప్ చేయగలరా? అత్యవసరమైతే, స్టూడియో WhatsApp {url}."
    ),
    "media_lh_video": (
        "నేను మీ వీడియోను స్వీకరించాను, కానీ నేను ఇక్కడ వీడియోలు చూడలేను. నాకు "
        "టెక్స్ట్‌లో చెప్పండి మీకు ఏమి కావాలో — లేదా WhatsApp లో స్టూడియోను సంప్రదించండి: {url}."
    ),
    "media_lh_sticker": "అందింది! నేను ఎలా సహాయం చేయగలనో టెక్స్ట్‌లో చెప్పండి: పద్ధతులు, ధరలు, స్థానాలు లేదా బుకింగ్.",
    "media_lh_generic": "నేను మీ సందేశాన్ని స్వీకరించాను. నేను ఎలా సహాయం చేయగలనో టెక్స్ట్‌లో చెప్పండి.",
    "media_jtm_photo": (
        "నేను మీ చిత్రాన్ని స్వీకరించాను. అది చెల్లింపు లేదా యాక్సెస్ లోపం యొక్క స్క్రీన్‌షాట్ అయితే, "
        "దయచేసి ఏమి జరిగిందో టెక్స్ట్‌లో వివరించండి. సబ్‌స్క్రిప్షన్ మద్దతు అధికారిక బాట్‌లో ఉంది "
        "{bot} — అక్కడ, \"Já sou assinante\" బటన్‌ను ఉపయోగించండి."
    ),
    "media_jtm_audio": (
        "నేను మీ ఆడియోను స్వీకరించాను, కానీ నేను ఇక్కడ ఇంకా ఆడియో వినలేను. "
        "మీకు ఏమి కావాలో టైప్ చేయగలరా?"
    ),
    "media_jtm_video": (
        "నేను మీ వీడియోను స్వీకరించాను, కానీ నేను ఇక్కడ వీడియోలు చూడలేను లేదా పంపలేను. "
        "Jonathan యొక్క అధికారిక కంటెంట్ VIP, OnlyFans మరియు Privacy లో ఉంది — "
        "వెబ్‌సైట్ https://jontattomasso.com/ లో లింక్‌లు."
    ),
    "media_jtm_sticker": "అందింది! నేను ఎలా సహాయం చేయగలనో టెక్స్ట్‌లో చెప్పండి: VIP, ఉచిత కంటెంట్, టాటూలు లేదా ఇతర ప్రాజెక్ట్‌లు.",
    "media_jtm_generic": "నేను మీ సందేశాన్ని స్వీకరించాను. నేను ఎలా సహాయం చేయగలనో టెక్స్ట్‌లో చెప్పండి.",
    "ai_fallback_lh": "హలో! నేను మీకు ఎలా సహాయం చేయగలను? ఒక ఎంపికను నొక్కండి లేదా మీరు వెతుకుతున్నది నాకు చెప్పండి.",
    "ai_fallback_jtm": "హలో! నేను మీకు ఎలా సహాయం చేయగలను? ఒక ఎంపికను నొక్కండి లేదా మీరు వెతుకుతున్నది నాకు చెప్పండి.",
    "empty_text": "దయచేసి మీ ప్రశ్నను టెక్స్ట్‌గా పంపండి మరియు నేను మీకు సహాయం చేస్తాను.",
    "smalltalk_thanks": "పరవాలేదు! ఇంకేమైనా కావాలంటే ఇక్కడే సందేశం పంపండి. 😊",
    "smalltalk_bye": "మళ్లీ కలుద్దాం! అవసరమైనప్పుడు ఇక్కడే సందేశం పంపండి. 👋",
    "agenda_header": "{unit} కోసం, ఎజెండాకు ఉత్తమంగా సరిపోయే తేదీలు (సూచన మాత్రమే — స్టూడియో నిర్ధారిస్తుంది):",
    "agenda_line": "{marker} {date} — {units} రోజు ({note})",
    "agenda_note_none": "భాగస్వామ్య ఎజెండాలో అపాయింట్‌మెంట్‌లు నమోదు కాలేదు",
    "agenda_note_busy": "ఎజెండాలో ఇప్పటికే ఉంది: {titles}",
    "agenda_no_units": "నిర్వచించిన సేవ లేదు",
    "agenda_close": "\nసమయాన్ని లాక్ చేయడానికి, అధికారిక బుకింగ్ సిస్టమ్‌ను ఉపయోగించండి: https://www.loshombres.com.br/agendar — లేదా {label}: {url}",
}

_PL: dict[str, str] = {
    "lang_chosen": "✅ Doskonale! Od teraz będę Ci pomagać w języku: {name}. Aby zmienić język, po prostu wyślij /idioma.",
    "faq_parcerias_jtm": "Partnerstwa promocyjne obsługuje JG Multisserviços — i mają dwa różne kierunki:\n\n📣 ZATRUDNIJ MNIE — Twoja marka lub firma zatrudnia Jonathana jako promotora. Wizytówka z profilami, formatami i zasięgiem: https://jontattomasso.com/parcerias/me-contrate/ · Ceny na zapytanie · Barter akceptowany · Propozycje: agenciajontattomasso@gmail.com\n\n📝 ZAREJESTRUJ SWÓJ KANAŁ — masz kanał lub profil i chcesz promować jego marki? Zarejestruj kanał z linkami, niszą, publicznością, metrykami i swoim cennikiem: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Zespół analizuje i kontaktuje się przy dopasowaniu — rejestracja nie gwarantuje zatrudnienia ani terminu.\n\nStrona ogólna: https://jontattomasso.com/parcerias/\n\nWspółprace i nagrania jako model to inny temat: odbywają się przez formularz modela na oficjalnej stronie.",
    "faq_parcerias_lh": "Partnerstwa marek i promocja należą do JG Multisserviços, a nie do usługi masażu. Na oficjalnej stronie https://jontattomasso.com/parcerias/ — z dwoma kierunkami: zatrudnienie Jonathana jako promotora albo rejestracja swojego kanału do promowania marek. Botem od tego tematu jest @JontattomassoIA_bot. Tutaj zajmuję się tylko technikami, cenami i rezerwacjami Los Hombres.",
    "handoff_parcerias_jtm": "Ceny, negocjacje i finalizacja partnerstw są obsługiwane bezpośrednio przez zespół JG Multisserviços — nie przez tego bota. Wyślij propozycję na oficjalny e-mail agenciajontattomasso@gmail.com lub przez stronę https://jontattomasso.com/parcerias/ — a ja zarejestrowałem Twój kontakt w zespole.",
    "faq_parc_contratar": "Chcesz, aby Jonathan promował Twoją markę? Oficjalna witryna to https://jontattomasso.com/parcerias/me-contrate/ — znajdziesz tam profile, formaty promocji i zasięg sieci (3 882 023 obserwujących). Ceny na zapytanie (sob consulta): obsługuje zespół JG Multisserviços pod adresem agenciajontattomasso@gmail.com. Akceptowany jest też barter (permuta). Wyślij tam swoją propozycję.",
    "faq_parc_cadastro": "Aby zarejestrować swój kanał do promocji marek Jonathana, użyj oficjalnego formularza: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — kanał/profil, linki, nisza, widownia i metryki, Twoja tabela cen (tabela) i kontakt. Rejestracja jest pasywna: zespół przegląda zgłoszenia i odzywa się przy dopasowaniu — rejestracja nie gwarantuje zatrudnienia ani terminu.",
    "faq_parc_permuta": "Barter (permuta) jest akceptowany, tak — jest w oficjalnej witrynie. Ale ceny i warunki obsługuje bezpośrednio zespół JG Multisserviços: agenciajontattomasso@gmail.com lub strona https://jontattomasso.com/parcerias/me-contrate/. Nie zamykam tu cen.",
    "faq_parc_formatos": "Formaty promocji są na witrynie: stories (pojedyncze i serie z linkiem), Reels/TikTok/Shorts (jego publi lub Twój gotowy content), post stały, pakiety, recenzja/doświadczenie, live/obecność, UGC z prawami do użycia i link w bio. Łączny zasięg: 3 882 023 obserwujących. Szczegóły: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Nie ma prazo garantido (gwarantowanego terminu): zespół przegląda każdą propozycję i rejestrację i odpowiada przy dopasowaniu. Aby przyspieszyć, wyślij wszystko kompletne (marka lub kanał, nisza, liczby i cel) na agenciajontattomasso@gmail.com.",
    "faq_parc_escopo": "Zależy od marki: Jontattomasso i produkty cyfrowe są międzynarodowe (alcance internacional); Tauroo (tatuaż) i Dionisio (fotografia) obsługują BH, Betim, Contagem i region metropolitalny; Los Hombres jest lokalny/regionalny. Marki spoza Brazylii są mile widziane na frontach cyfrowych.",
    "faq_parc_modelos": "Modele partnerstwa: płatny, afiliacyjny (afiliado — produkty cyfrowe, 50% przez Kiwify), barter (permuta), hybrydowy i ambasador. Który dotyczy Ciebie, decyduje zespół: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Wpisz nazwę języka, którego szukasz (np. Polski, Türkçe, 한국어):",
    "lang_search_choose": "Znalazłem więcej niż jeden język o tej nazwie — dotknij swojego:",
    "lang_search_not_found": "🤔 Nie znalazłem tego języka. Sprawdź listę poniżej lub dotknij 🔎 Szukaj i spróbuj innej nazwy:",
    "lang_search_did_you_mean": "🤔 Czy chodziło Ci o jeden z tych języków? Dotknij swojego — albo 🔎 Szukaj, aby spróbować innej nazwy:",
    "start_lh": (
        "Cześć! Witamy w Los Hombres. Mogę pomóc w sprawie technik, cen, "
        "lokalizacji (Savassi i Betim) oraz rezerwacji. Jak mogę pomóc?\n\n"
        "Jestem tu dostępny 24 godziny na dobę. Zespół studia odpowiada na WhatsApp w godzinach otwarcia: "
        "pon–pt, 9:00–19:00; sob, 9:00–15:00."
    ),
    "start_jtm": (
        "Cześć! Jestem wirtualnym asystentem Jontattomasso. Mogę odpowiadać na pytania dotyczące "
        "subskrypcji VIP, treści i tatuaży. Jak mogę pomóc?\n\n"
        "Jestem tu dostępny 24 godziny na dobę — ale nie jestem Jonathanem odpowiadającym osobiście. Subskrypcja i "
        "dostęp do VIP odbywa się przez bota sprzedażowego @Jontattomasso_bot."
    ),
    "help_lh": (
        "Mogę Ci pomóc w:\n"
        "• Techniki i ceny — oficjalny cennik i linki do każdej techniki\n"
        "• Która technika Ci odpowiada — quiz na https://www.loshombres.com.br/quiz.html\n"
        "• Rezerwacja — godziny i lokalizacje (Savassi i Betim)\n"
        "• Formularz preferencji/wywiadu — link do Twojej techniki, w Twoim języku\n"
        "• Cashback i polecenia — zasady i Strefa Klienta\n"
        "• Rozmowa ze studiem — WhatsApp (31) 98324-4713, pon do pt 9:00–19:00 i sob 9:00–15:00\n"
        "Po prostu wyślij mi swoje pytanie tekstowo."
    ),
    "help_jtm": (
        "Mogę Ci pomóc w:\n"
        "• Plany i treści VIP — zapytaj mnie o cenę lub co jest w grupie\n"
        "• Darmowe treści i zapowiedzi — oficjalny kanał i darmowe profile\n"
        "• OnlyFans, Privacy, X i Bluesky — oficjalne linki\n"
        "• Tatuaże (Tauroo) — wycena tylko przez WhatsApp studia (31) 99126-6270\n"
        "• Fotografia (Dionisio Fotografia) — sesje, urodziny i śluby\n"
        "• Masaż (Los Hombres) — bot @LosHombresIA_bot lub WhatsApp (31) 98324-4713\n"
        "• Nagrywanie z Jonathanem, kurs i partnerstwa — przez oficjalną stronę\n"
        "• Wsparcie subskrypcji (zapłaciłem, ale nie mam dostępu, dostęp, zwroty) — @Jontattomasso_bot\n"
        "Oficjalna strona: https://jontattomasso.com/"
    ),
    "handoff_generic": "Tym zajmuje się oficjalny kanał: {target}. Czy mogę Ci pomóc w czymś jeszcze?",
    "handoff_support": (
        "To jest wsparcie dotyczące Twojej subskrypcji — zajmuje się tym oficjalny bot: "
        "{label}: {url}. Tam użyj przycisku \"Já sou assinante\" i, jeśli masz, wyślij potwierdzenie płatności. "
        "Czy mogę Ci pomóc w czymś jeszcze?"
    ),
    "handoff_hours_note": " Zespół odpowiada na WhatsApp w godzinach otwarcia: pon–pt, 9:00–19:00; sob, 9:00–15:00.",
    "faq_18_lh": (
        "Usługi Los Hombres są przeznaczone wyłącznie dla dorosłych (18+). "
        "Jeśli masz mniej niż 18 lat, nie mogę Ci tu pomóc."
    ),
    "faq_18_jtm": (
        "Treści i subskrypcje Jontattomasso są przeznaczone wyłącznie dla dorosłych (18+). "
        "Jeśli masz mniej niż 18 lat, nie mogę Ci tu pomóc."
    ),
    "faq_limite_lh": (
        "Los Hombres to studio masażu: pracujemy technikami z katalogu, "
        "z obszarami dotyku i granicami uzgodnionymi przed każdą sesją. To nie jest usługa towarzyska i nie obejmuje seksu. "
        "Aby zobaczyć techniki, oficjalna lista to https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Spotkania osobiste nie są częścią oferty Jontattomasso. Jego treści są online "
        "(VIP na Telegramie, OnlyFans i Privacy). Usługi osobiste należą do jego marek — "
        "tatuaż (Tauroo Tattoo), fotografia (Dionisio Fotografia) i masaż (Los Hombres) — "
        "każda przez swój oficjalny kanał."
    ),
    "faq_emergencia_jtm": "Przykro mi, że przez to przechodzisz. Jeśli objawy są silne lub utrzymują się, poszukaj pomocy medycznej lub udaj się na izbę przyjęć teraz (SAMU: 192) — nie czekaj na odpowiedź tutaj. Jeśli musisz skontaktować się z zespołem, oficjalny kanał to {label}: {url}. Już zarejestrowałem Twoją wiadomość w zespole.",
    "faq_emergencia_lh": (
        "Przykro mi, że przez to przechodzisz. Jeśli objawy są silne lub "
        "utrzymują się, poszukaj pomocy medycznej lub udaj się na izbę przyjęć teraz (SAMU: 192) — "
        "nie czekaj na odpowiedź tutaj. Powiadom też studio przez "
        "{label}: {url}, aby mogli śledzić Twoją sprawę. "
        "Już zarejestrowałem Twoją wiadomość w zespole."
    ),
    "faq_golpe_lh": (
        "Dziękuję za zgłoszenie — to oszustwo: jedyne oficjalne kanały to "
        "oficjalna strona https://www.loshombres.com.br/ i WhatsApp studia ({url}). Nigdy nie płać niczego poza nimi. Jeśli możesz, wyślij mi tutaj @ lub link fałszywego "
        "profilu. Zarejestrowałem Twoje zgłoszenie w zespole."
    ),
    "faq_golpe_jtm": (
        "Dziękuję za zgłoszenie — to oszustwo: jedyne oficjalne kanały to "
        "oficjalna strona https://jontattomasso.com/ i bot sprzedażowy @Jontattomasso_bot. Nigdy nie płać niczego poza nimi. Jeśli możesz, wyślij mi tutaj @ lub link fałszywego "
        "profilu. Zarejestrowałem Twoje zgłoszenie w zespole."
    ),
    "faq_vazamento_jtm": (
        "Dziękuję za zgłoszenie. Treści VIP są wyłączne dla subskrybentów, a udostępnianie "
        "jest zabronione — osoby ujawniające są usuwane. Proszę, wyślij mi link lub @, gdzie to widziałeś. "
        "Zarejestrowałem zgłoszenie w zespole."
    ),
    "faq_sinal_lh": (
        "Aby zarezerwować, studio prosi o zaliczkę od R$ 30,00 przez Pix — reszta jest "
        "płacona tego samego dnia, w studiu. Oficjalny klucz Pix pojawia się tylko wewnątrz procesu rezerwacji "
        "(nigdy tutaj). Aby dokończyć rezerwację, skontaktuj się z "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "Plany VIP to: {plans} (również w BRL: {alt}). "
        "Aby zasubskrybować, użyj oficjalnego bota sprzedażowego {bot} — płatność i dostęp do grupy odbywają się tam."
    ),
    "faq_vip_jtm": (
        "VIP to ekskluzywna grupa Jonathana na Telegramie, z jego pełnymi filmami i zdjęciami "
        "— treściami, które nie trafiają na darmowe profile. "
        "Plany: {plans}. Aby zasubskrybować, przez bota sprzedażowego {bot}."
    ),
    "faq_horarios_lh": (
        "Nasze godziny otwarcia to: od poniedziałku do piątku, od 9:00 do 19:00; w sobotę, od 9:00 do 15:00. "
        "W niedziele jesteśmy zamknięci. Usługa tylko po umówieniu — wybierz swoją godzinę "
        "w systemie rezerwacji: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Niektóre ceny z oficjalnego katalogu: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "Pełna lista, ze wszystkimi technikami, znajduje się na https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Jestem wirtualnym asystentem Los Hombres — botem, który odpowiada 24 godziny na dobę "
        "oficjalnymi informacjami studia. Nie jestem Jonathanem. Aby porozmawiać z zespołem, "
        "użyj {label}: {url} (godziny otwarcia: "
        "pon–pt 9:00–19:00, sob 9:00–15:00)."
    ),
    "faq_identidade_jtm": (
        "Jestem wirtualnym asystentem marki Jontattomasso — botem, który odpowiada 24 godziny na dobę. "
        "Nie jestem Jonathanem i on nie odpowiada tu osobiście. Subskrypcje i "
        "dostęp do VIP odbywają się przez bota sprzedażowego {bot}; oficjalna strona to https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Otrzymałem Twój plik. Jeśli jest to potwierdzenie zaliczki/płatności, wyślij je również "
        "przez {label}: {url} — tam studio je potwierdza. "
        "Jeśli to coś innego, powiedz mi tekstowo, czego potrzebujesz."
    ),
    "media_lh_audio": (
        "Otrzymałem Twoje nagranie, ale nie mogę jeszcze odsłuchiwać wiadomości głosowych tutaj. "
        "Czy możesz to napisać? Jeśli to pilne, WhatsApp studia to {url}."
    ),
    "media_lh_video": (
        "Otrzymałem Twoje wideo, ale nie mogę oglądać filmów tutaj. Powiedz mi "
        "tekstowo, czego potrzebujesz — lub skontaktuj się ze studiem na WhatsApp: {url}."
    ),
    "media_lh_sticker": "Otrzymałem! Powiedz mi tekstowo, jak mogę pomóc: techniki, ceny, lokalizacje lub rezerwacja.",
    "media_lh_generic": "Otrzymałem Twoją wiadomość. Powiedz mi tekstowo, jak mogę pomóc.",
    "media_jtm_photo": (
        "Otrzymałem Twoje zdjęcie. Jeśli jest to zrzut ekranu błędu płatności lub dostępu, "
        "opisz tekstowo, co się stało. Wsparcie subskrypcji jest u oficjalnego bota "
        "{bot} — tam użyj przycisku \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Otrzymałem Twoje nagranie, ale nie mogę jeszcze odsłuchiwać wiadomości głosowych tutaj. "
        "Czy możesz napisać, czego potrzebujesz?"
    ),
    "media_jtm_video": (
        "Otrzymałem Twoje wideo, ale nie mogę oglądać ani wysyłać filmów tutaj. "
        "Oficjalne treści Jonathana są na VIP, OnlyFans i Privacy — "
        "linki na stronie https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Otrzymałem! Powiedz mi tekstowo, jak mogę pomóc: VIP, darmowe treści, tatuaże lub inne projekty.",
    "media_jtm_generic": "Otrzymałem Twoją wiadomość. Powiedz mi tekstowo, jak mogę pomóc.",
    "ai_fallback_lh": "Cześć! Jak mogę pomóc? Dotknij jednej z opcji lub napisz, czego szukasz.",
    "ai_fallback_jtm": "Cześć! Jak mogę pomóc? Dotknij jednej z opcji lub napisz, czego szukasz.",
    "empty_text": "Wyślij mi swoje pytanie tekstowo, a Ci pomogę.",
    "smalltalk_thanks": "Nie ma za co! Jeśli będziesz czegoś jeszcze potrzebować, po prostu napisz tutaj. 😊",
    "smalltalk_bye": "Do zobaczenia! Napisz tutaj, kiedy tylko będziesz mnie potrzebować. 👋",
    "agenda_header": "Dla {unit} daty, które najlepiej pasują do grafiku, to (tylko propozycja — studio potwierdza):",
    "agenda_line": "{marker} {date} — dzień {units} ({note})",
    "agenda_note_none": "brak zarejestrowanych wizyt we wspólnym grafiku",
    "agenda_note_busy": "grafik ma już: {titles}",
    "agenda_no_units": "brak zdefiniowanej usługi",
    "agenda_close": "\nAby zablokować godzinę, użyj oficjalnego systemu rezerwacji: https://www.loshombres.com.br/agendar — lub {label}: {url}",
}

_NL: dict[str, str] = {
    "lang_chosen": "✅ Perfect! Vanaf nu help ik je in het {name}. Om de taal te wijzigen, stuur je gewoon /idioma.",
    "faq_parcerias_jtm": "Promotiepartnerschappen worden verzorgd door JG Multisserviços — met twee verschillende kanten:\n\n📣 HUUR MIJ IN — uw merk of bedrijf huurt Jonathan in als promotor. Showcase met profielen, formats en bereik: https://jontattomasso.com/parcerias/me-contrate/ · Prijzen op aanvraag · Ruil mogelijk · Voorstellen: agenciajontattomasso@gmail.com\n\n📝 REGISTREER UW KANAAL — heeft u een kanaal of profiel en wilt u zijn merken promoten? Registreer uw kanaal met links, niche, publiek, statistieken en uw tarievenlijst: https://jontattomasso.com/parcerias/cadastre-seu-canal/ · Het team beoordeelt en neemt contact op bij een match — registratie garandeert geen inhuur of termijn.\n\nAlgemene pagina: https://jontattomasso.com/parcerias/\n\nCollabs en opnames als model zijn een ander onderwerp: dat loopt via het modellenformulier op de officiële website.",
    "faq_parcerias_lh": "Merkpartnerschappen en promotie vallen onder JG Multisserviços, niet onder de massageservice. Op de officiële pagina https://jontattomasso.com/parcerias/ — met twee kanten: Jonathan inhuren als promotor of uw kanaal registreren om de merken te promoten. De bot voor dat onderwerp is @JontattomassoIA_bot. Hier behandel ik alleen technieken, prijzen en boekingen van Los Hombres.",
    "handoff_parcerias_jtm": "Tarieven, onderhandeling en afronding van partnerschappen worden rechtstreeks door het team van JG Multisserviços afgehandeld — niet door deze bot. Stuur uw voorstel naar de officiële e-mail agenciajontattomasso@gmail.com of via de pagina https://jontattomasso.com/parcerias/ — en ik heb uw contact al bij het team geregistreerd.",
    "faq_parc_contratar": "Wil je dat Jonathan jouw merk promoot? De officiële showcase is https://jontattomasso.com/parcerias/me-contrate/ — daar staan de profielen, de promotieformaten en het bereik van het netwerk (3.882.023 volgers). Tarieven op aanvraag (sob consulta): het team van JG Multisserviços regelt dat via agenciajontattomasso@gmail.com. Ruil (permuta) wordt ook geaccepteerd. Stuur je voorstel daarheen.",
    "faq_parc_cadastro": "Om je kanaal te registreren voor de promotie van Jonathans merken, gebruik je het officiële formulier: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — kanaal/profiel, links, niche, publiek en statistieken, je tarievenkaart (tabela) en contact. Registratie is passief: het team beoordeelt en neemt contact op bij een match — registreren garandeert geen opdracht of termijn.",
    "faq_parc_permuta": "Ruil (permuta) wordt geaccepteerd, ja — het staat op de officiële showcase. Maar tarieven en voorwaarden regelt het team van JG Multisserviços rechtstreeks: agenciajontattomasso@gmail.com of de pagina https://jontattomasso.com/parcerias/me-contrate/. Ik sluit hier geen tarieven af.",
    "faq_parc_formatos": "De promotieformaten staan op de showcase: stories (los en series met link), Reels/TikTok/Shorts (zijn publi of jouw kant-en-klare content), vaste post, combo's, review/ervaring, live/aanwezigheid, UGC met gebruiksrechten en link in bio. Totaal bereik: 3.882.023 volgers. Details: https://jontattomasso.com/parcerias/me-contrate/",
    "faq_parc_prazo": "Er is geen prazo garantido (gegarandeerde termijn): het team beoordeelt elk voorstel en elke registratie en reageert bij een match. Stuur alles compleet (merk of kanaal, niche, cijfers en doel) naar agenciajontattomasso@gmail.com om het te versnellen.",
    "faq_parc_escopo": "Het hangt van het merk af: Jontattomasso en digitale producten zijn internationaal (alcance internacional); Tauroo (tattoo) en Dionisio (fotografie) bedienen BH, Betim, Contagem en de metropoolregio; Los Hombres is lokaal/regionaal. Merken buiten Brazilië zijn welkom op de digitale fronten.",
    "faq_parc_modelos": "De partnerschapsmodellen: betaald, affiliate (afiliado — digitale producten, 50% via Kiwify), ruil (permuta), hybride en ambassadeur. Welk model op jou van toepassing is, bepaalt het team: agenciajontattomasso@gmail.com.",
    "lang_search_ask": "🔎 Typ de naam van de taal die je wilt (bijv. Polski, Türkçe, 한국어, Nederlands):",
    "lang_search_choose": "Ik heb meer dan één taal met die naam gevonden — tik op de jouwe:",
    "lang_search_not_found": "🤔 Ik kon die taal niet vinden. Bekijk de lijst hieronder of tik op 🔎 Zoeken en probeer een andere naam:",
    "lang_search_did_you_mean": "🤔 Bedoelde je een van deze talen? Tik op de jouwe — of op 🔎 Zoeken om een andere naam te proberen:",
    "start_lh": (
        "Hallo! Welkom bij Los Hombres. Ik kan je helpen met technieken, prijzen, "
        "locaties (Savassi en Betim) en boeken. Hoe kan ik je helpen?\n\n"
        "Ik ben hier 24 uur per dag. Het studioteam reageert via WhatsApp tijdens openingstijden: "
        "ma–vr, 9:00–19:00; za, 9:00–15:00."
    ),
    "start_jtm": (
        "Hallo! Ik ben de virtuele assistent van Jontattomasso. Ik kan vragen beantwoorden over "
        "het VIP-abonnement, content en tatoeages. Hoe kan ik je helpen?\n\n"
        "Ik ben hier 24 uur per dag — maar ik ben niet Jonathan die persoonlijk antwoordt. Abonnement en "
        "VIP-toegang verlopen via de verkoopbot @Jontattomasso_bot."
    ),
    "help_lh": (
        "Ik kan je helpen met:\n"
        "• Technieken en prijzen — de officiële prijslijst en de links van elke techniek\n"
        "• Welke techniek bij je past — de quiz op https://www.loshombres.com.br/quiz.html\n"
        "• Boeken — tijden en locaties (Savassi en Betim)\n"
        "• Voorkeuren-/anamneseformulier — de link van jouw techniek, in jouw taal\n"
        "• Cashback en verwijzingen — regels en Klantgedeelte\n"
        "• Praat met de studio — WhatsApp (31) 98324-4713, ma t/m vr 9:00–19:00 en za 9:00–15:00\n"
        "Stuur me gewoon je vraag in tekst."
    ),
    "help_jtm": (
        "Ik kan je helpen met:\n"
        "• VIP-abonnementen en content — vraag me de prijs of wat er in de groep zit\n"
        "• Gratis content en previews — officieel kanaal en gratis profielen\n"
        "• OnlyFans, Privacy, X en Bluesky — officiële links\n"
        "• Tatoeages (Tauroo) — offerte alleen via de studio-WhatsApp (31) 99126-6270\n"
        "• Fotografie (Dionisio Fotografia) — shoots, verjaardagen en bruiloften\n"
        "• Massage (Los Hombres) — bot @LosHombresIA_bot of WhatsApp (31) 98324-4713\n"
        "• Opnemen met Jonathan, cursus en samenwerkingen — via de officiële website\n"
        "• Abonnementsondersteuning (betaald maar geen toegang, toegang, terugbetaling) — @Jontattomasso_bot\n"
        "Officiële website: https://jontattomasso.com/"
    ),
    "handoff_generic": "Dat wordt afgehandeld door het officiële kanaal: {target}. Kan ik je nog ergens anders mee helpen?",
    "handoff_support": (
        "Dat is ondersteuning voor je abonnement — de officiële bot handelt dat af: "
        "{label}: {url}. Gebruik daar de knop \"Já sou assinante\" en stuur, als je die hebt, het betalingsbewijs mee. "
        "Kan ik je nog ergens anders mee helpen?"
    ),
    "handoff_hours_note": " Het team reageert via WhatsApp tijdens openingstijden: ma–vr, 9:00–19:00; za, 9:00–15:00.",
    "faq_18_lh": (
        "De diensten van Los Hombres zijn alleen voor volwassenen (18+). "
        "Als je jonger bent dan 18, kan ik je hier niet helpen."
    ),
    "faq_18_jtm": (
        "De content en abonnementen van Jontattomasso zijn alleen voor volwassenen (18+). "
        "Als je jonger bent dan 18, kan ik je hier niet helpen."
    ),
    "faq_limite_lh": (
        "Los Hombres is een massagestudio: we werken met de technieken uit de catalogus, "
        "met aanraakgebieden en grenzen die vóór elke sessie worden afgesproken. Het is geen escortservice en omvat geen seks. "
        "Om de technieken te zien, is de officiële lijst https://www.loshombres.com.br/tabela.html"
    ),
    "faq_limite_jtm": (
        "Persoonlijke ontmoetingen maken geen deel uit van wat Jontattomasso aanbiedt. Zijn content staat online "
        "(VIP op Telegram, OnlyFans en Privacy). Persoonlijke diensten zijn die van zijn merken — "
        "tatoeage (Tauroo Tattoo), fotografie (Dionisio Fotografia) en massage (Los Hombres) — "
        "elk via zijn officiële kanaal."
    ),
    "faq_emergencia_jtm": "Het spijt me dat je dit meemaakt. Als de symptomen sterk zijn of aanhouden, zoek dan nu medische hulp of ga naar de spoedeisende hulp (SAMU: 192) — wacht hier niet op een antwoord. Als je het team moet bereiken, is het officiële kanaal {label}: {url}. Ik heb je bericht al bij het team geregistreerd.",
    "faq_emergencia_lh": (
        "Het spijt me dat je dit meemaakt. Als de symptomen sterk zijn of "
        "aanhouden, zoek dan nu medische hulp of ga naar de spoedeisende hulp (SAMU: 192) — "
        "wacht hier niet op een antwoord. Informeer de studio ook via "
        "{label}: {url} zodat zij je geval kunnen volgen. "
        "Ik heb je bericht al bij het team geregistreerd."
    ),
    "faq_golpe_lh": (
        "Bedankt voor de melding — dat is oplichting: de enige officiële kanalen zijn "
        "de officiële website https://www.loshombres.com.br/ en de studio-WhatsApp ({url}). Betaal nooit iets buiten deze kanalen. Stuur me hier, als je kunt, de @ of de link van het nep-"
        "profiel. Ik heb je melding bij het team geregistreerd."
    ),
    "faq_golpe_jtm": (
        "Bedankt voor de melding — dat is oplichting: de enige officiële kanalen zijn "
        "de officiële website https://jontattomasso.com/ en de verkoopbot @Jontattomasso_bot. Betaal nooit iets buiten deze kanalen. Stuur me hier, als je kunt, de @ of de link van het nep-"
        "profiel. Ik heb je melding bij het team geregistreerd."
    ),
    "faq_vazamento_jtm": (
        "Bedankt voor de melding. VIP-content is exclusief voor abonnees en delen "
        "is verboden — wie lekt, wordt verwijderd. Stuur me alsjeblieft de link of de @ waar je het hebt gezien. "
        "Ik heb de melding bij het team geregistreerd."
    ),
    "faq_sinal_lh": (
        "Om te boeken vraagt de studio een aanbetaling vanaf R$ 30,00 via Pix — de rest wordt "
        "op de dag zelf, in de studio, betaald. De officiële Pix-sleutel verschijnt alleen binnen de boekingsstroom "
        "(nooit hier). Om je boeking te voltooien, neem contact op met "
        "{label}: {url}"
    ),
    "faq_preco_jtm": (
        "De VIP-abonnementen zijn: {plans} (ook in BRL: {alt}). "
        "Gebruik om je te abonneren de officiële verkoopbot {bot} — betaling en groepstoegang vinden daar plaats."
    ),
    "faq_vip_jtm": (
        "De VIP is de exclusieve Telegramgroep van Jonathan, met zijn volledige video's en foto's "
        "— de content die niet op de gratis profielen komt. "
        "Abonnementen: {plans}. Abonneer je via de verkoopbot {bot}."
    ),
    "faq_horarios_lh": (
        "Onze openingstijden zijn: maandag tot en met vrijdag, 9:00 tot 19:00; zaterdag, 9:00 tot 15:00. "
        "Op zondag zijn we gesloten. Service alleen op afspraak — kies je tijd "
        "in het boekingssysteem: https://www.loshombres.com.br/agendar"
    ),
    "faq_precos_lh": (
        "Enkele prijzen uit de officiële catalogus: Relaxante Tradicional R$ 250 · Relaxante Sensual "
        "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
        "De volledige lijst, met alle technieken, staat op https://www.loshombres.com.br/tabela.html"
    ),
    "faq_identidade_lh": (
        "Ik ben de virtuele assistent van Los Hombres — een bot die 24 uur per dag antwoordt met de "
        "officiële informatie van de studio. Ik ben Jonathan niet. Om met het team te praten, "
        "gebruik je {label}: {url} (openingstijden: "
        "ma–vr 9:00–19:00, za 9:00–15:00)."
    ),
    "faq_identidade_jtm": (
        "Ik ben de virtuele assistent van het merk Jontattomasso — een bot die 24 uur per dag antwoordt. "
        "Ik ben Jonathan niet en hij antwoordt hier niet persoonlijk. Abonnementen en "
        "VIP-toegang verlopen via de verkoopbot {bot}; de officiële website is https://jontattomasso.com/."
    ),
    "media_lh_photo": (
        "Ik heb je bestand ontvangen. Als het het bewijs van aanbetaling/betaling is, stuur het dan ook "
        "via {label}: {url} — daar bevestigt de studio het. "
        "Als het iets anders is, vertel me dan in tekst wat je nodig hebt."
    ),
    "media_lh_audio": (
        "Ik heb je audio ontvangen, maar ik kan hier nog geen spraakberichten beluisteren. "
        "Kun je het typen? Als het dringend is, is de studio-WhatsApp {url}."
    ),
    "media_lh_video": (
        "Ik heb je video ontvangen, maar ik kan hier geen video's bekijken. Vertel me "
        "in tekst wat je nodig hebt — of neem contact op met de studio via WhatsApp: {url}."
    ),
    "media_lh_sticker": "Ontvangen! Vertel me in tekst hoe ik kan helpen: technieken, prijzen, locaties of boeken.",
    "media_lh_generic": "Ik heb je bericht ontvangen. Vertel me in tekst hoe ik kan helpen.",
    "media_jtm_photo": (
        "Ik heb je afbeelding ontvangen. Als het een screenshot is van een betalings- of toegangs­fout, "
        "beschrijf dan in tekst wat er is gebeurd. Abonnementsondersteuning is bij de officiële bot "
        "{bot} — gebruik daar de knop \"Já sou assinante\"."
    ),
    "media_jtm_audio": (
        "Ik heb je audio ontvangen, maar ik kan hier nog geen spraakberichten beluisteren. "
        "Kun je typen wat je nodig hebt?"
    ),
    "media_jtm_video": (
        "Ik heb je video ontvangen, maar ik kan hier geen video's bekijken of verzenden. "
        "De officiële content van Jonathan staat op de VIP, OnlyFans en Privacy — "
        "links op de website https://jontattomasso.com/."
    ),
    "media_jtm_sticker": "Ontvangen! Vertel me in tekst hoe ik kan helpen: VIP, gratis content, tatoeages of andere projecten.",
    "media_jtm_generic": "Ik heb je bericht ontvangen. Vertel me in tekst hoe ik kan helpen.",
    "ai_fallback_lh": "Hoi! Hoe kan ik je helpen? Tik op een optie of vertel me waar je naar zoekt.",
    "ai_fallback_jtm": "Hoi! Hoe kan ik je helpen? Tik op een optie of vertel me waar je naar zoekt.",
    "empty_text": "Stuur me je vraag in tekst en ik help je.",
    "smalltalk_thanks": "Graag gedaan! Als je nog iets nodig hebt, stuur me hier gewoon een bericht. 😊",
    "smalltalk_bye": "Tot snel! Stuur me hier een bericht wanneer je me nodig hebt. 👋",
    "agenda_header": "Voor {unit} zijn de datums die het beste bij de agenda passen (alleen een suggestie — de studio bevestigt):",
    "agenda_line": "{marker} {date} — dag van {units} ({note})",
    "agenda_note_none": "geen afspraken geregistreerd in de gedeelde agenda",
    "agenda_note_busy": "de agenda heeft al: {titles}",
    "agenda_no_units": "geen dienst gedefinieerd",
    "agenda_close": "\nGebruik om de tijd vast te leggen het officiële boekingssysteem: https://www.loshombres.com.br/agendar — of {label}: {url}",
}

# ---------------------------------------------------------------------------
# Registro e acesso
# ---------------------------------------------------------------------------

TEXTS: dict[str, dict[str, str]] = {
    "pt-BR": _PT, "en": _EN, "es": _ES, "fil": _FIL, "th": _TH, "de": _DE,
    "fr": _FR, "hi": _HI, "zh-CN": _ZH, "ar": _AR, "ms": _MS, "zu": _ZU,
    "ru": _RU, "ja": _JA, "id": _ID, "ko": _KO, "bn": _BN, "ur": _UR,
    "it": _IT, "vi": _VI, "tr": _TR, "pa": _PA, "ta": _TA, "fa": _FA,
    "sw": _SW, "mr": _MR, "te": _TE, "ha": _HA, "pl": _PL, "nl": _NL,
}

assert set(TEXTS) == set(LANGUAGE_CODES), "TEXTS precisa cobrir os 30 idiomas"


def t(key: str, language: str = "pt-BR", **fmt) -> str:
    """Texto do template `key` no idioma pedido.

    Fallback: idioma pedido → inglês → pt-BR → a própria chave.
    Placeholders ausentes em `fmt` são mantidos literais (nunca quebra).
    """
    lang = language if language in TEXTS else DEFAULT_LANG
    text = TEXTS.get(lang, {}).get(key)
    if text is None and lang != FALLBACK_LANG:
        text = TEXTS[FALLBACK_LANG].get(key)
    if text is None:
        text = TEXTS[DEFAULT_LANG].get(key, key)
    if fmt:
        try:
            return text.format(**fmt)
        except (KeyError, IndexError, ValueError):
            return text
    return text


def has_template(key: str, language: str) -> bool:
    """True se o template existe no idioma (sem contar o fallback)."""
    return key in TEXTS.get(language, {})
