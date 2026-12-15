"""Obsidian: the investment-project page (/en/projects/obsidian/, /ru/projects/obsidian/).

The page is linked from the site footer only: left out of the sitemap and marked noindex,
so search engines don't list it. It is also NOT listed in robots.txt,
because robots.txt is public and would give the address away.

Texts live here in both languages (long copy, so not in the .po files). To publish the
page later: add a menu link and 'cars:obsidian' to cars/sitemaps.py, and drop noindex
in views.obsidian_page.
"""
from pathlib import Path

from django.templatetags.static import static

EMAIL = 'volokitin.vitaliy@icloud.com'
FOUNDER = {'en': 'Vitalii Volokitin', 'ru': 'Виталий Волокитин'}

SOURCES = [
    ('MarketsandMarkets — Smart textiles', 'https://www.marketsandmarkets.com/PressReleases/smart-textiles.asp'),
    ('MarketsandMarkets — Protective clothing', 'https://www.marketsandmarkets.com/Market-Reports/protective-clothing-market-1278.html'),
    ('Roots Analysis — Wearable medical devices', 'https://www.rootsanalysis.com/reports/wearable-medical-devices-market.html'),
    ('Fortune Business Insights — Wearable medical devices', 'https://www.fortunebusinessinsights.com/wearable-medical-devices-market-101070'),
    ('NASA OIG — Spacesuit development (IG-21-025)', 'https://oig.nasa.gov/docs/IG-21-025.pdf'),
    ('NASA — xEVAS spacesuit contract', 'https://www.nasa.gov/news-release/nasa-taps-axiom-space-for-first-artemis-moonwalking-spacesuits/'),
    ('National Academies — EMU: 29.6 kPa, 118 kg', 'https://www.nap.edu/read/5826/chapter/6'),
    ('MIT — Mechanical counter-pressure research', 'https://dspace.mit.edu/handle/1721.1/90602'),
]

