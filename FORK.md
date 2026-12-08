# Форк PyJHora — українська локалізація

Цей репозиторій — **форк** проєкту PyJHora, а не офіційний реліз автора.
Нижче — усе, що вимагає ліцензія AGPL і що потрібно знати, щоб не сплутати
форк з оригіналом.

## 1. Заява про форк

| | |
|---|---|
| Дистрибутив | `PyJHora` 5.0.8.4, модуль імпорту — `jhora` (як в оригіналі) |
| Форк | https://github.com/VadimMarenko/PyJHora, гілка `uk-localisation` |
| Супровід форку | Vadim Marenko |
| База форку | коміт `6fca147` «V5.0.8.2 house/longevity fix and horo_chart_tabs/samya table bold fix» |
| Оригінал | `https://github.com/naturalstupid/PyJHora` — **видалено** (HTTP 404) |
| Копії оригіналу | `varunagarwal-pro/PyJHora-Old` (143 коміти, HEAD = `6fca147`, звірено по SHA), `alyssNitin/PyJHora` (до V4.7.0 + один коміт) |
| Останній публічний upstream на PyPI | 5.0.6 (23.11.2026); форк на PyPI не публікується |
| Ліцензія | GNU AGPL v3 або пізніша (`LICENSE` не змінювався) |
| Статус | неофіційний форк; автор оригіналу його не схвалював і не пов'язаний із ним |

Публічна копія історії перевірена не «на слово»: кожен із 143 комітів
`PyJHora-Old` існує в цьому ж репозиторії (`git cat-file -e`), а `git fetch`
з неї не приносить жодного нового об'єкта — тобто це той самий код.

## 2. Авторство коду

| Хто | Що |
|---|---|
| **© Open Astro Technologies, USA** | правовласник коду: такий copyright стоїть у 136 файлах `src/jhora` |
| **Sundar Sundaresan** (`naturalstupid`) | основний розробник і комітер upstream-історії |
| **Nitin Taluja** (`alyssNitin`) | у команді проєкту; тримає копію історії + свій фікс `79acd2a7` |
| **© 2013 Satish BD** | панчанґа-ядро: `panchanga/drik.py`, `info.py`, `eclipse.py`, `hijri.py` |
| **P.V.R. Narasimha Rao** | книга «Vedic Astrology — An Integrated Approach» і програма Jagannatha Hora V8, за якими звірялися розрахунки |
| **© 2026 Vadim Marenko** | нові файли форку (позначені в заголовках) і зміни в існуючих |

Оригінальні copyright-повідомлення, посилання на ліцензію й дані автора **не
видалялися й не переписувалися**; свій copyright поверх них не ставився.

## 3. Що додано у форку

| Версія | Що |
|---|---|
| V5.0.8.3 | українська локалізація: інтерфейс, свята, усі довгі тексти (йоґи, дощі, передбачення, даші, амша-володарі) |
| V5.0.8.4 | пошук міст кирилицею + перебудована база населених пунктів України з дампа GeoNames |

Нові файли:

    src/jhora/lang/msg_strings_uk.txt         підписи UI (1250 ключів, як в en)
    src/jhora/lang/list_values_uk.txt         списки (накшатри, титхі, карани, місяці)
    src/jhora/lang/yoga_msgs_uk.json          284 йоґи
    src/jhora/lang/dosha_msgs_uk.json         106 дощ
    src/jhora/lang/raja_yoga_msgs_uk.json       9 раджа-йоґ
    src/jhora/lang/amsa_rulers_uk.json        453 володарі амш
    src/jhora/lang/prediction_msgs_uk.json    398 текстів передбачень
    src/jhora/lang/dasha_predictions_uk.json  189 текстів даш
    tools/gen_uk_locale.py                    генератор підписів і списків
    tools/gen_uk_festivals.py                 генератор колонки Festival_uk
    tools/l10n_translate.py                   пакетний переклад великих JSON
    tools/build_places_from_geonames.py       перебудова бази міст із GeoNames
    src/jhora/start.sh                        запуск GUI (venv, PYTHONPATH)

## 4. Що змінено в наявних файлах

Код (15 файлів `.py`) — лише локалізація (читання ресурсів замість підписів,
вбитих у код англійською), виправлення падінь на локалі Qt і два дефекти,
знайдені під час роботи:

    src/jhora/_package_info.py                     версія/URL, маркер форку
    src/jhora/const.py                             мова за замовчуванням
    src/jhora/utils.py                             читання uk-ресурсів
    src/jhora/place_db.py                          пошук кирилицею (романізація запиту)
    src/jhora/panchanga/surya_sidhantha.py         фікс моделі 10 (завжди ValueError)
    src/jhora/horoscope/chart/{charts,dosha,raja_yoga,yoga}.py
    src/jhora/horoscope/prediction/general.py
    src/jhora/ui/{conjunction,horo_chart_tabs,pancha_pakshi_sastra_widget,
                  varga_chart_dialog,vedic_calendar}.py
    src/jhora/tests/build_sqlite_from_csv.py

Плюс `pyproject.toml` (версія, URL форку, маркер) і `README.md` (заголовок
форку).

Дані — коментарів усередині JSON/CSV/TXT не вставити, тому перелік тут
(це і є «prominent notice» для них):

    src/jhora/data/geonames_places_5k.csv      994 -> 10 703 пункти України
    src/jhora/data/geonames_places_5k.db       перезібраний з CSV (78 229 місць, 352 877 аліасів)
    src/jhora/data/hindu_festivals_multilingual_unicode_bom.csv   колонка Festival_uk (260 назв)
    src/jhora/lang/msg_strings_en.txt          нові ключі для локалізованих підписів
    src/jhora/data/user_settings.json          мова "uk"
    src/jhora/data/factory_settings.json       мова "uk" за замовчуванням
    src/jhora/_release_history.txt             записи V5.0.8.3 і V5.0.8.4

