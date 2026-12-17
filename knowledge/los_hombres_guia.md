# Guia de implementação — chat WordPress Los Hombres

## Entrega
Importar LOS-HOMBRES-BASE-CHAT.md como conhecimento. Usar LOS-HOMBRES-LINKS.json como cadastro de destinos. O arquivo de links contém estados de verificação. As mensagens abaixo são modelos para o atendimento, sem envio automático.

## Organização
O plugin pode começar com respostas prontas por intenção e consultar a base quando a pergunta exigir detalhes. Usar busca por nome, sinônimos e idioma. Nunca gerar endereços de ficha privada. Separar site institucional, tabela, teste, agendador e formulário de preferências.

## Links personalizados
O site institucional apresenta as técnicas. O agendador /agendar é o fluxo de horários. O formulário em los-hombres-v5-previa recebe /m/{identificador}?lang={idioma} para pré-selecionar uma técnica. Os identificadores devem vir do catálogo real. A rota rejeita identificadores indisponíveis. Não converter automaticamente o nome em identificador.
A consulta pública documentada no código é GET https://los-hombres-v5-previa.dionisio872.chatgpt.site/api/public/catalog . Ela retorna massagens, extras, perguntas e configurações públicas. GET /api/public/help retorna dicas públicas ativas. Validar acesso, política de acesso entre domínios e formato antes de integrar. Os dados públicos podem mudar. Não consultar endpoints de administração, fichas ou contas pelo chat. Se falhar, usar os links gerais e informar que a disponibilidade não foi consultada.
O código usa identificador de cadastro, identificador direto e identificadores antigos para reconhecer uma técnica. Preferir o link copiado no painel quando disponível. Se houver nomes iguais, perguntar a variante ou encaminhar ao estúdio. A lista histórica não comprova disponibilidade atual.
Idiomas aceitos no formulário são pt, en, es, fr, it, de e zh. O parâmetro lang seleciona o idioma. Em links já existentes, preservar os demais parâmetros e o fragmento. Nunca acrescentar dados pessoais à URL pública. Links de indicação e fichas são gerados individualmente dentro da conta e não devem ser reutilizados.

## Regras de resposta
Priorizar uma resposta curta e oferecer um botão contextual. Tabela para preços, teste para indecisão, agendador para horário e formulário para preferências. Não tratar o envio do formulário como confirmação. Se a pessoa já escolheu a técnica, oferecer o formulário individual correspondente. Se faltarem dados, abrir o formulário geral e orientar a escolha.
Para dúvidas sobre carteira, a regra documentada é estimativa de 10% e crédito após confirmação pelo estúdio. O resgate exige atendimento posterior no estúdio, sem promoção ou desconto, e subtotal de pelo menos duas vezes o saldo utilizado. Validade prevista de 30 dias, conforme carteira. Não usar essas regras para prometer aprovação. A indicação documentada prevê R$ 50 ao indicador após confirmação e R$ 100 de voucher ao indicado, conforme elegibilidade. A geração é feita na Área do Cliente. Não inventar códigos ou links.
Na recuperação de acesso, orientar a opção do formulário e o WhatsApp oficial. Não recolher senha ou dados de saúde no chat. Para confirmação, remarcação, cancelamento ou exceções, encaminhar ao estúdio. Não afirmar alteração ou pagamento sem confirmação real.

## Idiomas
Português brasileiro
Tabela — Confira as técnicas e os valores na tabela oficial.
Agendar — Escolha a unidade, a técnica e um horário no agendador.
Teste — Faça o teste para descobrir quais técnicas combinam com suas preferências.
Ficha — Preencha suas preferências e limites para personalizar o atendimento.
English
Table — See the official list of treatments and prices.
Booking — Choose your location, massage and an available time in the booking tool.
Quiz — Take the quiz to find a massage that suits your preferences.
Form — Share your preferences and boundaries to personalize your session.
Español
Tabla — Consulta las técnicas y los precios en la tabla oficial.
Reserva — Elige la sede, la técnica y un horario disponible en el sistema de reservas.
Prueba — Haz la prueba para encontrar una técnica acorde con tus preferencias.
Ficha — Completa tus preferencias y límites para personalizar la sesión.
Français
Tarifs — Consultez les techniques et les tarifs officiels.
Réservation — Choisissez le lieu, le massage et un créneau disponible dans le module de réservation.
Test — Faites le test pour trouver un massage adapté à vos préférences.
Fiche — Indiquez vos préférences et vos limites pour personnaliser la séance.
Italiano
Prezzi — Consulta le tecniche e i prezzi ufficiali.
Prenotazione — Scegli la sede, il massaggio e un orario disponibile nel sistema di prenotazione.
Test — Fai il test per trovare il massaggio più adatto alle tue preferenze.
Scheda — Indica le tue preferenze e i tuoi limiti per personalizzare la seduta.
Deutsch
Preise — Hier finden Sie die Techniken und offiziellen Preise.
Buchung — Wählen Sie im Buchungssystem den Standort, die Massage und einen freien Termin.
Test — Finden Sie mit dem Test eine Massage, die zu Ihren Vorlieben passt.
Fragebogen — Geben Sie Ihre Wünsche und Grenzen an, um die Sitzung zu personalisieren.
中文
价格 — 请查看官方项目和价格表。
预约 — 请在预约系统中选择地点、按摩项目和可用时间。
测试 — 通过测试寻找符合您偏好的按摩项目。
表单 — 请填写您的偏好和界限，以便个性化安排本次服务。

## Conferência antes de ativar
Abrir os destinos em celular e computador. Conferir cada técnica e idioma. Conferir preços e tempos na tabela e no formulário. Testar links vencidos, indisponibilidade, encaminhamento ao WhatsApp e ausência de credenciais nos registros do chat. Testar que o chat não confirma agendamentos sozinho. A implementação e publicação no WordPress ficam pendentes do responsável pelo plugin.