# status keys: 'now' (on the market), 'mid' (works / early products), 'far' (research)
CONTENT = {
    'en': {
        'title': 'Obsidian — adaptive tech apparel',
        'description': 'Obsidian: from a smart suit for extreme work on Earth to a spacesuit you wear like skin. Investment project.',
        'eyebrow': 'Investment project',
        'tagline': ('Humanity’s second skin.', 'From Earth to Mars.'),
        'mission': ('Today: a smart suit for extreme work on Earth.', 'Next: everyday smart clothing for a multiplanetary species.', 'The goal: replace the spacesuit with a second skin.'),
        'chips': ['Health monitoring', 'Active heating & cooling', 'Adaptive one-size fit',
                  'Impact protection', 'Satellite link + AI'],
        'invest': {
            'cta': 'Invest',
            'eyebrow': 'Invest',
            'title': 'Join the mission.',
            'sub': 'Leave a contact. Vitalii replies personally.',
            'name': 'Name', 'method': 'How to reach you', 'contact': 'Contact',
            'ticket': 'Ticket', 'optional': 'optional', 'message': 'Comment',
            'submit': 'Send',
            'placeholders': {'telegram': '@username', 'whatsapp': '+1 555 123 4567', 'email': 'you@company.com',
                             'phone': '+1 555 123 4567', 'signal': '+1 555 123 4567', 'linkedin': 'linkedin.com/in/…'},
            'methods': [('telegram', 'Telegram'), ('whatsapp', 'WhatsApp'), ('email', 'Email'),
                        ('phone', 'Phone'), ('signal', 'Signal'), ('linkedin', 'LinkedIn')],
            'tickets': [('u50', '< $50K'), ('50_250', '$50–250K'), ('250_1m', '$250K–1M'), ('1m', '$1M+'),
                        ('partner', 'Partnership')],
            'sent_title': 'Got it.',
            'sent_text': 'Vitalii will get in touch with you shortly.',
            'direct': 'Prefer email? Write directly:',
            'privacy': 'Your contact is used only to reply to you.',
            'err_required': 'Required.',
            'err_contact': 'This doesn’t look like a valid contact for the chosen method.',
            'err_rate': 'Too many requests. Try again in an hour or write by email.',
        },
        'cta_contact': 'Contact the founder',
        'cta_more': 'See the project',
        'trailer': {
            'eyebrow': 'The film',
            'title': 'Sometimes a rescue is simply warmth.',
            'play': 'Watch',
            'close': 'Close',
        },
        'story_eyebrow': 'Mars · 2041 · Sol 214',
        'story': [
            'Outside the habitat: −63 °C. A dust storm is rolling in.',
            'Engineer Maya Chen has 40 minutes to repair a solar array.',
            'Her heart rate climbs and her fingers start to freeze. The suit catches it before she does: '
            'it warms her hands and warns mission control that at this heart rate her oxygen will run out 20 minutes sooner.',
        ],
        'story_end': 'She makes it back. No rescue needed.',
        'story_note': 'That suit doesn’t exist yet. It is the last stage of our plan, and the reason for all the others.',
        'problem_eyebrow': 'The problem',
        'problem_title': 'The weakest part of every mission is the human body.',
        'problems': [
            ('Heat & cold', 'The body loses thermal control',
             'Hypothermia and heat stroke take people out within hours. Ordinary clothing only insulates: it can’t heat or cool.'),
            ('Hidden signals', 'Danger is noticed too late',
             'Dehydration, fatigue, low oxygen and stress go unnoticed until they cause an accident.'),
            ('Injury', 'Protection is heavy and rigid',
             'Armor and protective suits restrict movement, so people wear them only when they have to.'),
            ('Logistics', 'Dozens of sizes and kits',
             'Every task and body type needs its own suit. On Mars or an offshore rig, there is no warehouse.'),
        ],
        'concept_eyebrow': 'Concept',
        'concept_title': 'Obsidian V1',
        'concept_items': [('concept-women.webp', 'Base layer · women’s cut'), ('concept-men.webp', 'Base layer · men’s cut')],
        'concept_note': 'Concept renders, not photos of a working prototype. V1 starts with this base layer: textile sensors, zoned heating channels, impact zones and the Obsidian mark on the chest, back and shoes.',
        'goal': {
            'eyebrow': 'Final goal',
            'title': 'Replace the spacesuit.',
            'lead': 'Today’s spacesuit is a personal spacecraft: a gas-filled shell at 29.6 kPa, 118 kg with life support, stiff at every joint. '
                    'We want the fabric itself to press that pressure onto the skin. The principle is called mechanical counter-pressure: '
                    'it was shown to work in the 1970s, but nobody has built a full suit yet.',
            'compare_title': 'Suit with life support for an 8-hour spacewalk',
            'compare': [('NASA EMU', 118, '118 kg'), ('Obsidian · target', 33, '33 kg')],
            'compare_note': 'On Mars that is 45 kg on your shoulders versus 12.5 kg.',
            'numbers': [
                ('29.6 kPa', 'Pressure on the skin', 'The same as NASA’s suit. With pure oxygen it gives the lungs at least as much oxygen as air at sea level.'),
                ('44 N/cm', 'Pull across the torso', 'Laplace’s law, T = P·r at r = 15 cm: every centimetre of fabric holds 4.5 kg. Arms need 4 times less.'),
                ('0.6 kg', 'Oxygen per 8 hours', 'At an average 300 W of work. Plus 3.5 kg of water: by design, sweat evaporates through the fabric and cools the body.'),
                ('1 spot', 'If the suit is cut', 'A gas suit loses pressure everywhere. Here only a small patch of skin is exposed; the rest stays protected.'),
            ],
            'open_title': 'Still unsolved, and that is our R&D',
            'open': ['Even pressure in hollows: armpits, groin, the backs of the knees.', 'Gloves, the hardest part of any suit.',
                     'Putting it on in minutes: active fibres that tighten after you dress.'],
            'open_note': 'That is why we start on Earth: heating, cooling, sensors, power and the satellite link are built, sold and proven there first. Pressure is the last system we add.',
        },
        'solution_eyebrow': 'The solution',
        'solution_title': 'One suit. Five systems.',
        'systems': [
            ('#FFFFFF', 'Vital signs', 'Heart rate, breathing, skin temperature, hydration and stress, in real time.'),
            ('#D9DCE0', 'Thermal control', 'Active heating and cooling by zone. Target range: −40 °C to +50 °C.'),
            ('#B9BEC5', 'One size', 'Shape-memory fibres fit the garment to any body. Later, the same principle will hold space pressure.'),
            ('#9EA4AC', 'Protection', 'Shear-thickening fluid: soft at rest, rigid on impact.'),
            ('#80868F', 'Link + AI', 'Data reaches the team via satellite. AI flags danger before it happens.'),
        ],
        'reality_eyebrow': 'Reality check',
        'reality_title': 'What’s real today',
        'reality_head': ('Technology', 'Status in 2026', 'Obsidian’s job'),
        'reality': [
            ('Textile ECG & biometric shirts', 'now', 'Available now', 'Merge into one layer, add sweat & hydration sensors'),
            ('Battery-heated garments', 'now', 'Available now', 'AI control by zone, longer battery life'),
            ('Satellite direct-to-device link', 'now', 'Available now', 'Low-power garment modem'),
            ('Liquid-cooling garments', 'mid', 'Proven, but bulky', 'Thin, light, washable version'),
            ('Shear-thickening fluid armor', 'mid', 'Early products', 'A durable layer you can wear all day'),
            ('Shape-memory adaptive fit', 'far', 'Research stage', 'Long-term R&D track'),
            ('Mechanical counter-pressure, 29.6 kPa', 'far', 'Lab research, target not reached yet', 'Stages 4–5: our main R&D track'),
        ],
        'reality_note': 'V1 is built only on what already works. Everything else is a separate R&D track.',
        'principles_eyebrow': 'First principles',
        'principles_title': 'The algorithm',
        'principles_intro': 'The five-step engineering algorithm used at SpaceX and Tesla, in order. What each step says, and what it means for Obsidian.',
        'principles': [
            ('Question every requirement', 'Every requirement is wrong until proven otherwise, even the obvious ones.',
             'It seems a worker in extreme cold needs a spacesuit. They actually need two things: a body that doesn’t cool down, and someone watching their vitals. Everything else is extra.'),
            ('Delete', 'Remove every part and step you can live without.',
             'Today a worker carries a fitness tracker, hand warmers, a heated vest and a radio, each with its own battery and charger. Obsidian is one system: one battery, one computer, one antenna.'),
            ('Simplify', 'Optimize only what survived deletion.',
             'Don’t heat the body; help it heat itself. At work it makes ~300 W, and insulation keeps that heat in. Only the hands and feet need help: 25 W instead of 160 W for the whole body.'),
            ('Accelerate', 'Shorten the loop from idea to test.',
             'A new prototype every 6–8 weeks. Test in a climate chamber until it breaks, find the weak point, fix it, repeat.'),
            ('Automate', 'Automate last.',
             'We build the production line only once the design stops changing. Otherwise we would be automating mistakes.'),
        ],
        'principles_quote': 'The best part is no part. Every gram and every watt has to earn its place.',
        'fit_eyebrow': 'Strategic fit',
        'fit_title': 'You can’t settle Mars in a T-shirt.',
        'fit': [
            ('SpaceX', 'Flight tests, crew requirements', 'A spacesuit 3.5× lighter for the Moon and Mars'),
            ('Tesla', 'Batteries, power electronics, mass manufacturing', 'A new market for battery tech'),
            ('Starlink', 'Connectivity anywhere on Earth', 'Wearables as a new class of subscribers'),
            ('Neuralink', 'Expertise in biosignals', 'Non-invasive whole-body health data'),
            ('xAI', 'Real-time AI for health analytics', 'A unique stream of physiological data'),
        ],
        'fit_head': ('Company', 'What it brings', 'What it gets back'),
        'markets_eyebrow': 'Markets',
        'markets_title': 'The (not so) secret master plan',
        'markets': [
            ('Stage 1', 'Protective clothing', 'Rescue, firefighters, defense, police.', '$11.5B in 2025 → $15.1B by 2030'),
            ('Stage 2', 'Smart textiles', 'Oil & gas, mining, polar shifts, heavy industry.', '$2.4B in 2025 → $5.6B by 2030 (18% a year)'),
            ('Stage 3', 'Health wearables', 'Sport, outdoor, medicine, elderly care.', '$40–100B in 2025, by report'),
            ('Final goal', 'Spacesuits', 'NASA, commercial stations, Moon and Mars crews.', 'NASA’s suit contract alone: up to $3.5B'),
        ],
        'markets_note': 'Earth pays for space: every system except pressure is built and proven on Earth first. Then the spacesuit. Don’t tell anyone.',
        'sources_label': 'Sources',
        'roadmap_eyebrow': 'Roadmap',
        'roadmap_title': 'Timeline (probably)',
        'roadmap': [
            ('Phase 0 · H1 2027', 'Foundation', ['Core team of 12', 'Provisional patent applications', 'Lab samples of each layer', 'Demo video']),
            ('Phase 1 · 2027–2028', 'Prototype V1', ['Sensors + heating + cooling + link', 'Climate chamber: −40 / +50 °C', 'Field tests: Arctic and desert']),
            ('Phase 2 · 2028–2029', 'Pilots', ['600 pilot suits for rescue teams and industry', 'Safety certification', 'First paying customers']),
            ('Phase 3 · 2030–2032', 'Scale on Earth', ['12,000 → 30,000 suits a year', 'Profitable in 2032', 'Active compression on arms and legs: 30 kPa in the lab']),
            ('Phase 4 · 2032–2036', 'Counter-pressure suit', ['Glove, then the full body', 'Vacuum-chamber tests with a person', 'Parabolic flights']),
            ('Phase 5 · 2036–2040', 'Into space', ['Qualification with a space partner', 'First spacewalk: orbit or the Moon', 'A Mars-ready suit']),
        ],
        'vision_eyebrow': 'Long-term vision',
        'vision': [
            ('2028', '#FFFFFF', 'The first suit', 'A working V1 that keeps a person safe and monitored from −40 °C to +50 °C, tested in the Arctic and the desert.'),
            ('2032', '#B9BEC5', 'Profit on Earth', '30,000 suits a year for rescue teams and industry. The business pays for the space program.'),
            ('2040', '#9EA4AC', 'A second skin instead of a spacesuit', '29.6 kPa held by the fabric itself, 33 kg with life support. Ready for the Moon and Mars.'),
        ],
        'ask_eyebrow': 'The ask',
        'ask_title': '$11.5M. 18 months. One working suit.',
        'ask_split': [('39%', 'Team: 12 → 24 engineers'), ('31%', 'Materials, testing, field trials, IP'),
                      ('16%', 'Labs & climate chambers'), ('10%', 'Contingency'), ('4%', 'Cash reserve')],
        'ask_note': 'Open to any format: equity, a joint program with an industry partner, or access to labs, test facilities and engineers.',
        'physics_eyebrow': 'The physics',
        'physics_title': 'Why we don’t heat the whole body',
        'physics': [
            ('At rest, −40 °C, 3.5 clo', '242 W', '#FFFFFF', 'lost through the clothing (Q = A·ΔT / R, A = 1.8 m², skin 33 °C). The body makes ~100 W at rest and ~20 W of it leaves with the breath, so ~160 W is missing.'),
            ('Heating the whole body', '7 kg', '#6F757D', 'of batteries: 160 W × 8 h ≈ 1.3 kWh per shift. Nobody would wear that.'),
            ('Obsidian V1', '1.4 kg', '#9EA4AC', 'At work the body makes ~300 W, enough to keep the core warm under this insulation. Hands and feet freeze first, so 25 W goes only there: 200 Wh per shift from three 100 Wh packs, each allowed in carry-on.'),
        ],
        'units_eyebrow': 'Unit economics',
        'units_title': 'Unit cost falls 3× with volume',
        'units': [('Pilot · <2k suits/yr', '$1,912'), ('Mid · 2k–20k/yr', '$1,017'), ('Scale · >20k/yr', '$602'), ('Retail price', '$4,500 → $2,800')],
        'units_note': 'Plus $25 per suit per month for team health data and satellite alerts: $7.0M in recurring revenue in 2032. Gross margin: 73% in 2032.',
        'capital_eyebrow': 'Capital plan',
        'capital_title': '$75.5M to profit. Then the spacesuit.',
        'capital_head': ('Round', 'Amount', 'Team', 'What it buys'),
        'capital': [
            ('Seed · 2027', '$11.5M', '12 → 24', 'Working V1 suit, chamber and field tests, 50 evaluation units'),
            ('Series A · 2028', '$31.5M', '24 → 50', 'Certification, 600 pilot suits for rescue teams and industry'),
            ('Series B · 2030', '$32.5M', '50 → 84', 'Pilot line, contract manufacturer, 12,000 suits a year'),
            ('2032 result', '$91M revenue', '110', '30,000 suits a year, 21% EBITDA margin, cash-flow positive'),
            ('Series C · 2032', '$120M', '110 → 180', 'Counter-pressure program: glove, full suit, vacuum-chamber tests'),
            ('2036–2040', '$137M', '~200', 'Space qualification: profit of the Earth business plus space-agency contracts'),
        ],
        'capital_note': 'Every stage includes a 15% contingency, working capital and at least six months of cash. Cash never drops below zero in the model. For scale: NASA spent $420M on its next-generation suit by 2021 and still had no flight suit (NASA OIG).',
        'team_eyebrow': 'Team',
        'team': [
            ('Founder & CEO', None, 'Vision, product, partnerships and fundraising.'),
            ('Hiring after seed', 'CTO', 'Flexible electronics, sensors and embedded systems.'),
            ('Hiring after seed', 'Materials lead', 'Smart textiles, composites and protective materials.'),
            ('Hiring after seed', 'Biomedical lead', 'Extreme-environment physiology and health data.'),
        ],
        'team_note': 'Now recruiting an advisory board: an expedition doctor, a former spacesuit engineer and a polar operations expert.',
        'closing': 'You build the rockets. We build what people wear when they step off.',
        'closing_sub': 'Let’s make humans multiplanetary. Starting with what they wear.',
        'contact_label': 'Founder & CEO, Obsidian',
        'mail_subject': 'Obsidian — investment inquiry',
    },
    'ru': {
        'title': 'Obsidian — адаптивная техно-одежда',
        'description': 'Obsidian: от умного костюма для экстремальной работы на Земле — к скафандру, который носится как вторая кожа. Инвестиционный проект.',
        'eyebrow': 'Инвестиционный проект',
        'tagline': ('Вторая кожа человечества.', 'От Земли до Марса.'),
        'mission': ('Сегодня — умный костюм для экстремальной работы на Земле.', 'Дальше — повседневная умная одежда для мультипланетного вида.', 'Цель — заменить скафандр второй кожей.'),
        'chips': ['Мониторинг здоровья', 'Активный обогрев и охлаждение', 'Один размер на любую фигуру',
                  'Защита от ударов', 'Спутниковая связь и ИИ'],
        'invest': {
            'cta': 'Инвестировать',
            'eyebrow': 'Инвестировать',
            'title': 'Присоединяйтесь к миссии.',
            'sub': 'Оставьте контакт. Виталий ответит лично.',
            'name': 'Имя', 'method': 'Как с вами связаться', 'contact': 'Контакт',
            'ticket': 'Чек', 'optional': 'необязательно', 'message': 'Комментарий',
            'submit': 'Отправить',
            'placeholders': {'telegram': '@username', 'whatsapp': '+7 900 123-45-67', 'email': 'you@company.com',
                             'phone': '+7 900 123-45-67', 'signal': '+7 900 123-45-67', 'linkedin': 'linkedin.com/in/…'},
            'methods': [('telegram', 'Telegram'), ('whatsapp', 'WhatsApp'), ('email', 'Email'),
                        ('phone', 'Телефон'), ('signal', 'Signal'), ('linkedin', 'LinkedIn')],
            'tickets': [('u50', '< $50K'), ('50_250', '$50–250K'), ('250_1m', '$250K–1M'), ('1m', '$1M+'),
                        ('partner', 'Партнёрство')],
            'sent_title': 'Принято.',
            'sent_text': 'Виталий свяжется с вами в ближайшее время.',
            'direct': 'Удобнее почтой? Пишите напрямую:',
            'privacy': 'Контакт используется только для ответа вам.',
            'err_required': 'Обязательное поле.',
            'err_contact': 'Похоже, контакт не подходит для выбранного способа связи.',
            'err_rate': 'Слишком много заявок. Попробуйте через час или напишите на почту.',
        },
        'cta_contact': 'Связаться с основателем',
        'cta_more': 'Смотреть проект',
        'trailer': {
            'eyebrow': 'Экранизация',
            'title': 'Иногда спасение — это просто тепло.',
            'play': 'Смотреть',
            'close': 'Закрыть',
        },
        'story_eyebrow': 'Марс · 2041 · Сол 214',
        'story': [
            'За стеной базы −63 °C. Надвигается пылевая буря.',
            'У инженера Майи Чен 40 минут, чтобы починить солнечную панель.',
            'У Майи растёт пульс, начинают мёрзнуть пальцы. Костюм замечает это раньше неё: '
            'согревает ей руки и предупреждает центр управления, что при таком пульсе кислорода хватит на 20 минут меньше.',
        ],
        'story_end': 'Майя возвращается на базу. Спасать никого не пришлось.',
        'story_note': 'Такого костюма пока нет. Это последний этап нашего плана — и причина всех остальных.',
        'problem_eyebrow': 'Проблема',
        'problem_title': 'Самое слабое звено любой миссии — человеческое тело.',
        'problems': [
            ('Холод и жара', 'Тело теряет контроль над температурой',
             'Переохлаждение и тепловой удар выводят человека из строя за считаные часы. Обычная одежда только утепляет: греть и охлаждать она не умеет.'),
            ('Скрытые сигналы', 'Опасность замечают слишком поздно',
             'Обезвоживание, усталость, нехватку кислорода и стресс не замечают, пока они не приводят к аварии.'),
            ('Травмы', 'Защита тяжёлая и жёсткая',
             'Броня и защитные костюмы сковывают движения, поэтому их надевают, только когда без них нельзя.'),
            ('Логистика', 'Десятки размеров и комплектов',
             'Под каждую задачу и фигуру нужен свой костюм. А на Марсе или на буровой платформе склада нет.'),
        ],
        'concept_eyebrow': 'Концепт',
        'concept_title': 'Obsidian V1',
        'concept_items': [('concept-women.webp', 'Базовый слой · женский крой'), ('concept-men.webp', 'Базовый слой · мужской крой')],
        'concept_note': 'Это концепт-визуализации, а не фото рабочего прототипа. Версия 1 начинается с такого базового слоя: текстильные датчики, каналы обогрева по зонам, ударозащитные вставки и знак Obsidian на груди, спине и обуви.',
        'goal': {
            'eyebrow': 'Финальная цель',
            'title': 'Заменить скафандр.',
            'lead': 'Сегодняшний скафандр — это личный космический корабль: оболочка, надутая газом до 29,6 кПа, 118 кг вместе с системой жизнеобеспечения, жёсткая в каждом суставе. '
                    'Мы хотим, чтобы это давление на кожу создавала сама ткань. Принцип называется механическим противодавлением: '
                    'его работу показали ещё в 1970-х, но полный костюм пока не построил никто.',
            'compare_title': 'Скафандр с системой жизнеобеспечения на 8 часов в открытом космосе',
            'compare': [('NASA EMU', 118, '118 кг'), ('Obsidian · цель', 33, '33 кг')],
            'compare_note': 'На Марсе это 45 кг на плечах против 12,5 кг.',
            'numbers': [
                ('29,6 кПа', 'Давление на кожу', 'Столько же, сколько в скафандре NASA. С чистым кислородом лёгкие получают не меньше кислорода, чем на уровне моря.'),
                ('44 Н/см', 'Натяжение на корпусе', 'Закон Лапласа, T = P·r при r = 15 см: каждый сантиметр ткани держит 4,5 кг. На руках нужно в 4 раза меньше.'),
                ('0,6 кг', 'Кислорода на 8 часов', 'При средней нагрузке 300 Вт. Плюс 3,5 кг воды: по замыслу пот испаряется сквозь ткань и охлаждает тело.'),
                ('1 точка', 'Если костюм порван', 'Газовый скафандр теряет давление целиком. Здесь открыт лишь небольшой участок кожи, остальное тело защищено.'),
            ],
            'open_title': 'Что ещё не решено — это и есть наш R&D',
            'open': ['Ровное давление во впадинах: подмышки, пах, подколенные ямки.', 'Перчатки — самая сложная часть любого скафандра.',
                     'Надеть за минуты: активные волокна, которые затягиваются уже после одевания.'],
            'open_note': 'Поэтому мы начинаем на Земле: обогрев, охлаждение, датчики, питание и спутниковая связь сначала создаются, продаются и проверяются там. Давление — последняя система, которую мы добавим.',
        },
        'solution_eyebrow': 'Решение',
        'solution_title': 'Один костюм. Пять систем.',
        'systems': [
            ('#FFFFFF', 'Здоровье', 'Пульс, дыхание, температура кожи, водный баланс и уровень стресса в реальном времени.'),
            ('#D9DCE0', 'Климат', 'Активный обогрев и охлаждение по зонам. Целевой диапазон: от −40 °C до +50 °C.'),
            ('#B9BEC5', 'Один размер', 'Волокна с памятью формы подстраивают одежду под любую фигуру. Позже тот же принцип будет держать космическое давление.'),
            ('#9EA4AC', 'Защита', 'Неньютоновская жидкость: мягкая в покое, мгновенно твердеет при ударе.'),
            ('#80868F', 'Связь и ИИ', 'Данные идут команде через спутник. ИИ предупреждает об опасности заранее.'),
        ],
        'reality_eyebrow': 'Проверка реальностью',
        'reality_title': 'Что реально уже сегодня',
        'reality_head': ('Технология', 'Статус в 2026', 'Задача Obsidian'),
        'reality': [
            ('Текстильная ЭКГ, умные футболки', 'now', 'Есть на рынке', 'Объединить в одном слое, добавить датчики пота и водного баланса'),
            ('Одежда с подогревом от батарей', 'now', 'Есть на рынке', 'Управление по зонам через ИИ, дольше работа от батареи'),
            ('Прямая спутниковая связь', 'now', 'Есть на рынке', 'Экономичный модем в одежде'),
            ('Костюмы с жидкостным охлаждением', 'mid', 'Есть, но громоздкие', 'Тонкая и лёгкая версия, которую можно стирать'),
            ('Броня с неньютоновской жидкостью', 'mid', 'Первые изделия', 'Прочный слой, который можно носить весь день'),
            ('Посадка по фигуре за счёт памяти формы', 'far', 'Стадия исследований', 'Долгосрочное направление исследований'),
            ('Механическое противодавление, 29,6 кПа', 'far', 'Лабораторные исследования, цель пока не достигнута', 'Этапы 4–5: наше главное направление R&D'),
        ],
        'reality_note': 'Версия 1 строится только на том, что уже работает. Остальное — отдельные исследовательские направления.',
        'principles_eyebrow': 'Первые принципы',
        'principles_title': 'Алгоритм',
        'principles_intro': 'Пять шагов инженерного алгоритма SpaceX и Tesla — по порядку. Что говорит каждый шаг и что он значит для Obsidian.',
        'principles': [
            ('Оспорить требования', 'Любое требование считаем ошибочным, пока не доказано обратное, — даже очевидное.',
             'Кажется, что рабочему на сильном морозе нужен скафандр. На деле ему нужны две вещи: чтобы тело не остывало и чтобы кто-то следил за его самочувствием. Всё остальное — лишнее.'),
            ('Удалить лишнее', 'Убрать каждую деталь и каждый шаг, без которых можно обойтись.',
             'Сегодня рабочий носит отдельно фитнес-трекер, грелки, жилет с подогревом и рацию — у каждого своя батарея и зарядка. Obsidian — одна система: одна батарея, один компьютер, одна антенна.'),
            ('Упростить', 'Упрощать только то, что осталось после удаления.',
             'Не греть тело, а помочь ему греть себя самому. За работой оно вырабатывает ~300 Вт, и утеплитель удерживает это тепло. Помощь нужна только кистям и стопам: 25 Вт вместо 160 Вт на всё тело.'),
            ('Ускорить', 'Сократить путь от идеи до проверки.',
             'Новый прототип каждые 6–8 недель. Испытываем в климатической камере до поломки, находим слабое место, исправляем — и снова.'),
            ('Автоматизировать', 'Автоматизировать в последнюю очередь.',
             'Производственную линию строим, только когда конструкция перестанет меняться. Иначе мы автоматизируем ошибки.'),
        ],
        'principles_quote': 'Лучшая деталь — та, которой нет. Каждый грамм и каждый ватт должны заслужить своё место.',
        'fit_eyebrow': 'Стратегическая синергия',
        'fit_title': 'Марс не заселить в футболке.',
        'fit': [
            ('SpaceX', 'Лётные испытания, требования экипажей', 'Скафандр в 3,5 раза легче для Луны и Марса'),
            ('Tesla', 'Батареи, силовая электроника, массовое производство', 'Новый рынок для батарейных технологий'),
            ('Starlink', 'Связь в любой точке Земли', 'Носимые устройства как новый класс абонентов'),
            ('Neuralink', 'Экспертиза в биосигналах', 'Неинвазивные данные о состоянии всего тела'),
            ('xAI', 'ИИ для анализа здоровья в реальном времени', 'Уникальный поток физиологических данных'),
        ],
        'fit_head': ('Компания', 'Что даёт', 'Что получает взамен'),
        'markets_eyebrow': 'Рынки',
        'markets_title': '(Не очень) секретный генеральный план',
        'markets': [
            ('Этап 1', 'Защитная одежда', 'Спасатели, пожарные, армия, полиция.', '$11,5 млрд в 2025 → $15,1 млрд к 2030'),
            ('Этап 2', 'Умный текстиль', 'Нефть и газ, горнодобыча, полярные вахты, тяжёлая промышленность.', '$2,4 млрд в 2025 → $5,6 млрд к 2030 (18% в год)'),
            ('Этап 3', 'Носимая медтехника', 'Спорт, туризм, медицина, уход за пожилыми.', '$40–100 млрд в 2025, по разным отчётам'),
            ('Финальная цель', 'Скафандры', 'NASA, коммерческие станции, экипажи Луны и Марса.', 'Только контракт NASA на скафандры — до $3,5 млрд'),
        ],
        'markets_note': 'Земля платит за космос: все системы, кроме давления, сначала создаются и проверяются на Земле. Потом — скафандр. Только никому не говорите.',
        'sources_label': 'Источники',
        'roadmap_eyebrow': 'Дорожная карта',
        'roadmap_title': 'Сроки (наверное)',
        'roadmap': [
            ('Фаза 0 · 1-е полугодие 2027', 'Фундамент', ['Ядро команды: 12 человек', 'Предварительные патентные заявки', 'Лабораторные образцы каждого слоя', 'Демо-видео']),
            ('Фаза 1 · 2027–2028', 'Прототип V1', ['Датчики + обогрев + охлаждение + связь', 'Климатическая камера: −40 / +50 °C', 'Полевые испытания: Арктика и пустыня']),
            ('Фаза 2 · 2028–2029', 'Пилоты', ['600 пилотных костюмов для спасателей и промышленности', 'Сертификация безопасности', 'Первые платящие клиенты']),
            ('Фаза 3 · 2030–2032', 'Масштаб на Земле', ['12 000 → 30 000 костюмов в год', 'Прибыль в 2032', 'Активная компрессия на руках и ногах: 30 кПа в лаборатории']),
            ('Фаза 4 · 2032–2036', 'Костюм противодавления', ['Сначала перчатка, затем всё тело', 'Испытания в вакуумной камере с человеком', 'Параболические полёты']),
            ('Фаза 5 · 2036–2040', 'В космос', ['Квалификация с космическим партнёром', 'Первый выход: орбита или Луна', 'Костюм, готовый к Марсу']),
        ],
        'vision_eyebrow': 'Перспектива',
        'vision': [
            ('2028', '#FFFFFF', 'Первый костюм', 'Рабочая версия 1 защищает человека и следит за его состоянием от −40 °C до +50 °C. Испытана в Арктике и пустыне.'),
            ('2032', '#B9BEC5', 'Прибыль на Земле', '30 000 костюмов в год для спасателей и промышленности. Бизнес оплачивает космическую программу.'),
            ('2040', '#9EA4AC', 'Вторая кожа вместо скафандра', '29,6 кПа держит сама ткань, 33 кг вместе с жизнеобеспечением. Готов к Луне и Марсу.'),
        ],
        'ask_eyebrow': 'Запрос',
        'ask_title': '$11,5 млн. 18 месяцев. Один рабочий костюм.',
        'ask_split': [('39%', 'Команда: 12 → 24 инженера'), ('31%', 'Материалы, испытания, полевые тесты, патенты'),
                      ('16%', 'Лаборатории и климатические камеры'), ('10%', 'Резерв на непредвиденные расходы'), ('4%', 'Денежный запас')],
        'ask_note': 'Открыты к любому формату: инвестиции в долю, совместная программа с отраслевым партнёром или доступ к лабораториям, испытательным стендам и инженерам.',
        'physics_eyebrow': 'Физика',
        'physics_title': 'Почему мы не греем всё тело',
        'physics': [
            ('В покое, −40 °C, 3,5 clo', '242 Вт', '#FFFFFF', 'уходит через одежду (Q = A·ΔT / R, A = 1,8 м², кожа 33 °C). В покое тело вырабатывает ~100 Вт, из них ~20 Вт уходит с дыханием, поэтому не хватает ~160 Вт.'),
            ('Греть всё тело', '7 кг', '#6F757D', 'батарей: 160 Вт × 8 ч ≈ 1,3 кВт·ч за смену. Такое никто не наденет.'),
            ('Obsidian V1', '1,4 кг', '#9EA4AC', 'За работой тело вырабатывает ~300 Вт — этого хватает, чтобы под таким утеплением корпус не остывал. Первыми мёрзнут кисти и стопы, поэтому 25 Вт идут только туда: 200 Вт·ч за смену из трёх батарей по 100 Вт·ч, каждую можно брать в салон самолёта.'),
        ],
        'units_eyebrow': 'Юнит-экономика',
        'units_title': 'Себестоимость падает в 3 раза с ростом объёма',
        'units': [('Пилот · <2 тыс. шт./год', '$1 912'), ('Средний · 2–20 тыс./год', '$1 017'), ('Масштаб · >20 тыс./год', '$602'), ('Цена продажи', '$4 500 → $2 800')],
        'units_note': 'Плюс подписка $25 в месяц за каждый костюм — данные о здоровье команды и спутниковые тревоги: $7,0 млн регулярной выручки в 2032 году. Валовая маржа в 2032 году — 73%.',
        'capital_eyebrow': 'План капитала',
        'capital_title': '$75,5 млн до прибыли. Затем — скафандр.',
        'capital_head': ('Раунд', 'Сумма', 'Команда', 'Результат'),
        'capital': [
            ('Посевной · 2027', '$11,5 млн', '12 → 24', 'Рабочий костюм V1, испытания в камере и в поле, 50 тестовых комплектов'),
            ('Раунд A · 2028', '$31,5 млн', '24 → 50', 'Сертификация, 600 пилотных костюмов для спасателей и промышленности'),
            ('Раунд B · 2030', '$32,5 млн', '50 → 84', 'Пилотная линия, контрактное производство, 12 000 костюмов в год'),
            ('Итог 2032', '$91 млн выручки', '110', '30 000 костюмов в год, маржа EBITDA 21%, положительный денежный поток'),
            ('Раунд C · 2032', '$120 млн', '110 → 180', 'Программа противодавления: перчатка, полный костюм, испытания в вакуумной камере'),
            ('2036–2040', '$137 млн', '~200', 'Космическая квалификация: прибыль земного бизнеса и контракты космических агентств'),
        ],
        'capital_note': 'На каждом этапе заложены резерв 15%, оборотный капитал и запас денег минимум на 6 месяцев. В модели деньги ни разу не уходят в минус. Для масштаба: к 2021 году NASA потратило $420 млн на скафандр нового поколения и так и не получило лётного образца (NASA OIG).',
        'team_eyebrow': 'Команда',
        'team': [
            ('Основатель и CEO', None, 'Видение, продукт, партнёрства и привлечение инвестиций.'),
            ('Найм после посевного раунда', 'CTO', 'Гибкая электроника, датчики и встраиваемые системы.'),
            ('Найм после посевного раунда', 'Руководитель по материалам', 'Умный текстиль, композиты и защитные материалы.'),
            ('Найм после посевного раунда', 'Руководитель по биомедицине', 'Физиология экстремальных условий и медицинские данные.'),
        ],
        'team_note': 'Сейчас собираем экспертный совет: врач экспедиций, бывший инженер скафандров и специалист по полярным операциям.',
        'closing': 'Вы строите ракеты. Мы — то, в чём люди из них выйдут.',
        'closing_sub': 'Сделаем человечество мультипланетным. Начнём с того, что оно носит.',
        'contact_label': 'Основатель и CEO, Obsidian',
        'mail_subject': 'Obsidian — инвестиционный запрос',
    },
}