У кожному зміненому файлі коду під оригінальним copyright-заголовком стоїть:

    # ---------------------------------------------------------------------------
    # Modified 2026-12-08 by Vadim Marenko for the Ukrainian localisation fork
    # of PyJHora (see FORK.md at the repository root).
    # ---------------------------------------------------------------------------

Це вимога AGPL §5 (позначати змінені файли й дату зміни).

## 5. Астрономічні розрахунки

Моделі drik і Сур'я-Сіддганта **не переписувалися**. Єдина зміна в движку —
виправлення падіння: модель 10 (`SURYA_SIDDHANTHA_MODERN_SIGHRA`) брала
айанамшу через `jhora.panchanga.drik`, а там стоїть проксі активного движка,
тож усередині SS вона викликала власну функцію й кидала `ValueError` на
кожній планеті. Тепер імпорт іде з `jhora.panchanga._real_drik`. Числа
класичної моделі (модель 9) не змінилися.

## 6. База міст

Початкові дані містили 994 населені пункти України і жодного кириличного
псевдоніма: CSV збирали з `INCLUDE_ONLY_ASCII_ALTERNATE_NAMES = True`, тож
українські назви відкидалися ще на етапі збірки. GeoNames знає 33 758
населених пунктів України з українськими назвами, тому база перебудована з
його дампа, а не перекладена з російської:

    994 -> 10 703 населених пункти України (10 590 з кириличним псевдонімом)
    68 520 -> 78 229 рядків
    області зведені до одного написання ("Kharkivs'ka Oblast" -> "Kharkiv")

Всередині країни рядки впорядковані за населенням, тому при однакових назвах
першим у списку стоїть більший пункт (Кам'янське — Дніпропетровське, а не
кримське). Кирилиця працює романізацією **запиту** (GeoNames-варіант,
офіційна транслітерація КМУ 55, російське написання), тому знайти можна лише
те, що є в аліасах — для інших країн блоки не перебудовані. Перебудувати
іншу країну:

    python3 tools/build_places_from_geonames.py --country BY
    python3 src/jhora/tests/build_sqlite_from_csv.py    # ОБОВ'ЯЗКОВО після CSV

Дані GeoNames — CC-BY 4.0, координати й назви не змінювалися.

## 7. Як запустити й перевірити

    git clone https://github.com/VadimMarenko/PyJHora
    cd PyJHora
    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
    src/jhora/start.sh            # GUI (ставити PYTHONPATH сам)

Перевірки, які не потребують вікна:

    PYTHONPATH=src python3 tools/gen_uk_locale.py --check   # uk == en за ключами
    PYTHONPATH=src python3 -c "import jhora; print(jhora.__file__)"
    PYTHONPATH=src python3 -c "
from jhora import const, utils
from jhora.panchanga import drik
jd = utils.julian_day_number((1996,12,7),(10,34,0))
p = drik.Place('Vinnytsia', 49.2331, 28.4682, 2.0)
drik.set_ayanamsa_mode('LAHIRI'); print(drik.get_ayanamsa_value(jd))
print([(h, round(l,2)) for h,l in drik.planets_in_raasi(jd, p)])"

## 8. Політика версій

- Версія — **патч поверх upstream**: 5.0.8.2 (база) -> 5.0.8.3 -> 5.0.8.4.
  Не 6.0 і не своя назва: дистрибутив і модуль лишаються `PyJHora` / `jhora`,
  щоб форк був замінним для коду, який імпортує upstream.
- Версія живе у трьох місцях і змінюється разом: `pyproject.toml`,
  `src/jhora/_package_info.py`, запис у `src/jhora/_release_history.txt`.
- На PyPI форк **не публікується** під ім'ям `PyJHora` — це ім'я upstream;
  розповсюдження лише через git.
- Веб-версія (`src/jhora/ui/nicegui/`) не змінювалася, її `_web_version.txt`
  не чіпався.

## 9. Ліцензія, AGPL §5 і §13

Форк розповсюджується на тих самих умовах AGPL-3.0-or-later, що й оригінал:

- джерела доступні повністю (цей репозиторій), жодних додаткових обмежень;
- §5: змінені файли позначені маркером із датою, перелік змінених даних — §4
  цього файлу; ліцензія й copyright-заголовки збережені;
- §13: якщо ви запускаєте форк як мережевий сервіс, користувачам сервісу
  потрібно надати доступ до відповідного коду (це стосується й тих, хто бере
  цей код за основу свого веб-продукту);
- назва `PyJHora` використовується лише для сумісності; жодних претензій на
  торгову марку, жодного схвалення з боку Open Astro Technologies, Sundar
  Sundaresan чи P.V.R. Narasimha Rao.

## 10. Дефекти, внесок, історія

- Дефекти й пропозиції форку: https://github.com/VadimMarenko/PyJHora/issues —
  не до автора оригіналу (він не відповідає за цей форк).
- Патчі вітаються окремим комітом; змінений upstream-файл — із маркером §5,
  змінений набір даних — з рядком у §4 цього файлу.
- Історія upstream до V5.0.8.2 збережена в цьому ж репозиторії: гілка
  `upstream-v5` + усі теги; додатково remote `upstream` на публічну
  копію `varunagarwal-pro/PyJHora-Old` (лише для fetch — це чужий
  репозиторій).
