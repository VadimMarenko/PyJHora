#!/usr/bin/env python3
# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Vadim Marenko <130446385+VadimMarenko@users.noreply.github.com>.
#
# New file of the Ukrainian localisation fork of PyJHora (see FORK.md at the
# repository root). Licensed under the same terms as PyJHora itself:
# GNU Affero General Public License v3 or later, see LICENSE.
"""Генератор української локалізації PyJHora.

Читає src/jhora/lang/msg_strings_en.txt і list_values_en.txt, підставляє
українські значення з таблиць нижче і пише msg_strings_uk.txt /
list_values_uk.txt. Ключі й порядок рядків беруться з англійського файлу,
тому структура гарантовано збігається (GUI індексує списки за номером).

Запуск з кореня репозиторію:
    python3 tools/gen_uk_locale.py [--check]

--check лише звіряє, що uk-файли відповідають en за ключами й кількістю
елементів списків, нічого не перезаписуючи.

ВАЖЛИВО: парсер const.py ділить рядок по першому '=' — у значеннях не
можна вживати '='; порожні рядки заборонені (парсер падає на line[0]).
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG_DIR = os.path.join(ROOT, "src", "jhora", "lang")
# Перевизначається з --root, коли треба згенерувати uk для іншого дерева (напр. upstream V5).
TARGET_LANG_DIR = None

# --------------------------------------------------------------------------
# Списки (list_values_*.txt). Значення задаються цілком; кількість елементів
# перевіряється проти англійського файлу.
# --------------------------------------------------------------------------
_SAMVATSARA = (
    "Прабгава,Вібгава,Шукла,Прамода,Праджапатті,Анґіраса,Шрі-Мукга,Бгава,Юва,"
    "Дхатрі,Ішвара,Багудганья,Праматхі,Вікрама,Вріша,Чітрабгану,Свабгану,Тарана,"
    "Партхіва,В'яя,Сарваджіт,Сарвадхарі,Віродгі,Вікріті,Кхара,Нандана,Віджая,Джая,"
    "Манматха,Дурмукхі,Хевіламбі,Віламбі,Вікарі,Шарварі,Плава,Шубгакріті,"
    "Шобгакріті,Кродгі,Вішвавасу,Парабгава,Плаванґа,Кілака,Саум'я,Садхарана,"
    "Віродгікріті,Парідгаві,Прамадіча,Ананда,Ракшаса,Анала,Пінґала,Калаюкті,"
    "Сіддгартхі,Раудра,Дурматхі,Дундубгі,Рудгіродґарі,Ракташі,Кродгана,Акшая"
)
_TITHI = ("Пратама,Двітія,Трітія,Чатуртхі,Панчамі,Шаштхі,Саптамі,АштамІ,Навамі,Дашамі,"
          "Екадаші,Двадаші,Трайодаші,Чатурдаші,Пурніма")
_TITHI_KRISHNA = ("Пратама,Двітія,Трітія,Чатуртхі,Панчамі,Шаштхі,Саптамі,АштамІ,Навамі,Дашамі,"
                  "Екадаші,Двадаші,Трайодаші,Чатурдаші,Амаваш'я")
_KARANA_BLOCK = "Бгава,Балава,Каулава,Тайтіла,Ґара,Ваніджа,Вішті (Бгадра)"

LISTS = {
    "PLANET_NAMES": "Сонце☉,Місяць☾,Марс♂,Меркурій☿,Юпітер♃,Венера♀,Сатурн♄,Раху☊,"
                    "Кету☋,Уран⛢,Нептун♆,Плутон♇",
    "RAASI_LIST": "♈Меша,♉︎Врішабга,♊︎Мітхуна,♋︎Карка,♌︎Сімха,♍︎Канья,♎︎Тхула,"
                  "♏︎Врішчіка,♐︎Дхану,♑︎Макара,♒︎Кумбга,♓︎Міна",
    "NAKSHATRA_LIST": "Ашвіні,Бгарані,Кріттіка,Рохіні,Мріґашіра,Ардра,Пунарвасу,"
                      "Пуш'я,Ашлеша,Маґга,Пурва-Пхалґуні,Уттара-Пхалґуні,Хаста,Чітра,"
                      "Сваті,Вішакга,Анурадга,Дж'єштга,Мула,Пурва-Ашадга,"
                      "Уттара-Ашадга,Шравана,Дганіштга,Шатабгіша,Пурва-Бгадрапада,"
                      "Уттара-Бгадрапада,Ревіті, Абгіджіт",
    "NAKSHATRA_SHORT_LIST": "Ашв,Бга,Крі,Рох,Мрі,Ард,Пун,Пуш,Ашл,Маґ,ППх,УПх,Хас,Чіт,"
                            "Сва,Віш,Ану,Джє,Мул,ПАш,УАш,Шра,Дга,Шат,ПБг,УБг,Рев,Абг",
    "TITHI_LIST": _TITHI + "," + _TITHI_KRISHNA,
    "KARANA_LIST": "Кімстуґна," + ",".join([_KARANA_BLOCK] * 8) + ",Шакуна,Чатушпада,Наґа",
    "DAYS_LIST": "Неділя,Понеділок,Вівторок,Середа,Четвер,П'ятниця,Субота",
    "PAKSHA_LIST": "Шукла-пакша,Крішна-пакша",
    "YOGAM_LIST": "Вішкамбга,Пріті,Аюшман,Саубгаґ'я,Шобгана,Атіґанда,Сукарма,Дгріті,"
                  "Шула,Ґанда,Вріддгі,Дгрува,В'яґгата,Харшана,Ваджра,Сіддгі,"
                  "В'ятіпата,Варіян,Паріґга,Шіва,Сіддга,Садг'я,Шубга,Шукла,Брагма,"
                  "Індра,Вайдгріті",
    "MONTH_LIST": "Чіттірай,Вайкаші,Аані,Ааді,Аавані,Пуратташі,Айппасі,Карттіґай,"
                  "Марґазгі,Тай,Маші,Панґуні",
    "YEAR_LIST": _SAMVATSARA,
    "DHASA_LIST": "Сонце-даша,Місяць-даша,Марс-даша,Меркурій-даша,Юпітер-даша,"
                  "Венера-даша,Сатурн-даша,Раху-даша,Кету-даша,Уран-даша,"
                  "Нептун-даша,Плутон-даша",
    "BHUKTHI_LIST": "Сонце-бгукті,Місяць-бгукті,Марс-бгукті,Меркурій-бгукті,"
                    "Юпітер-бгукті,Венера-бгукті,Сатурн-бгукті,Раху-бгукті,"
                    "Кету-бгукті,Уран-бгукті,Нептун-бгукті,Плутон-бгукті",
    "PLANET_SHORT_NAMES": "Сн☉,Мс☾,Ма♂,Ме☿,Юп♃,Ве♀,Са♄,Ра☊,Ке☋,Ур,Нп,Пл",
    "RAASI_SHORT_LIST": "Ar,Ta,Ge,Cn,Le,Vi,Li,Sc,Sg,Cp,Aq,Pi",
    "SHADVARGAMSA_NAMES": "Немає амші,Немає амші,Кімшукамша,В'янджанамша,Чаммарамша,"
                          "Чатрамша,Кундаламша",
    "SAPTAVARGAMSA_NAMES": "Немає амші,Немає амші,Кімшукамша,В'янджанамша,Чаммарамша,"
                           "Чатрамша,Кундаламша,Мукутамша",
    "DHASAVARGAMSA_NAMES": "Немає амші,Немає амші,Паріджатамша,Уттамамша,Ґопурамша,"
                           "Сімхасанамша,Параватамша,Девалокамша,Брагмалокамша,"
                           "Айраватамша,Шрідгамамша",
    "SHODASAVARGAMSA_NAMES": "Немає амші,Немає амші,Бгедакамша,Кусумамша,"
                             "Наґапурушамша,Кандукамша,Кераламша,Калпаврікшамша,"
                             "Чанданаванамша,Пурначандрамша,Уччайшравамша,"
                             "Дганвантаріамша,Сур'якантамша,Відрумамша,"
                             "Індрасанамша,Ґолокамша,Шрі-Валлабгамша",
    "SEASON_NAMES": "Васана,Ґрішма,Варша,Шарад,Хеманта,Шішіра",
    "TITHI_DEITIES": "Камешварі,Бгаґамаліні,Ніт'яклінна,Бгерунда,Вахінівасіні,"
                     "Магаваджрешварі,Шівадукті,Тваріта,Куласундарі,Ніт'я,"
                     "Нілапатхака,Віджая,Сарваманґала,Джваламаліні,Шодаші,"
                     "Камешварі,Бгаґамаліні,Ніт'яклінна,Бгерунда,Вахінівасіні,"
                     "Магаваджрешварі,Шівадукті,Тваріта,Куласундарі,Ніт'я,"
                     "Нілапатхака,Віджая,Сарваманґала,Джваламаліні,Чітра",
    "DAYS_SHORT_NAMES": "Нд,Пн,Вт,Ср,Чт,Пт,Сб",
    "TITHI_SHORT_LIST": "Пра,Дві,Трі,Чат,Пан,Шаш,Сап,Ашт,Нав,Даш,Ека,Два,Тра,Чат,Пур,"
                        "Пра,Дві,Трі,Чат,Пан,Шаш,Сап,Ашт,Нав,Даш,Ека,Два,Тра,Чат,Амав",
    "MONTH_LIST_EN": "Січень,Лютий,Березень,Квітень,Травень,Червень,Липень,Серпень,"
                     "Вересень,Жовтень,Листопад,Грудень",
    "MONTH_SHORT_LIST_EN": "Січ,Лют,Бер,Кві,Тра,Чер,Лип,Сер,Вер,Жов,Лис,Гру",
    "ISLAMIC_MONTH_LIST": "Мухаррам,Сафар,Рабі-аль-Авваль,Рабі-ас-Сані,"
                          "Джумада-аль-Уля,Джумада-ас-Санія,Раджаб,Шаабан,Рамадан,"
                          "Шавваль,Зуль-Када,Зуль-Хіджа",
    # --- V5.0.8: календарі, яких немає у форку 4.9.3
    "NANAKSHAHI_MONTH_LIST": "Чет,Вайсакх,Джетх,Харх,Саван,Бгадон,Ассу,Катік,"
                             "Маґгар,Пох,Маґг,Пхаґун",
    "BANGLADESH_MONTH_LIST": "Бойшакг,Джойштго,Ашарг,Срабон,Бгадро,Ашшін,Картік,"
                             "Оґрогайон,Поуш,Маґг,Пхалґун,Чойтро",
    "NEPAL_BS_MONTH_LIST": "Байсакг,Джестга,Ашадг,Шраван,Бгадра,Ашвін,Картік,"
                           "Манґсір,Поуш,Маґг,Пхалґун,Чайтра",
}

# --------------------------------------------------------------------------
# Рядки інтерфейсу (msg_strings_*.txt). Ключ -> українське значення.
# Відсутній ключ лишається англійським; --check друкує такі ключі.
# --------------------------------------------------------------------------
MSG = {
    # --- базові підписи
    "starts_at_str": "з", "ends_at_str": "до", "paadham_str": "Пада-",
    "kali_year_str": "Калі-рік", "vikrama_year_str": "Вікрама-рік",
    "saka_year_str": "Шака-рік", "place_str": "Місце", "latitude_str": "Широта",
    "longitude_str": "Довгота", "timezone_offset_str": "Зсув часу",
    "date_str": "Дата", "report_date_str": "Дата звіту", "vaaram_str": "День",
    "maasa_str": "Індійський місяць", "samvatsara_str": "Самватсара",
    "tithi_str": "Титхі", "nakshatra_str": "Накшатра", "raasi_str": "Раші",
    "raahu_kaalam_str": "Раху-калам", "kuligai_str": "Куліґай",
    "yamagandam_str": "Ямаґандам", "sunrise_str": "Схід Сонця",
    "sunset_str": "Захід Сонця", "moonrise_str": "Схід Місяця",
    "moonset_str": "Захід Місяця", "yogam_str": "Йоґа", "karanam_str": "Карана",
    "abhijit_str": "Абгіджіт", "dhurmuhurtham_str": "Дурмухурта",
    "ascendant_str": "Асцендентℒ", "ascendant_short_str": "Асцℒ",
    # --- варґи
    "hora_str": "Гора (D2)", "drekkanam_str": "Дреккана (D3)",
    "chaturthamsa_str": "Чатуртхамша (D4)", "panchamsa_str": "Панчамша (D5)",
    "shashthamsa_str": "Шаштхамша (D6)", "saptamsam_str": "Саптамша (D7)",
    "ashtamsa_str": "Аштамша (D8)", "navamsam_str": "Навамша (D9)",
    "dhasamsam_str": "Дашамша (D10)", "rudramsa_str": "Рудрамша (D11)",
    "dhwadamsam_str": "Двадашамша (D12)", "shodamsa_str": "Шодашамша (D16)",
    "vimsamsa_str": "Вімшамша (D20)", "chaturvimsamsa_str": "Чатурвімшамша (D24)",
    "nakshatramsa_str": "Накшатрамша (D27)", "thrisamsam_str": "Трімшамша (D30)",
    "khavedamsa_str": "Кхаведамша (D40)", "akshavedamsa_str": "Акшаведамша (D45)",
    "sashtiamsam_str": "Шаштіамша (D60)", "nava_navamsa_str": "Нава-Навамша (D81)",
    "ashtotharamsa_str": "Ашьтотхарамша (D108)",
    "dwadas_dwadasamsa_str": "Двадаша-Двадашамша (D144)",
    "nadiamsa_str": "Надіамша (D150)",
    "ayanamsam_str": "Айанамша:", "udhayathi_str": "Час удхая (сходу):",
    "year_str": "Рік", "month_str": "Місяць", "day_str": "День",
    "balance_str": "Залишок", "panchangam_str": "Календар",
    "dhasa_bhukthi_str": "Даша-бгукті", "dhasa_str": "Даша",
    "bhukthi_str": "Бгукті", "name_str": "Ім'я:", "date_of_birth_str": "Дата:",
    "time_of_birth_str": "Час:", "show_chart_str": "Показати карту",
    "save_pdf_str": "Зберегти PDF",
    "name_tooltip_str": "Введіть ім'я",
    "place_tooltip_str": "Введіть місце народження, назву країни",
    "latitude_tooltip_str": "Широта місця народження, точно: формат +/- xx.xxx",
    "longitude_tooltip_str": "Довгота місця народження, точно: формат +/- xx.xxx",
    "timezone_tooltip_str": "Зсув від Ґрінвіча, напр. -5.5 або 4.5",
    "dob_tooltip_str": "Дата народження у форматі РРРР,ММ,ДД<br>Для до н.е. — "
                       "від'ємні роки.<br>Дозволено: -13000 (до н.е.) … 16800 (н.е.)",
    "tob_tooltip_str": "Час народження у форматі ГГ:ХХ:СС; після полудня — 12+ годин",
    "ayanamsa_tooltip_str": "Виберіть режим айанамші зі списку",
    "language_tooltip_str": "Виберіть мову інтерфейсу",
    "compute_tooltip_str": "Оновити дані карти за вибраними параметрами",
    "savepdf_tooltip_str": "Зберегти гороскоп як PDF",
    # --- шлюбна сумісність
    "compatibility_str": "Шлюбна сумісність",
    "varna_match_str": "Варна-кута", "vasiya_match_str": "Вас'я-кута",
    "gana_match_str": "Ґана-кута", "tara_match_str": "Накшатра-кута",
    "yoni_match_str": "Йоні-кута", "adhipathi_match_str": "Адгіпаті-кута",
    "raasi_match_str": "Раші-кута", "naadi_match_str": "Наді-кута",
    "mahendra_match_str": "Махендра-кута", "vedha_match_str": "Ведха-кута",
    "rajju_match_str": "Радджу-кута",
    "sthree_dheerga_match_str": "Стрі-дгірґа-кута",
    "overall_match_str": "Загальна сумісність",
    "mahendra_tooltip_str": "Враховувати Махендра-куту",
    "vedha_tooltip_str": "Враховувати Ведха-куту",
    "rajju_tooltip_str": "Враховувати Радджу-куту",
    "sthree_dheerga_tooltip_str": "Враховувати Стрі-дгірґа-куту",
    "min_score_label_str": "Мінімальний бал",
    "min_score_tooltip_str": "Введіть мінімальний бал",
    # --- упаґрахи й аштакаварґа
    "upagraha_str": "Упаґрахи", "kaala_str": "Кала", "mrityu_str": "Мріт'ю",
    "artha_praharaka_str": "Артха-прахарака", "yama_ghantaka_str": "Яма-ґгантака",
    "gulika_str": "Ґуліка", "maandi_str": "Манді", "dhuma_str": "Дгума",
    "vyatipaata_str": "В'ятіпата", "parivesha_str": "Парівеша",
    "indrachaapa_str": "Індрачапа", "upaketu_str": "Упакету",
    "ashtaka_varga_str": "Аштакаварґа", "bav_str": "Бгінна-аштакаварґа",
    "sav_str": "Самудая-аштакаварґа", "pav_str": "Прастхара-аштакаварґа",
    "graha_pinda_str": "Ґраха-пінда", "raasi_pinda_str": "Раші-пінда",
    "shodhaya_pinda_str": "Шодгая-пінда", "trikona_str": "Трікона",
    "ekadhipathya_str": "Екадгіпат'я",
    # --- спеціальні лагни
    "special_lagnas_str": "Спеціальні лагни",
    "hora_lagna_str": "Гора-лагна", "hora_lagna_short_str": "ГЛ",
    "ghati_lagna_short_str": "ҐЛ", "ghati_lagna_str": "Ґгаті-лагна",
    "bhava_lagna_str": "Бгава-лагна", "bhava_lagna_short_str": "БЛ",
    "vighati_lagna_short_str": "ВЛ", "vighati_lagna_str": "Віґгаті-лагна",
    "sree_lagna_str": "Шрі-лагна", "sree_lagna_short_str": "ШЛ",
    "varnada_lagna_str": "Варнада-лагна", "varnada_lagna_short_str": "ВЛ",
    "pranapada_lagna_str": "Пранапада-лагна", "pranapada_lagna_short_str": "ПЛ",
    "indu_lagna_str": "Інду-лагна", "indu_lagna_short_str": "ІЛ",
    "bhrigu_bindhu_lagna_str": "Бгріґу-бінду-лагна",
    "bhrigu_bindhu_lagna_short_str": "ББ",
    "kunda_lagna_str": "Кунда-лагна", "kunda_lagna_short_str": "КЛ",
    # --- караки
    "karakas_str": "Караки", "atma_karaka_str": "Атма-карака",
    "atma_karaka_short_str": "АК", "amatya_karaka_str": "Амат'я-карака",
    "amatya_karaka_short_str": "АмК", "bhratri_karaka_str": "Бгратрі-карака",
    "bhratri_karaka_short_str": "БК", "maitri_karaka_str": "Майтрі-карака",
    "maitri_karaka_short_str": "МК", "pitri_karaka_str": "Пітрі-карака",
    "pitri_karaka_short_str": "ПіК", "putra_karaka_str": "Путра-карака",
    "putra_karaka_short_str": "ПуК", "jnaati_karaka_str": "Джнаті-карака",
    "jnaati_karaka_short_str": "ДжК", "data_karaka_str": "Дгата-карака",
    "data_karaka_short_str": "ДК",
    # --- загальні
    "yoga_str": "Йоґи", "description_str": "Опис:", "prediction_str": "Прогноз:",
    "graha_str": "Ґраха", "drishti_str": "Дрішті", "argala_str": "Арґала",
    "virodhargala_str": "Віродгарґала", "planet_str": "планета",
    "planets_str": "Планети", "house_str": "Дім", "houses_str": "Доми",
    "raasis_str": "Раші", "save_city_str": "Зберегти місто",
    "savecity_tooltip_str": "Зберегти місто у CSV-базу",
    "horoscope_str": "Гороскоп",
    "window_footer_title": "Copyright © Dr. Sundar Sundaresan, Open Astro "
                           "Technologies, USA.<br>Безкоштовно з "
                           "https://github.com/naturalstupid/PyJHora "
                           "Контакт: caranticmusicguru2015@gmail.com.",
    "window_title": "Hora Software",
    "gender_male_str": "Чоловіча", "gender_female_str": "Жіноча",
    "gender_transgender_str": "Трансгендер", "gender_no_preference_str": "Не вказано",
    # --- системи даш
    "chakra_str": "Чакра", "vimsottari_str": "Вімшоттарі",
    "rasi_bhukthi_vimsottari_str": "Раші-бгукті Вімшоттарі",
    "yoga_vimsottari_str": "Йоґа-Вімшоттарі", "ashtottari_str": "Ашттоттарі",
    "tithi_ashtottari_str": "Титхі-ашттоттарі", "narayana_str": "Нараяна",
    "kendraadhi_rasi_str": "Кендрадгі-раші", "sudasa_str": "Судаша",
    "drig_str": "Дріґ", "niryaana_str": "Нір'яна", "shoola_str": "Шула",
    "kalachakra_str": "Калачакра", "years_str": "Роки", "months_str": "Місяці",
    "60hrs_str": "Шашті-гора", "annual_str": "Варша-правеш",
    "monthly_str": "Маса-правеш", "60hourly_str": "Шашті-гора-правеш",
    "patyayini_str": "Пат'яїні", "mudda_str": "Варша-Вімшоттарі",
    "varsha_narayana_str": "Варша-Нараяна",
    "varsha_vimsottari_str": "Варша-Вімшоттарі",
    "raja_yoga_pairs": "Пари раджа-йоґ:",
    # --- арудхи
    "arudhas_str": "Арудхи", "bhava_arudha_a1_str": "Арудха-лагна",
    "bhava_arudha_a2_str": "Дганарудха", "bhava_arudha_a3_str": "Бгратрурудха",
    "bhava_arudha_a4_str": "Матрі-пада", "bhava_arudha_a5_str": "Мантра-пада",
    "bhava_arudha_a6_str": "Роґа-пада", "bhava_arudha_a7_str": "Дара-пада",
    "bhava_arudha_a8_str": "Мріт'ю-пада", "bhava_arudha_a9_str": "Бгаґ'я-пада",
    "bhava_arudha_a10_str": "Карма-пада", "bhava_arudha_a11_str": "Лабга-пада",
    "bhava_arudha_a12_str": "Упапада-лагна",
    "sun_arudha": "Арудха Сонця", "moon_arudha": "Арудха Місяця",
    "mars_arudha": "Арудха Марса", "mercury_arudha": "Арудха Меркурія",
    "jupiter_arudha": "Арудха Юпітера", "venus_arudha": "Арудха Венери",
    "saturn_arudha": "Арудха Сатурна", "rahu_arudha": "Арудха Раху",
    "ketu_arudha": "Арудха Кету",
    "bhava_graha_arudha_str": "Бгава-ґраха-арудха",
    "bhava_arudha_str": "Бгава-арудха", "graha_arudha_str": "Ґраха-арудха",
    # --- сили
    "vimsopaka_bala_str": "Варґа-амша-вімшопака-бала",
    "shadvarga_bala_str": "Шад-варґа", "sapthavarga_bala_str": "Сапта-варґа",
    "dhasavarga_bala_str": "Даша-варґа",
    "shodhasavarga_bala_str": "Шодаша-варґа",
    "vimsopaka_score_str": "Вімшопака-бала",
    "harsha_pancha_dwadhasa_vargeeya_bala_str": "Харша-панча-двадаша-варґія-бала",
    "harsha_bala_str": "Харша-бала", "pancha_vargeeya_bala_str": "Панча-варґія-бала",
    "dwadhasa_vargeeya_bala_str": "Двадаша-варґія-бала",
    "yogini_str": "Йоґіні", "tithi_yogini_str": "Титхі-йоґіні",
    "shodasottari_str": "Шодашоттарі", "dwadasottari_str": "Двадашоттарі",
    "dwisatpathi_str": "Двісатпаті", "panchottari_str": "Панчоттарі",
    "satabdika_str": "Шатабдіка",
    "chaturaaseeti_sama_str": "Чатурашіті-сама",
    "karana_chaturaaseethi_sama_str": "Карана-чатурашіті-сама",
    "shashtisama_str": "Шашті-сама", "shastihayani_str": "Шашті-сама",
    "shattrimsa_sama_str": "Шаттрімша-сама", "chara_str": "Чара",
    "kendraadhi_karaka_str": "Карака-кендрадгі",
    "lagnamsaka_str": "Лагнамшака", "padhanadhamsa_str": "Паданадгамша",
    "sthira_str": "Стхіра", "naisargika_str": "Найсарґіка", "tara_str": "Тара",
    "tara_lagna_str": "Тара-лагна", "mandooka_str": "Мандука",
    "karaka_str": "Карака", "brahma_str": "Брагма", "varnada_str": "Варнада",
    "yogardha_str": "Йоґардха", "navamsa_str": "Навамша",
    "paryaaya_str": "Пар'яя",
    "sthaana_bala_str": "Сила положення",
    "kaala_bala_str": "Сила часу", "dig_bala_str": "Сила напрямку",
    "chesta_bala_str": "Сила руху", "naisargika_bala_str": "Природна сила",
    "drik_bala_str": "Сила аспектів", "shad_bala_str": "Шад-бала",
    "shad_bala_rupas_str": "Шад-бала (рупи)",
    "shad_bala_strength_str": "Шад-бала (сила)",
    "bhava_bala_str": "Бгава-бала", "bhava_bala_rupas_str": "Бгава-бала (рупи)",
    "bhava_bala_strength_str": "Бгава-бала (сила)",
    "calculation_type_str": "Тип розрахунку:",
    "drik_panchang_str": "Дріґ", "ss_panchang_str": "Сур'я-Сіддганта",
    "adhika_maasa_str": "(Адгіка)",
    "lunar_year_month_str": "Місячний рік/місяць:",
    "tamil_month_str": "Сонячний місяць:", "nija_month_str": "(Ніджа)",
    "kala_sarpa_dosha_str": "Кала-сарпа-доша",
    "manglik_dosha_str": "Манґлік-доша",
    "no_mars_dosha_str": "У цій карті немає Манґлік/Марс-доші.",
    "yes_mars_dosha_str": "У цій карті є Манґлік/Марс-доша.",
    "dosha_str": "Доша", "pitru_dosha_str": "Пітру-доша",
    "general_prediction_str": "Загальні прогнози",
    "general_prediction_caution": "Ці прогнози — витяги з книги Б. В. Рамана "
                                  "«How to judge Horoscope». Вони загальні. Точний "
                                  "характер результату слід визначати з урахуванням "
                                  "гідностей і сили планет та домів.",
    "janma_rasi_str": "Джанма-раші",
    "guru_chandala_dosha_str": "Ґуру-чантала-доша",
    "guru_stronger_than_rahu": "У вашій карті Юпітер сильніший за Раху — це "
                               "Ґуру-чантала-йоґа.",
    "guru_stronger_than_ketu": "У вашій карті Юпітер сильніший за Кету — це "
                               "Ґуру-чантала-йоґа.",
    "ganda_moola_dosha_str": "Ґанда-мула-доша",
    "kalathra_dosha_str": "Калатра-доша", "ghata_dosha_str": "Ґгата-доша",
    "shrapit_dosha_str": "Шрапіт-доша",
    "sphuta_str": "Спхута", "tri_sphuta_str": "Трі", "tri_sphuta_short_str": "Трі",
    "chatur_sphuta_str": "Чатур", "chatur_sphuta_short_str": "Ча",
    "pancha_sphuta_str": "Панча", "pancha_sphuta_short_str": "Пан",
    "prana_sphuta_str": "Прана", "prana_sphuta_short_str": "Пра",
    "deha_sphuta_str": "Деха", "deha_sphuta_short_str": "Дех",
    "mrityu_sphuta_str": "Мріт'ю", "mrityu_sphuta_short_str": "Мрі",
    "sookshma_tri_sphuta_str": "Сукшма-трі",
    "sookshma_tri_sphuta_short_str": "Скт",
    "beeja_sphuta_str": "Біджа", "beeja_sphuta_short_str": "Бідж",
    "kshetra_sphuta_str": "Кшетра", "kshetra_sphuta_short_str": "Кш",
    "tithi_sphuta_str": "Титхі", "tithi_sphuta_short_str": "Тіт",
    "yoga_sphuta_str": "Йоґа", "yoga_sphuta_short_str": "Йґа",
    "yogi_sphuta_str": "Йоґі", "yogi_sphuta_short_str": "Йґі",
    "avayogi_sphuta_str": "Авайоґі", "avayogi_sphuta_short_str": "Ава",
    "rahu_tithi_sphuta_str": "Раху-титхі",
    "rahu_tithi_sphuta_short_str": "Рах",
    "remaining_str": "Лишилось", "tithi_pravesha_str": "Титхі-правеш",
    "birth_str": "Джанма",
    # --- наступний блок (денні/транзитні вкладки)
    "present_str": "Сьогодні", "customized_str": "Вибір",
    "before_str": "До", "after_str": "Після",
    "planetary_conjunctions_str": "Планетні з'єднання",
    "compute_str": "Розрахувати", "accept_str": "Прийняти",
    "cancel_str": "Скасувати", "current_date_str": "Поточна дата:",
    "planet_separation_angle_list": "з'єднання,2-й,3-й,Квадрант (4-й),Трігон (5-й),"
                                    "6-й,Опозиція (самасаптака),8-й,Трігон (9-й),"
                                    "Квадрант (10-й),11-й,12-й",
    "maandi_short_str": "Мд", "planet_transit_str": "Транзит планет",
    "vakra_gathi_change_str": "Зміна вакра-ґаті",
    "prenatal_time_str": "Час зачаття",
    "south_indian_str": "Південноіндійська",
    "south_indian_irregular_str": "Південноіндійська (проти годинникової)",
    "north_indian_str": "Північноіндійська",
    "east_indian_str": "Східноіндійська",
    "east_indian_noframe_str": "Східноіндійська (без рамки)",
    "western_str": "Західна", "sudarsana_chakra_str": "Сударшана-чакра",
    "english_str": "Англійська", "hindi_str": "Гінді",
    "kannada_str": "Каннада", "tamil_str": "Тамільська",
    "telugu_str": "Телугу", "malayalam_str": "Малаялам",
    "ukrainian_str": "Українська",
    "pradosham_str": "Прадошам", "sankranti_str": "Санкранті",
    "amavasya_str": "Молодик", "pournami_str": "Повня",
    "ekadhashi_str": "Екадаші", "sashti_str": "Шаштхі",
    "sankatahara_chathurthi_str": "Санкатахара-чатуртхі",
    "vinayaka_chathurthi_str": "Вінаяка-чатуртхі",
    "shivarathri_str": "Шіваратрі",
    "chandra_dharshan_str": "Чандра-даршан",
    "moondraam_pirai_str": "Третя фаза Місяця",
    "srartha_str": "Шрартха", "ashtaka_str": "Аштака",
    "manvaadhi_str": "Манвадгі", "yugadhi_str": "Юґадгі",
    "mahalaya_paksha_str": "Магалая-пакша", "vrathas_str": "Врати",
    "retrograde_as_seen_from_earth_str_1": "як видно із Землі",
    "retrograde_as_seen_from_earth_str_2": "ретроградний",
    "earth_str": "Земля", "buddhi_gathi_str": "Буддгі-ґаті",
    "sandhya_str": "Сандг'я", "pachaka_str": "Пачака", "aayu_str": "Аю",
    "pinda_str": "Пінда", "nisarga_str": "Нісарґа", "amsa_str": "Амша",
    "dawn_time_str": "Світанок", "day_time_str": "День",
    "dusk_time_str": "Сутінки", "night_time_str": "Ніч",
    "bhaava_str": "Бгава", "middle_str": "Середина",
    "amsa_ruler_str": "Володарі амш",
    "vaiseshikamsa_bala_str": "Варґа-амша-вайшешикамша-бала",
    "vaiseshikamsa_score_str": "Вімшопака-бала",
    "saptharishi_nakshathra_str": "Саптаріші-накшатра",
    "options_str": "Параметри", "pindayu_str": "Піндаю",
    "nisargayu_str": "Нісарґаю", "amsayu_str": "Амшаю",
    "aayu_dhasa_option_str": "Аю-даша має три типи: піндаю, нісарґаю, амшаю<br>"
                             "Можна змусити один із типів АБО вибрати «Немає», щоб "
                             "тип визначався за картою",
    "nisargika_dhasa_option1_str": "Найсарґіка має такі варіанти антардаш:",
    "nisargika_dhasa_option2_str": "У володаря махадаші немає антардаші "
                                   "(антардаші — планети, крім володаря махадаші)",
    "nisargika_dhasa_option3_str": "Планети в 3-му і 10-му від володаря даші не "
                                   "мають антардаші.",
    "nisargika_dhasa_option4_str": "Планети в 2-му, 6-му, 11-му і 12-му від "
                                   "володаря даші не мають антардаші.",
    "tara_dhasa_option1_str": "Парашара й Санджай Рат дають різний порядок даш:",
    "tara_dhasa_option2_str": "1 - метод Санджая Рата, порядок 5,1,8,6,4,3,7,2,0",
    "tara_dhasa_option3_str": "2 - метод Парашари, порядок 5,0,1,2,7,4,6,3,8",
    "rbv_dhasa_option_str": "Варіант раші-бгукті",
    "tithi_index_option_str": "Виберіть титхі як початкову",
    "tribhagi_option_str": "Використати трибгаґі-варіант",
    "seed_star_option_str": "Виберіть накшатру як початкову",
    "dhasa_start_option_str": "Початок накшатра-даші",
    "moon_start_option1_str": "Точка відліку накшатра-даші від Місяця "
                               "(Місяць, Кшема, Утпанна, Адгана).",
    "moon_start_option2_str": "1 - Місяць",
    "moon_start_option3_str": "4 - Кшема (4-та накшатра від Місяця)",
    "moon_start_option4_str": "5 - Утпанна (5-та накшатра від Місяця)",
    "moon_start_option5_str": "8 - Адгана (8-ма накшатра від Місяця)",
    "ant_dhasa_option_str": "Виберіть порядок антардаш:",
    "ant_dhasa_option1_str": "Від володаря даші вперед",
    "ant_dhasa_option2_str": "Від володаря даші назад",
    "ant_dhasa_option3_str": "Від наступного володаря вперед",
    "ant_dhasa_option4_str": "Від наступного володаря назад",
    "ant_dhasa_option5_str": "Від попереднього володаря вперед",
    "ant_dhasa_option6_str": "Від попереднього володаря назад",
    "varga_option_str": "Виберіть варґу/дробову карту:",
    "janma_tithi_str": "Джанма-титхі", "dhana_tithi_str": "Дгана-титхі",
    "bhrartri_tithi_str": "Бгратрі-титхі", "matri_tithi_str": "Матрі-титхі",
    "putra_tithi_str": "Путра-титхі", "satru_tithi_str": "Шатру-титхі",
    "kalatra_tithi_str": "Калатра-титхі", "mrutyu_tithi_str": "Мріт'ю-титхі",
    "bhagya_tithi_str": "Бгаґ'я-титхі", "karma_tithi_str": "Карма-титхі",
    "laabha_tithi_str": "Лабга-титхі", "vyaya_tithi_str": "В'яя-титхі",
    # --- варіанти дробових карт
    "d2_option1_str": "1 - Гора Парашари з паріврітті та реверсом парних "
                      "(Ума-Шамбгу), тут метод PVR",
    "d2_option2_str": "2 - Традиційна Парашара (лише Лев і Рак)",
    "d2_option3_str": "3 - Метод Рамана (1-й/11-й, день/ніч)",
    "d2_option4_str": "4 - Паріврітті-двая (біциклічна гора)",
    "d2_option5_str": "5 - Гора Кашінатхи",
    "d2_option6_str": "6 - Метод Соманатхи (паріврітті почергово)",
    "d3_option1_str": "1 - Традиційна Парашара",
    "d3_option2_str": "2 - Паріврітті-трая",
    "d3_option3_str": "3 - Метод Соманатхи (паріврітті почергово)",
    "d3_option4_str": "4 - Джаґанатха",
    "d3_option5_str": "5 - Паріврітті Парашари з реверсом парних (Ума-Шамбгу)",
    "d4_option1_str": "1 - Традиційна Парашара",
    "d4_option2_str": "2 - Паріврітті циклічне",
    "d4_option3_str": "3 - Паріврітті з реверсом парних",
    "d4_option4_str": "4 - Паріврітті почергово (Соманатха)",
    "d5_option1_str": "1 - Традиційна Парашара",
    "d5_option2_str": "2 - Паріврітті циклічне",
    "d5_option3_str": "3 - Паріврітті з реверсом парних",
    "d5_option4_str": "4 - Паріврітті почергово (Соманатха)",
    "d6_option1_str": "1 - Традиційна Парашара",
    "d6_option2_str": "2 - Паріврітті циклічне",
    "d6_option3_str": "3 - Паріврітті з реверсом парних",
    "d6_option4_str": "4 - Паріврітті почергово (Соманатха)",
    "d7_option1_str": "1 - Традиційна Парашара (парні — від 7-го вперед)",
    "d7_option2_str": "2 - Традиційна Парашара (парні — від 7-го назад)",
    "d7_option3_str": "3 - Традиційна Парашара (реверс парних, кінець у 7-му)",
    "d7_option4_str": "4 - Паріврітті циклічне",
    "d7_option5_str": "5 - Паріврітті з реверсом парних",
    "d7_option6_str": "6 - Паріврітті почергово (Соманатха)",
    "d8_option1_str": "1 - Традиційна Парашара",
    "d8_option2_str": "2 - Паріврітті циклічне",
    "d8_option3_str": "3 - Паріврітті з реверсом парних",
    "d8_option4_str": "4 - Паріврітті почергово (Соманатха)",
    "d9_option1_str": "1 - Традиційна Парашара",
    "d9_option2_str": "2 - Навамша Парашари з реверсом парних (уніформна "
                      "Крішна-Мішра-навамша)",
    "d9_option3_str": "3 - Калачакра-навамша",
    "d9_option4_str": "4 - Крішна-Мішра-навамша Ранґачар'ї / наді-навамша "
                      "Санджая Рата",
    "d9_option5_str": "5 - Паріврітті циклічне",
    "d9_option6_str": "6 - Паріврітті почергово (Соманатха)",
    "d10_option1_str": "1 - Традиційна Парашара (від 9-го вперед)",
    "d10_option2_str": "2 - Парашара, парні (від 9-го назад)",
    "d10_option3_str": "3 - Парашара, парні (від реверсного 9-го назад)",
    "d10_option4_str": "4 - Паріврітті циклічне (Оджга)",
    "d10_option5_str": "5 - Паріврітті з реверсом парних",
    "d10_option6_str": "6 - Паріврітті почергово (Соманатха)",
    "d11_option1_str": "1 - Традиційна Парашара (Санджай Рат)",
    "d11_option2_str": "2 - Б. В. Раман (екадашамша, антизодіакальна)",
    "d11_option3_str": "3 - Паріврітті циклічне",
    "d11_option4_str": "4 - Паріврітті з реверсом парних",
    "d11_option5_str": "5 - Паріврітті почергово (Соманатха)",
    "d12_option1_str": "1 - Традиційна Парашара",
    "d12_option2_str": "2 - Традиційна Парашара з реверсом парних",
    "d12_option3_str": "3 - Паріврітті циклічне",
    "d12_option4_str": "4 - Паріврітті з реверсом парних",
    "d12_option5_str": "5 - Паріврітті почергово (Соманатха)",
    "d16_option1_str": "1 - Традиційна Парашара",
    "d16_option2_str": "2 - Традиційна Парашара з реверсом парних",
    "d16_option3_str": "3 - Паріврітті циклічне",
    "d16_option4_str": "4 - Паріврітті почергово (Соманатха)",
    "d20_option1_str": "1 - Традиційна Парашара",
    "d20_option2_str": "2 - Традиційна Парашара з реверсом парних",
    "d20_option3_str": "3 - Паріврітті циклічне",
    "d20_option4_str": "4 - Паріврітті почергово (Соманатха)",
    "d24_option1_str": "1 - Традиційна сіддгамша Парашари (непарні Лев-Рак, "
                       "парні Рак-Близнюки)",
    "d24_option2_str": "2 - Парашара з реверсом парних (непарні Лев-Рак, парні Рак-Лев)",
    "d24_option3_str": "3 - Сіддгамша Парашари з подвійним реверсом парних",
    "d27_option1_str": "1 - Традиційна Парашара",
    "d27_option2_str": "2 - Традиційна Парашара з реверсом парних",
    "d27_option3_str": "3 - Паріврітті почергово (Соманатха)",
    "d30_option1_str": "1 - Традиційна Парашара",
    "d30_option2_str": "2 - Паріврітті циклічна трімшамша",
    "d30_option3_str": "3 - Трімшамша за зразком шаштіамші",
    "d30_option4_str": "4 - Паріврітті з реверсом парних",
    "d30_option5_str": "5 - Паріврітті почергово (Соманатха)",
    "d40_option1_str": "1 - Традиційна Парашара",
    "d40_option2_str": "2 - Паріврітті циклічна кхаведамша",
    "d40_option3_str": "3 - Паріврітті кхаведамша з реверсом парних",
    "d40_option4_str": "4 - Паріврітті почергово (Соманатха)",
    "d45_option1_str": "1 - Традиційна Парашара",
    "d45_option2_str": "2 - Паріврітті циклічна акшаведамша",
    "d45_option3_str": "3 - Паріврітті акшаведамша з реверсом парних",
    "d45_option4_str": "4 - Паріврітті почергово (Соманатха)",
    "d60_option1_str": "1 - Традиційна шаштіамша Парашари (від знака)",
    "d60_option2_str": "2 - Шаштіамша Парашари (від Меші) — те саме, що "
                       "паріврітті циклічне",
    "d60_option3_str": "3 - Шаштіамша Парашари з реверсом парних (від Меші)",
    "d60_option4_str": "4 - Шаштіамша Парашари з реверсом парних (від знака)",
    "d81_option1_str": "1 - Традиційна Парашара (паріврітті циклічне)",
    "d81_option2_str": "2 - Паріврітті з реверсом парних",
    "d81_option3_str": "3 - Паріврітті почергово (Соманатха)",
    "d108_option1_str": "1 - Традиційна Парашара",
    "d108_option2_str": "2 - Паріврітті циклічне",
    "d108_option3_str": "3 - Паріврітті з реверсом парних",
    "d108_option4_str": "4 - Паріврітті почергово (Соманатха)",
    "d144_option1_str": "1 - Традиційна Парашара",
    "d144_option2_str": "2 - Паріврітті циклічне",
    "d144_option3_str": "3 - Паріврітті з реверсом парних",
    "d144_option4_str": "4 - Паріврітті почергово (Соманатха)",
    "d150_option1_str": "1 - Уніформна D150, власний знак за базу, вперед для всіх",
    "d150_option2_str": "2 - Неуніформна Чандра-кала-наді: рухомі Меша, фіксовані "
                        "Врішабга (назад), подвійні Мітхуна",
    "d150_option3_str": "3 - Уніформна D150: рухомі Меша, фіксовані Врішабга "
                        "(вперед), подвійні Мітхуна",
    "d150_option4_str": "4 - Неперервне циклічне паріврітті",
    "d150_option5_str": "5 - Рухомі від Меші (вперед), фіксовані від Врішабги "
                        "(назад), подвійні від Мітхуни (вперед)",
    "d150_option6_str": "6 - Рухомі від Меші (вперед), фіксовані від Врішчіки "
                        "(назад), подвійні від Дхану (вперед)",
    "d150_option7_str": "7 - Рухомі від Меші (вперед), фіксовані від Сімхи "
                        "(назад), подвійні від Дхану (вперед)",
    "d150_option8_str": "8 - Рухомі від знака (вперед), фіксовані від знака "
                        "(назад), подвійні від знака (вперед)",
    "choose_varga_chart_method_str": "Виберіть метод варґа-кундалі",
    "custom_varga_kundali_str": "Довільна кундалі (Dn)",
    "dn_custom_varga_number_str": "Номер довільної варґи",
    "dn_custom_cyclic_str": "Циклічний/паріврітті варіант",
    "dn_custom_non_cyclic_str": "Нециклічний варіант (діють параметри):",
    "dn_select_base_option_str": "Виберіть базу для відображення N поділів раші",
    "dn_mapping_starts_from_str": "Відображення поділів починається:",
    "dn_custom_option0_str": "0 - від бази для всіх знаків",
    "dn_custom_option1_str": "1 - 1-й/7-й від бази, якщо раші непарна/парна",
    "dn_custom_option2_str": "2 - 1-й/9-й від бази, якщо раші непарна/парна",
    "dn_custom_option3_str": "3 - 1-й/5-й від бази, якщо раші непарна/парна",
    "dn_custom_option4_str": "4 - 1-й/11-й від бази, якщо раші непарна/парна",
    "dn_custom_option5_str": "5 - 1-й/3-й від бази, якщо раші непарна/парна",
    "dn_custom_option6_str": "6 - 1-й/5-й/9-й від бази для рухомих/фіксованих/"
                             "подвійних",
    "dn_custom_option7_str": "7 - 1-й/9-й/5-й від бази для рухомих/фіксованих/"
                             "подвійних",
    "dn_custom_option8_str": "8 - 1-й/4-й/7-й/10-й від бази для вогонь/земля/"
                             "повітря/вода",
    "dn_custom_option9_str": "9 - 1-й/10-й/7-й/4-й від бази для вогонь/земля/"
                             "повітря/вода",
    "dn_custom_count_from_end_of_sign_str": "Відлічувати N поділів від кінця "
                                            "знака, якщо знак парний",
    "mixed_varga_kundali_str": "Змішана дробова кундалі (Dm × Dn)",
    "mixed_varga_str1": "Взяти цю Dm як базову варґа-кундалі",
    "mixed_varga_str2": "Взяти цю кундалі як раші й знайти в ній Dn",
    # --- короткі позначення упаґрах
    "kaala_short_str": "Кл", "mrityu_short_str": "Мр",
    "artha_praharaka_short_str": "Ап", "yama_ghantaka_short_str": "Яґ",
    "gulika_short_str": "Ґк", "dhuma_short_str": "Дг",
    "vyatipaata_short_str": "Вп", "parivesha_short_str": "Пв",
    "indrachaapa_short_str": "Іч", "upaketu_short_str": "Ук",
    # --- чакри-доми
    "baahya_str": "Зовнішнє", "sthamba_str": "Стовп",
    "durgantara_str": "Внутрішнє", "praakaara_str": "Стіна",
    "kota_str": "Кота", "kota_swami_str": "Кота-свамі",
    "kota_paala_str": "Кота-пала", "sarvatobadra_str": "Сарватобадра",
    "surya_kalanala_str": "Сур'я-каланала",
    "chandra_kalanala_str": "Чандра-каланала", "tripataki_str": "Тріпатакі",
    "kaala_chakra_southeast_str": "ПдСх: Аґні (процвітання)",
    "kaala_chakra_east_str": "Сх: Індра (влада)",
    "kaala_chakra_northeast_str": "ПнСх: Ішана (благословення богів)",
    "kaala_chakra_north_str": "Пн: Кубера (багатство)",
    "kaala_chakra_northwest_str": "ПнЗх: Ваю (мандри)",
    "kaala_chakra_west_str": "Зх: Варуна (страждання, чужина)",
    "kaala_chakra_southwest_str": "ПдЗх: Нірріті (прокляття богів)",
    "kaala_chakra_south_str": "Пд: Яма (смерть)",
    # --- прашна
    "prasna_lagna_str": "Прашна-лагна", "prasna_lagna_short_str": "Пр.Л",
    "prasna_label_str": "Введіть значення", "random_number_str": "Випадково",
    "naadi_str": "Наді",
    "prasna_replace_lagna_label1_str": "Показати прашна-лагну як окрему планету",
    "prasna_replace_lagna_label2_str": "Замінити лагну на прашна-лагну",
    # --- володарі
    "lord_str": "Адгіпаті", "nakshatra_lord_str": "Володар накшатри",
    "antara_lord_str": "Антара-адгіпаті",
    "prathyanthara_lord_str": "Прат'янтара-адгіпаті",
    "sookshma_lord_str": "Сукшма-адгіпаті",
    "praana_lord_str": "Прана-адгіпаті", "deha_lord_str": "Деха-адгіпаті",
    "number_str": "Номер",
    "pancha_shalaka_str": "Панча-шалака",
    "saptha_shalaka_str": "Сапта-шалака / Раху-каланала",
    "saptha_nadi_str": "Сапта-наді",
    "prachanda_str": "Прачанда<br>вітряно<br>без дощу",
    "pawan_str": "Паван<br>вітряно<br>дощ",
    "dahan_str": "Дахан<br>спека<br>сухо",
    "soumya_str": "Саум'я<br>вітряно<br>мало дощу",
    "neera_str": "Ніра<br>хмарно<br>без дощу",
    "jala_str": "Джала<br>рясні дощі",
    "amrit_str": "Амріт<br>надмірні дощі",
    # --- сахами
    "saham_str": "Сахам", "punya_saham_str": "Пун'я",
    "punya_saham_short_str": "Пн", "vidya_saham_str": "Від'я",
    "vidya_saham_short_str": "Вд", "yasas_saham_str": "Яшас",
    "yasas_saham_short_str": "Яш", "mitra_saham_str": "Мітра",
    "mitra_saham_short_str": "Мт", "mahatmaya_saham_str": "Махатм'я",
    "mahatmaya_saham_short_str": "Мх", "asha_saham_str": "Аша",
    "asha_saham_short_str": "Аш", "samartha_saham_str": "Самартха",
    "samartha_saham_short_str": "См", "bhratri_saham_str": "Бгратрі",
    "bhratri_saham_short_str": "Бг", "gaurava_saham_str": "Ґаурава",
    "gaurava_saham_short_str": "Ґв", "pithri_saham_str": "Пітрі",
    "pithri_saham_short_str": "Пі", "rajya_saham_str": "Радж'я",
    "rajya_saham_short_str": "Рдж", "maathri_saham_str": "Матрі",
    "maathri_saham_short_str": "Ма", "puthra_saham_str": "Путра",
    "puthra_saham_short_str": "Пу", "jeeva_saham_str": "Джіва",
    "jeeva_saham_short_str": "Джв", "karma_saham_str": "Карма",
    "karma_saham_short_str": "Км", "roga_saham_str": "Роґа",
    "roga_saham_short_str": "Рґ", "kali_saham_str": "Калі",
    "kali_saham_short_str": "Кл", "sastra_saham_str": "Шастра",
    "sastra_saham_short_str": "Шс", "bandhu_saham_str": "Бандгу",
    "bandhu_saham_short_str": "Бд", "mrithyu_saham_str": "Мріт'ю",
    "mrithyu_saham_short_str": "Мр", "paradesa_saham_str": "Парадеша",
    "paradesa_saham_short_str": "Пс", "artha_saham_str": "Артха",
    "artha_saham_short_str": "Ар", "paradara_saham_str": "Парадара",
    "paradara_saham_short_str": "Пд", "vanika_saham_str": "Ваніка",
    "vanika_saham_short_str": "Вк", "karyasiddhi_saham_str": "Кар'ясіддгі",
    "karyasiddhi_saham_short_str": "Кс", "vivaha_saham_str": "Віваха",
    "vivaha_saham_short_str": "Вв", "santapa_saham_str": "Сантапа",
    "santapa_saham_short_str": "Сн", "sraddha_saham_str": "Шраддга",
    "sraddha_saham_short_str": "Шр", "preethi_saham_str": "Пріті",
    "preethi_saham_short_str": "Пр", "jadya_saham_str": "Джад'я",
    "jadya_saham_short_str": "Дж", "vyaapaara_saham_str": "В'япара",
    "vyaapaara_saham_short_str": "Вп", "sathru_saham_str": "Шатру",
    "sathru_saham_short_str": "Шт", "jalapatna_saham_str": "Джалапатна",
    "jalapatna_saham_short_str": "Джп", "bandhana_saham_str": "Бандгана",
    "bandhana_saham_short_str": "Бнд", "apamrithyu_saham_str": "Апамріт'ю",
    "apamrithyu_saham_short_str": "Ам", "laabha_saham_str": "Лабга",
    "laabha_saham_short_str": "Лб",
    "paachakaadi_sambhandha_str": "Зв'язок пачакаді",
    "paachaka_str": "Пачака", "bodhaka_str": "Бодгака",
    "kaaraka_str": "Карака", "vedhaka_str": "Ведгака",
    "inimical_str": "ворожий", "rudra_str": "Рудра",
    "maheshwara_str": "Магешвара", "trishoola_str": "Трішула",
    "sahayogi_str": "Сахайоґі",
    "speed_str": "Швидкість", "distance_str": "Відстань",
    "information_str": "Інформація",
    "pushkara_amsa_str": "Пушкара-амша",
    "pushkara_bhaga_str": "Пушкара-бгаґа",
    "combustion_str": "Згорання", "graha_yudh_str": "Ґраха-юдга",
    "bhed_yuti_str": "Бгед-йуті", "ullekh_yuti_str": "Уллех-йуті",
    "apasavya_yuti_str": "Апасав'я-йуті",
    "anshumardan_yuti_str": "Аншумардан-йуті",
    "mrityu_bhaga_str": "Мріт'ю-бгаґа",
    "planet_aspects_relations_str": "Список аспектів і відносин планет",
    "uchcha_str": "Учча", "moolatrikona_str": "Мулатрікона",
    "adhimitra_str": "Адгімітра", "mithra_str": "Мітра",
    "sathru_str": "Шатру", "adhisathru_str": "адгі-шатру",
    "swagraha_str": "Сваґраха", "sama_str": "Сама", "neecha_str": "Ніча",
    "marana_karaka_sthana_str": "Марана-карака-стхана",
    "next_str": "Далі", "previous_str": "Назад", "entry_str": "Вхід",
    "lattha_star_str": "Латтха-накшатра", "naadiamsha_str": "Наді-амша",
    "ayudha_str": "Аюдга", "paasa_str": "Паша", "nigala_str": "Ніґала",
    "sarpa_str": "Сарпа", "pakshi_str": "Пакші",
    "chatushpaada_str": "Чатушпада",
    "sathyanarayana_puja_str": "Сат'янараяна-пуджа",
    "durgashtami_str": "Дурґаштами", "kaalashtami_str": "Калаштами",
    "sahasra_chandrodhayam_str": "Сахасра-чандродаям",
    "pancha_pakshi_sastra_str": "Панча-пакші-шастра",
    "nakshathra_pakshi_str": "Накшатра-пакші",
    "padu_pakshi_str": "Паду-пакші",
    "bharana_pakshi_str": "Бгарана-пакші",
    "vulture_str": "Шуліка", "owl_str": "Сова", "crow_str": "Ворона",
    "cock_str": "Півень", "peacock_str": "Павич",
    "ruling_str": "Панування", "sleeping_str": "Сон",
    "dying_str": "Смерть", "eating_str": "Їжа", "walking_str": "Хода",
    "same_str": "Однакове", "friend_str": "Друг", "enemy_str": "Ворог",
    "bad_str": "Погано", "very_bad_str": "Дуже погано",
    "average_str": "Середньо", "good_str": "Добре",
    "very_good_str": "Дуже добре", "relation_str": "Відношення",
    "hours_str": "Години", "minutes_str": "Хвилини",
    "main_bird_str": "Головний птах", "sub_bird_str": "Підлеглий птах",
    "duration_str": "Тривалість", "power_str": "Сила",
    "effect_str": "Ефект", "rating_str": "Оцінка",
    "main_activity_str": "Головна дія", "sub_activity_str": "Підлегла дія",
    "gauri_choghadiya_str": "Ґаурі-чоґадія",
    "gc_udvega_str": "Удвеґа (погано)", "gc_chara_str": "Чара (добре)",
    "gc_laabha_str": "Лабга (добре)", "gc_amrit_str": "Амріт (добре)",
    "gc_kaala_str": "Кала (погано)", "gc_shubha_str": "Шубга (добре)",
    "gc_roga_str": "Роґа (погано)",
    "daytime_str": "День", "nighttime_str": "Ніч",
    "amritha_gadiya_str": "Амріта-ґадія",
    "varjyam_str": "Вардж'ям (т'ядж'ям)",
    "ay_anand_str": "Ананд (самопідтвердження)",
    "ay_kaal_str": "Кал (смерть)",
    "ay_dhumra_str": "Дгумра (сум)",
    "ay_prajapathi_str": "Праджапаті (удача)",
    "ay_soumya_str": "Саум'я (удача)",
    "ay_dhwanksha_str": "Дгванкша (втрата багатства)",
    "ay_dhwaja_str": "Дгваджа (удача)",
    "ay_shreevathsa_str": "Шріватса (щастя)",
    "ay_vajra_str": "Ваджра (погіршення)",
    "ay_mudgar_str": "Мудґар (втрата багатства)",
    "ay_chathra_str": "Чатра (раджа-йоґа)",
    "ay_mithra_str": "Мітра (підтвердження)",
    "ay_mansa_str": "Манса (удача)",
    "ay_padhma_str": "Падма (прибуток)",
    "ay_lumbkak_str": "Лумбгак (втрата багатства)",
    "ay_uthpath_str": "Утпат (смерть)",
    "ay_mrithyu_str": "Мріт'ю (смерть)",
    "ay_kaan_str": "Кан (занепокоєння)",
    "ay_siddhi_str": "Сіддгі (успіх у справах)",
    "ay_shubha_str": "Шубга (добробут)",
    "ay_amruth_str": "Амріт (раджа-йоґа)",
    "ay_musal_str": "Мусал (втрата багатства)",
    "ay_gada_str": "Ґада (погіршення)",
    "ay_maathanga_str": "Матанґа (важкі зусилля)",
    "ay_raakshasa_str": "Ракшаса (народження дітей)",
    "ay_chara_str": "Чара (успіх у справах)",
    "ay_sthira_str": "Стхіра (дім)",
    "ay_vrudh_str": "Врудг (шлюб)",
    "anandhaadhi_yoga_str": "Анандаді-йоґа",
    "day_length_str": "Тривалість дня",
    "night_length_str": "Тривалість ночі",
    "sathva_str": "Саттва-ґуна", "rajas_str": "Раджас-ґуна",
    "thamas_str": "Тамас-ґуна", "triguna_str": "Триґуна",
    "vivaha_chakra_palan": "Віваха-чакра-палан",
    "vivaha_chakra_palan_1": "Шкода для родини",
    "vivaha_chakra_palan_2": "Заможність і благословення",
    "vivaha_chakra_palan_3": "Шкода для родини нареченої",
    "vivaha_chakra_palan_4": "Бідність і прокляття",
    "vivaha_chakra_palan_5": "Прибуток і користь",
    "vivaha_chakra_palan_6": "Втрата репутації та честі",
    "vivaha_chakra_palan_7": "Руйнівні наслідки для нареченої",
    "vivaha_chakra_palan_8": "Цілковитий успіх",
    "vivaha_chakra_palan_9": "Чудова пара, благословення",
    "shubha_hora_str": "Шубга-гора",
    "shubha_hora_0": "Енергійно (погано)", "shubha_hora_1": "Лагідно (добре)",
    "shubha_hora_2": "Агресивно (погано)", "shubha_hora_3": "Швидко (добре)",
    "shubha_hora_4": "Плідно (добре)", "shubha_hora_5": "Корисно (добре)",
    "shubha_hora_6": "Мляво (погано)",
    "tamil_yogam_str": "Тамільська йоґа",
    "siddha_yogam_str": "Сіддга-йоґа",
    "prabalarishta_yogam_str": "Прабаларішта-йоґа",
    "marana_yogam_str": "Марана-йоґа",
    "amirtha_yogam_str": "Амріта-йоґа",
    "amirtha_siddha_yogam_str": "Амріта-сіддга-йоґа",
    "mrithyu_yogam_str": "Мріт'ю-йоґа",
    "daghda_yogam_str": "Даґдга-йоґа",
    "yamaghata_yogam_str": "Ямаґгата-йоґа",
    "uthpatha_yogam_str": "Утпата-йоґа",
    "sarvartha_siddha_yogam_str": "Сарвартха-сіддга-йоґа",
    "tharaabalam_str": "Тарабалам", "chandrabalam_str": "Чандрабалам",
    "not_good_str": "Не добре", "not_bad_str": "Не погано",
    "totally_bad_str": "Зовсім погано",
    "janma_str": "Джанма", "sampatha_str": "Сампатха",
    "vipatha_str": "Віпатха", "kshema_str": "Кшема",
    "prathyaka_str": "Прат'яка", "saadhana_str": "Садгана",
    "naidhana_str": "Найдгана", "paramithra_str": "Парамітра",
    "panchaka_rahitha_str": "Панчака-рахіта",
    "mrithyu_panchaka_str": "Мріт'ю-панчака",
    "agni_panchaka_str": "Аґні-панчака",
    "raja_panchaka_str": "Раджа-панчака",
    "chora_panchaka_str": "Чора-панчака",
    "roga_panchaka_str": "Роґа-панчака",
    "muhurtha_str": "Мухурта",
    "godhuli_muhurtha_str": "Ґодгулі-мухурта",
    "vijaya_muhurtha_str": "Віджая-мухурта (Абгіджіт-мухурта)",
    "nishitha_muhurtha_str": "Нішітха-мухурта",
    "sandhya_kaalam_str": "Сандг'я-калам",
    "pratah_sandhya_kaalam_str": "Пратах-сандг'я",
    "madhyaahna_sandhya_kaalam_str": "Мадг'яхна-сандг'я",
    "saayam_sandhya_kaalam_str": "Саям-сандг'я",
    "nishitha_kaala_str": "Нішітха-кала",
    "udhaya_lagna_str": "Удхая-лагна",
    "chandrashtamam_str": "Чандраштамa",
    "karma_str": "Карма", "samudayika_str": "Самудаїка",
    "sangathika_str": "Санґатхіка", "jaathi_str": "Джаті",
    "desha_str": "Деша", "abhisheka_str": "Абгішека",
    "aadhaana_str": "Адгана", "vainasika_str": "Вайнасіка",
    "maanasa_str": "Манаса",
    "special_thaara_str": "Особлива тара", "nava_thaara_str": "Наватара",
    "shiva_vaasa_str": "Шіва-васа",
    "shiva_vaasa_str1": "На цвинтарі (смерть)",
    "shiva_vaasa_str2": "З Ґаурі (щастя й багатство)",
    "shiva_vaasa_str3": "У зборах (горе)",
    "shiva_vaasa_str4": "На роботі / у грі (труднощі)",
    "shiva_vaasa_str5": "На Кайласі (щастя)",
    "shiva_vaasa_str6": "Верхом на Врішабгі (Нанді) (успіх)",
    "shiva_vaasa_str7": "За трапезою / у медитації (клопіт)",
    "agni_vaasa_str": "Аґні-васа",
    "agni_vaasa_str1": "Прітхві (Земля) — дає затишок",
    "agni_vaasa_str2": "Акаша (Простір) — загроза життю",
    "agni_vaasa_str3": "Патала (низ) — руйнує багатство",
    "kali_ahargana_str": "Калі-ахарґана",
    "days_str": "днів",
    "dwi_pushkara_yoga_str": "Дві-пушкара-йоґа",
    "tri_pushkara_yoga_str": "Трі-пушкара-йоґа",
    "aadal_yoga_str": "Аадал-йоґа", "vidaal_yoga_str": "Відал-йоґа",
    "east_str": "Схід", "west_str": "Захід", "south_str": "Південь",
    "north_str": "Північ", "south_east_str": "Південний схід",
    "south_west_str": "Південний захід", "north_east_str": "Північний схід",
    "north_west_str": "Північний захід",
    "disha_shool_str": "Діша-шула", "yogini_vaasa_str": "Йоґіні-васа",
    "local_clock_str": "Місцевий годинник",
    "vedic_clock_str": "Ведичний годинник",
    "ghati_str": "Ґгаті", "pala_str": "Пала", "vighati_str": "Віґгаті",
    "seconds_str": "Секунди",
    "purvaanha_str": "Пурванаха", "madhyannha_str": "Мадг'янха",
    "aparanha_str": "Апаранха", "saayankaala_str": "Саянкала",
    "pradosha_str": "Прадоша", "nishitha_str": "Нішітха",
    "triyaama_str": "Тріяма", "ushaa_str": "Уша",
    "muhurtha_rudra_str": "Рудра", "muhurtha_aahi_str": "Ахі",
    "muhurtha_mithra_str": "Мітра", "muhurtha_pithra_str": "Пітра",
    "muhurtha_vasu_str": "Васу", "muhurtha_varaaha_str": "Вараха",
    "muhurtha_vishvedeva_str": "Вішведева",
    "muhurtha_vidhi_str": "Відгі", "muhurtha_sathamukhi_str": "Шатамукхі",
    "muhurtha_puruhootha_str": "Пурухота",
    "muhurtha_vaahini_str": "Вахіні",
    "muhurtha_nakthanakaara_str": "Нактанакара",
    "muhurtha_varuna_str": "Варуна", "muhurtha_aaryaman_str": "Ар'яман",
    "muhurtha_bhaga_str": "Бгаґа", "muhurtha_girisha_str": "Ґіріша",
    "muhurtha_ajapaadha_str": "Аджапада",
    "muhurtha_aahirbhudhnya_str": "Ахірбгуднья",
    "muhurtha_pushya_str": "Пуш'я", "muhurtha_ashvini_str": "Ашвіні",
    "muhurtha_yama_str": "Яма", "muhurtha_agni_str": "Аґні",
    "muhurtha_vidharth_str": "Відгартх", "muhurtha_kanda_str": "Канда",
    "muhurtha_adhithi_str": "Адгіті",
    "muhurtha_jeeva_str": "Джіва/Амріта",
    "muhurtha_vishnu_str": "Вішну",
    "muhurtha_dhyumadadhyuthi_str": "Дг'юмададг'юті",
    "muhurtha_brahma_str": "Брагма",
    "muhurtha_samudhra_str": "Самудра",
    "auspicious_str": "Сприятливо", "inauspicious_str": "Несприятливо",
    "varuthini_str": "Варутіні", "mohini_str": "Мохіні",
    "apara_str": "Апара", "nirjala_str": "Нірджала",
    "devshayani_str": "Падма/Девшаяні", "kamika_str": "Каміка",
    "shravan_puthraada_str": "Шраван-путрада",
    "parivarthini_str": "Парівартіні/Вамана/Паршва",
    "aja_str": "Ананда/Аджа", "indhra_str": "Індра",
    "paapankusha_str": "Папанкуша", "raama_str": "Рама",
    "devathuna_str": "Деватуна", "uthapanna_str": "Утпанна",
    "mokshadha_str": "Мокшада", "saphala_str": "Сапхала",
    "pausha_puthraada_str": "Пауша-путрада",
    "sathilla_str": "Сатхілла", "jaya_str": "Джая",
    "vijaya_str": "Віджая", "kaamadha_str": "Камадга",
    "paapamochani_str": "Папамочані",
    "calendar_str": "Календар", "lunar_str": "Місячний",
    "solar_str": "Сонячний", "amantha_str": "Амантха",
    "purnimantha_str": "Пурнімантха",
    "lunar_month_str": "Місячний місяць",
    "solar_month_str": "Сонячний місяць",
    "amantha_month_str": "Місяць амантха",
    "purnimantha_month_str": "Місяць пурнімантха",
    "select_one_of_options_from_str": "Виберіть один із варіантів:",
    "lunar_month_year_str": "Місячний/сонячний місяць/рік",
    "cycle_str": "Цикл",
    "todays_festivals_str": "Свята на сьогодні:",
    "please_wait_calculations_done_str": "Зачекайте, тривають обчислення…",
    "matching_dates_found_str": "знайдено відповідні дати",
    "no_matching_dates_found_str": "Відповідних дат не знайдено",
    "show_all_festivals_str": "Показати всі свята",
    "search_festival_str": "Пошук свята",
    "search_festival_by_combination_str": "Пошук за комбінацією",
    "swayambhuva_manvadhi_str": "Сваямбгува-манвадгі",
    "swarochisha_manvadhi_str": "Сварочіша-манвадгі",
    "uttama_manvadhi_str": "Уттама-манвадгі",
    "tamasa_manvadhi_str": "Тамаса-манвадгі",
    "raivata_manvadhi_str": "Райвата-манвадгі",
    "chakshusha_manvadhi_str": "Чакшуша-манвадгі",
    "vaivaswata_manvadhi_str": "Вайвасвата-манвадгі",
    "savarni_manvadhi_str": "Саварні-манвадгі",
    "daksha_savarni_manvadhi_str": "Дакша-саварні-манвадгі",
    "brahma_savarni_manvadhi_str": "Брагма-саварні-манвадгі",
    "dharma_savarni_manvadhi_str": "Дгарма-саварні-манвадгі",
    "rudra_savarni_manvadhi_str": "Рудра-саварні-манвадгі",
    "daiva_savarni_manvadhi_str": "Дайва-саварні-манвадгі",
    "indra_savarni_manvadhi_str": "Індра-саварні-манвадгі",
    "purvedyu_str": "Пурведу", "anuvashtaka_str": "Ануваштака",
    "dwapara_yuga_str": "Двапара-юґа",
    "tretha_yuga_str": "Трета-юґа",
    "kali_yuga_str": "Калі-юґа",
    "sathya_yuga_str": "Сат'я-юґа",
    "input_str": "Ввід",
    "yoga_caution_str": "Йоґи рахуються лише за положеннями планет у карті. "
                        "Щоб точно визначити силу йоґи, слід враховувати силу "
                        "планет і домів, що її створюють.",
    "ubhaya_str": "Убгая", "any_str": "Будь-яке",
    "partial_str": "Часткове", "total_str": "Повне",
    "hybrid_str": "Гібридне", "penumbral_str": "Напівтіньове",
    "local_str": "Місцеве", "global_str": "Глобальне",
    "eclipse_str": "Затемнення", "annular_str": "Кільцеподібне",
    "rashmi_str": "Рашмі", "raashiyanka_str": "Рашіянка",
    "aakaasha_str": "Акаша", "vaayu_str": "Ваю", "agni_str": "Аґні",
    "jala_str": "Джала", "prithvi_str": "Прітхві",
    "panchasvara_str": "Панчасвара/панчабгута",
    "lagna_kendraadhi_str": "Лагна-кендрадгі",
    "karaka_kendraadhi_str": "Карака-кендрадгі",
    "chathurvidha_lagna_utthara_str": "Чатурвідга-лагна-уттара",
    "chathurvidha_kendra_utthara_str": "Чатурвідга-кендра-уттара",
    "chathurvidha_trikona_utthara_str": "Чатурвідга-трікона-уттара",
    "chathurvidha_dasha_utthara_str": "Чатурвідга-даша-уттара",
    "country_str": "Країна", "state_str": "Область", "city_str": "Місто",
    "eclipse_maximum_location_str": "Точка максимуму затемнення",
    "show_max_eclipse_location_str": "Показати точку максимуму затемнення",
    "nakshathra_dhasa_progression_str": "Вхід накшатра-даші",
    "maha_str": "Маха", "antara_str": "Антара",
    "prathyanthara_str": "Прат'янтара", "sookshma_str": "Сукшма",
    "praana_str": "Прана", "deha_str": "Деха",
    "show_running_dhasa_str": "Показати поточну дашу",
    "ashtaka_varga_planet_str": "Ґраха-аштакаварґа",
    "ashtaka_varga_sign_str": "Раші-аштакаварґа",
    "ashtaka_varga_pinda_str": "Пінда-аштакаварґа",
    "civil_weekday_str": "Цивільний день",
    "vedic_weekday_str": "Ведичний день",
    "pinda_aayu_str": "Пінда-аю", "nisarga_aayu_str": "Нісарґа-аю",
    "amsa_aayu_str": "Амша-аю",
    "islamic_date_str": "Хіджра/ісламська дата:",
    "hijri_str": "Хіджра/ісламський",
    "fajr_str": "Фаджр", "shurook_str": "Шурук", "dhuhr_str": "Зухр",
    "asr_str": "Аср", "maghrib_str": "Маґріб", "isha_str": "Іша",
    "prayer_str": "Намаз",
    # --- мова
    "hindi_str": "Гінді", "malayalam_str": "Малаялам",
    # --- списки-значення всередині msg_strings
    "KALA_SARPA_LIST": "Ананта,Кулік,Васукі,Шанкапал,Падма,Магападма,Такшак,"
                       "Каракотак,Шанкачуд,Ґгатак,Вішдгар,Шешанґ",
    "PRADOSHA_LIST": "Раві,Сома,Бгаума,Будга,Ґуру,Шукра,Шані",
    "MANGLIK_LIST": "Винятків немає.,Марс у Сімсі або Кумбзі,Марс у 2-му домі "
                    "та в Мітхуні або Каньї,Марс у 4-му домі та в Меші або "
                    "Врішчіці,Марс у 7-му домі та в Карці або Макарі,Марс у "
                    "8-му домі та в Дхану або Міні,Марс у 12-му домі та в "
                    "Врішабзі або Тхулі,Марс ретроградний,Хоч манґлік-доша є, "
                    "через ці винятки вона не проявляється.",
    "thaaraabalam_str": "Тарабалам",
    # ================= V5.0.8 (upstream) — ключі, яких немає у форку 4.9.3
    "show_calendar_str": "Показати календар", "gender_str": "Стать",
    "nirayana_str": "Нір'яна",
    "kk_panchang_str": "Кханда-кхадьяка",
    "gl_panchang_str": "Ґраха-лаґгавам",
    "ts_panchang_str": "Тантра-санґраха",
    "vp_panchang_str": "Вак'я-панчанґа",
    "ms_panchang_str": "Макаранда-саріні",
    "vs_panchang_str": "Ватешвара-сіддганта",
    "st_panchang_str": "Спхута-нірная-тантра",
    "kshaya_month_str": "(Кшая)",
    "year_duration_type_str": "Тип тривалості року",
    "mean_sidereal_year_str": "Середній сидеричний рік",
    "true_sidereal_year_str": "Справжній сидеричний рік",
    "mean_tropical_year_str": "Середній тропічний рік",
    "true_tropical_year_str": "Справжній тропічний рік",
    "savana_year_str": "Савана-рік",
    "mean_lunar_year_str": "Середній місячний рік",
    "true_lunar_year_str": "Справжній місячний рік",
    "gregorean_year_str": "Григоріанський рік",
    "nanakshahi_str": "Нанакшахі", "bangladesh_str": "Бангладеш",
    "nepal_bikram_sambat_str": "Непальський Бікрам-самбат",
    "privacy_temp_notice_str": "Приватність: введені дані народження (дата, час і "
                               "місце) тримаються лише в пам'яті сервера, поки ви "
                               "користуєтесь сайтом. Вони не записуються на диск і "
                               "не зберігаються в cookie, відкидаються після періоду "
                               "неактивності й зникають при перезапуску сервера. "
                               "Cookie містить лише випадковий ідентифікатор, що "
                               "пам'ятає ваші налаштування (напр. мову).",
    "transit_search_hint_str": "Виберіть параметри й натисніть «Розрахувати», щоб "
                               "шукати від моменту народження, або стрілки, щоб "
                               "перейти до події до/після показаної.",
    "transit_progression_hint_str": "Виберіть параметри й натисніть «Розрахувати».",
    "dhasa_progression_correction_str": "Поправка просування даші",
    "show_all_dhasa_levels_str": "Показати всі рівні даші",
    "dhasa_level_str": "Рівень даші",
    "separation_angle_str": "Розділення",
    "birth_star_str": "Накшатра народження",
    "vratha_hint_str": "Виберіть параметри й натисніть «Розрахувати».",
    "vratha_wait_str": "Пошук… це може тривати. Зачекайте результатів.",
    "vratha_busy_str": "Пошук уже виконується. Зачекайте.",
    "festival_name_english_str": "Назва свята (англійською)",
    "festival_name_english_tip_str": "Частина англійської назви свята, напр. Deepam. "
                                     "Регістр не важливий.",
    "charts_str": "Карти", "strength_str": "Сила", "transit_str": "Транзит",
    "app_version_name_str": "Sarva Jyotish — повний ведичний астрологічний рушій",
    "eclipse_note_solar_local_str": "Сонячні затемнення показуються, лише якщо "
                                    "Сонце над горизонтом у цьому місці хоч в один "
                                    "із контактів.",
    "eclipse_note_lunar_local_str": "Місячні затемнення показуються, лише якщо "
                                    "Місяць над горизонтом у цьому місці хоч в один "
                                    "із контактів.",
    "eclipse_note_solar_global_str": "Показано найближче сонячне затемнення в цьому "
                                     "місці незалежно від того, чи Сонце над "
                                     "горизонтом.",
    "eclipse_note_lunar_global_str": "Показано найближче місячне затемнення "
                                     "незалежно від того, чи Місяць над горизонтом "
                                     "у цьому місці.",
    "eclipse_note_solar_global_drik_str": "Показано найближче сонячне затемнення на "
                                          "Землі з глобальними часами початку, "
                                          "максимуму й кінця.",
    "bengali_str": "Бенгальська", "gujarathi_str": "Ґуджараті",
    "marathi_str": "Маратхі", "odiya_str": "Одія",
    "assamese_str": "Ассамська", "punjabi_str": "Пенджабі",
    "sanskrit_str": "Санскрит", "urdu_str": "Урду",
    "nepali_str": "Непальська", "santali_str": "Санталі",
    "konkani_str": "Конкані", "maithili_str": "Майтхілі",
    "bodo_str": "Бодо", "dogri_str": "Догрі", "dogra_str": "Догра",
    "manipuri_str": "Маніпурі/Мейтей",
    "kashmiri_urdu_str": "Кашмірська урду",
    "vriddhi_str": "Вріддгі", "kshaya_str": "Кшая",
    "language_str": "Мова",
    "paapa_samyam_str": "Папа-сам'ям", "dosha_samyam_str": "Доша-сам'ям",
    "boy_str": "Хлопець", "girl_str": "Дівчина", "ratio_str": "Співвідношення",
    "compatible_str": "Сумісно", "not_compatible_str": "Не сумісно",
    "basic_compatibility_str": "Базова сумісність",
    "strict_compatibility_str": "Строга сумісність",
    "bhava_str": "Бгава",
    "strong_str": "Сильний", "adequate_str": "Достатній", "weak_str": "Слабкий",
    "compensation_str": "Компенсація",
    "compensated_str": "Скомпенсовано",
    "not_compensated_str": "Не скомпенсовано",
    "verdict_str": "Висновок",
    "mangalya_str": "Манґалья", "mangalya_bala_str": "Манґалья-бала",
    "longevity_str": "Тривалість життя",
    "longevity_class_str": "Клас тривалості життя",
    "dasha_sandhi_str": "Даша-сандгі",
    "dasha_sandhi_present_str": "Даша-сандгі присутня",
    "dasha_sandhi_not_present_str": "Даша-сандгі відсутня",
    "mahanakshatra_str": "Маханакшатра",
    "special_rules_str": "Спеціальні правила",
    "overall_compatibility_str": "Загальна сумісність",
    "dosha_samyam_compatibility_str": "Сумісність доша-сам'ям",
    "focus_houses_str": "Задіяні доми",
    "houses_needing_attention_str": "Доми, що потребують уваги",
    # --- підписи, які у V5 були вбиті в код англійською
    "chart_options_str": "Параметри карти",
    "varnada_options_str": "Параметри варнади",
    "varnada_option_label_str": "Виберіть варіант варнада-лагни з",
    "chart_information_str": "Дані карти",
    "ashtaka_varga_after_reduction_str": "Аштакаварґа (після зведення)",
    "ashtaka_varga_shodhaya_pinda_str": "Аштакаварґа (шодгая-пінда)",
    "nakshatra_compatibility_str": "Сумісність за накшатрою",
    "other_person_place_str": "Місце іншої людини",
    "show_samyam_str": "Показати сам'ям",
    "dob_short_str": "ДН",
    "tob_short_str": "ЧН",
    "place_short_str": "Місце",
    "lat_short_str": "Шир",
    "long_short_str": "Дов",
    "today_str": "Сьогодні",
}


def _parse_pairs(path):
    """Розбір msg_strings: [(key, value)] зі збереженням порядку й коментарів."""
    out = []
    with open(path, encoding="utf-8") as fp:
        for line in fp.read().splitlines():
            if not line.strip():
                out.append(("", None))
                continue
            if line.lstrip().startswith("#"):
                out.append(("#", line))
                continue
            if "=" not in line:
                out.append(("!", line))
                continue
            k, v = line.split("=", 1)
            out.append((k.strip(), v.strip()))
    return out


def _parse_lists(path):
    out = []
    with open(path, encoding="utf-8") as fp:
        for line in fp.read().splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                out.append((None, line))
                continue
            k, v = line.split("=", 1)
            out.append((k.strip(), [x.strip() for x in v.split(",")]))
    return out


def build(check, lang_dir=None):
    global TARGET_LANG_DIR
    lang_dir = lang_dir or LANG_DIR
    TARGET_LANG_DIR = lang_dir
    en_msgs = _parse_pairs(os.path.join(lang_dir, "msg_strings_en.txt"))
    missing = []
    lines = []
    for k, v in en_msgs:
        if v is None:
            continue                      # порожні рядки не пишемо: парсер на них падає
        if k == "#":
            lines.append(v)
        elif k == "!":
            lines.append(v)
        else:
            if k in LISTS:
                lines.append(f"{k}={LISTS[k]}")
            elif k in MSG:
                lines.append(f"{k}={MSG[k]}")
            else:
                lines.append(f"{k}={v}")
                missing.append(k)
    uk_path = os.path.join(lang_dir, "msg_strings_uk.txt")

    en_lists = _parse_lists(os.path.join(lang_dir, "list_values_en.txt"))
    list_lines, list_problems = [], []
    for k, v in en_lists:
        if k is None:
            list_lines.append(v)
            continue
        uk = LISTS.get(k)
        if uk is None:
            uk = ",".join(v)
            list_problems.append(f"{k}: немає українського списку, взято англійський")
        else:
            n_en, n_uk = len(v), len(uk.split(","))
            if n_en != n_uk:
                list_problems.append(f"{k}: елементів {n_uk} проти {n_en} в англійському")
        list_lines.append(f"{k}={uk}")
    lists_path = os.path.join(lang_dir, "list_values_uk.txt")

    print(f"msg: рядків {len(lines)}, без перекладу {len(missing)}")
    if missing:
        print("  неперекладених ключів:", ", ".join(missing[:40]),
              "…" if len(missing) > 40 else "")
    print(f"lists: {len(list_problems)} проблем")
    for p in list_problems:
        print("  ", p)

    # перевірка: ті самі ключі, що в en
    en_keys = [k for k, v in en_msgs if v is not None and k not in ("#", "!")]
    uk_keys = []
    for line in lines:
        if line.lstrip().startswith("#") or "=" not in line:
            continue
        uk_keys.append(line.split("=", 1)[0].strip())
    if en_keys != uk_keys:
        print("  УВАГА: набір/порядок ключів розійшовся")
        return 1
    if any("=" in ln.split("=", 1)[1] for ln in lines if "=" in ln and not ln.startswith("#")):
        print("  УВАГА: у значенні є '=' — парсер обріже")
        return 1
    if not check:
        with open(uk_path, "w", encoding="utf-8") as fp:
            fp.write("\n".join(lines) + "\n")
        with open(lists_path, "w", encoding="utf-8") as fp:
            fp.write("\n".join(list_lines) + "\n")
        print("записано:", uk_path)
        print("записано:", lists_path)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--root", default=None,
                    help="корінь іншого дерева PyJHora (напр. ~/src/git/PyJHora для V5); "
                         "за замовчуванням — це дерево")
    args = ap.parse_args()
    lang_dir = os.path.join(os.path.expanduser(args.root), "src", "jhora", "lang") if args.root else None
    sys.exit(build(args.check, lang_dir))