# Labels of the interactive parts (suit read-out in the story, section bar, timeline).
UI = {
    'en': {
        'hud_title': 'Suit telemetry', 'pulse': 'Heart rate', 'hands': 'Hands', 'outside': 'Outside',
        'oxygen': 'O₂ left', 'bpm': 'bpm', 'min': 'min', 'ok': 'Nominal', 'adjusting': 'Adjusting',
        'here': 'We are here', 'systems_hint': 'Tap a system to see where it sits on the suit',
        'nav': [('story', 'Story'), ('film', 'Film'), ('problem', 'Problem'), ('solution', 'Solution'), ('concept', 'Concept'), ('goal', 'Final goal'),
                ('reality', 'Reality'), ('markets', 'Markets'), ('roadmap', 'Roadmap'), ('ask', 'The ask'),
                ('invest', 'Invest')],
    },
    'ru': {
        'hud_title': 'Телеметрия костюма', 'pulse': 'Пульс', 'hands': 'Руки', 'outside': 'Снаружи',
        'oxygen': 'Остаток O₂', 'bpm': 'уд', 'min': 'мин', 'ok': 'Норма', 'adjusting': 'Подстройка',
        'here': 'Мы здесь', 'systems_hint': 'Нажмите на систему, чтобы увидеть, где она в костюме',
        'nav': [('story', 'История'), ('film', 'Фильм'), ('problem', 'Проблема'), ('solution', 'Решение'), ('concept', 'Концепт'), ('goal', 'Цель'),
                ('reality', 'Реальность'), ('markets', 'Рынки'), ('roadmap', 'Сроки'), ('ask', 'Запрос'),
                ('invest', 'Инвестировать')],
    },
}

# What the suit reads during the story, one state per line (the last one is the ending).
# oxygen = minutes of oxygen left at the current heart rate (O2 use from heart rate: %VO2R = %HRR, 80 kg, HR 60-185).
STORY_TELEMETRY = [
    {'pulse': 74, 'hands': 32, 'outside': -63, 'oxygen': 90, 'state': 'ok'},
    {'pulse': 92, 'hands': 30, 'outside': -63, 'oxygen': 50, 'state': 'ok'},
    {'pulse': 121, 'hands': 24, 'outside': -66, 'oxygen': 30, 'state': 'adjusting'},  # O2 use x1.7 at this pulse: 20 min less
    {'pulse': 78, 'hands': 33, 'outside': -66, 'oxygen': 33, 'state': 'ok'},  # 25 min later, calm again
]

# Where each of the five systems sits on the concept render (percent of width / height).
SYSTEM_SPOTS = [(50, 33), (36, 52), (50, 64), (43, 25), (50, 18)]


# The film comes in up to three codecs per cut; the browser plays the first one it can. AV1 and HEVC give a much
# cleaner picture than H.264 at the same size (dark gradients, glow); the plain .mp4 is H.264 for everything else.
FILM_CODECS = [
    ('av1', 'video/mp4; codecs="av01.0.09M.10"'),
    ('hevc', 'video/mp4; codecs="hvc1.1.6.L123.B0"'),
    ('', 'video/mp4'),
]
FILM_DIR = Path(__file__).resolve().parent.parent / 'assets' / 'video' / 'obsidian'


def film_sources(lang):
    """{'wide': {'film': [[url, type], ...], 'loop': [...]}, 'tall': ...} for the files that exist, best codec first."""
    out = {}
    for shape, ratio in (('wide', '16x9'), ('tall', '9x16')):
        out[shape] = {}
        for key, prefix in (('film', 'trailer'), ('loop', 'preview')):
            found = []
            for codec, mime in FILM_CODECS:
                name = f'{prefix}-{lang}-{ratio}{"." + codec if codec else ""}.mp4'
                if (FILM_DIR / name).exists():
                    found.append([static(f'video/obsidian/{name}'), mime])
            out[shape][key] = found
    return out


def content(lang):
    data = dict(CONTENT['ru'] if lang == 'ru' else CONTENT['en'])
    data['ui'] = UI['ru'] if lang == 'ru' else UI['en']
    lines = data['story'] + [data['story_end']]
    data['story_states'] = list(zip(lines, STORY_TELEMETRY))
    data['systems_spots'] = [(*system, spot) for system, spot in zip(data['systems'], SYSTEM_SPOTS)]
    data['film_sources'] = film_sources('ru' if lang == 'ru' else 'en')
    return data
