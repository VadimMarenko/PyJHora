#!/usr/bin/env python3
# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Vadim Marenko <130446385+VadimMarenko@users.noreply.github.com>.
#
# New file of the Ukrainian localisation fork of PyJHora (see FORK.md at the
# repository root). Licensed under the same terms as PyJHora itself:
# GNU Affero General Public License v3 or later, see LICENSE.
"""Додає українські назви свят у hindu_festivals_multilingual_unicode_bom.csv.

Колонка Festival_uk дописується в кінець; наявні колонки й порядок рядків
не змінюються. Коду vratha.py/info.py достатньо, бо вони читають
'Festival_' + const._DEFAULT_LANGUAGE з відкатом на Festival_en.

    python3 tools/gen_uk_festivals.py [--check]
"""
import argparse
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "src", "jhora", "data",
                        "hindu_festivals_multilingual_unicode_bom.csv")

_SANKASHTI = "-санкашті/Санкатахара-чатуртхі"
_MANVADI = "-манваді (шрартха-титхі)"
_YUGA = "-юґа (шрартха-титхі)"
_MAHALAYA = "Магалая-"

UK = {
    "Aadi Perukku": "Ааді-перукку",
    "Akhuratha Sankashti/Sankatahara Chathurthi": "Ахуратха" + _SANKASHTI,
    "Akshaya Tritiyai/Akha Teej": "Акшая-трітія/Акха-тедж",
    "All Saints Day": "День усіх святих",
    "All Souls Day": "День усіх померлих",
    "Amalaka Ekadashi": "Амалака-екадаші",
    "Ambedkar Jayanti": "Амбедкар-джаянті",
    "Anant Chaturdashi": "Анант-чатурдаші",
    "Annada/Aja Ekadashi": "Аннада/Аджа-екадаші",
    "Apara Ekadashi": "Апара-екадаші",
    "Armed Forces Flag Day": "День прапора збройних сил Індії",
    "Arudra Darshan": "Арудра-даршан",
    "Ashadha Ekadashi": "Ашадга-екадаші",
    "Day of Ashura": "День Ашура",
    "Ashura (Day before)": "Ашура (напередодні)",
    "Assumption of Mary": "Успіння Богородиці",
    "Attukkal Pongala": "Аттуккал-понґала",
    "Ayyappa Mandala Pooja": "Айяппа-мандала-пуджа",
    "Baanadha Ashtami": "Банадга-аштами",
    "Balachandra Sankashti/Sankatahara Chathurthi": "Балачандра" + _SANKASHTI,
    "Bali Pratipada": "Балі-пратіпада",
    "Bengali New Year": "Бенгальський Новий рік",
    "Bhadrapaadha/Madhu Purnima": "Бгадрапада/Мадгу-пурніма",
    "Bhai Dooj / Yama Dwitiya": "Бгай-дудж / Яма-двітія",
    "Bhairavashtami / Kaala Bhairava Ashtami": "Бгайраваштами / Кала-Бгайрава-аштами",
    "Bheeshma Ashtami": "Бгішма-аштами",
    "Bogi Pandigai": "Боґі-пандіґай",
    "Buddha Purnima": "Будда-пурніма",
    "Chhath Puja": "Чгатх-пуджа",
    "Children's Day": "День дітей",
    "Chitra Pournami": "Чітра-пурніма",
    "Christmas": "Різдво",
    "Constitution Day (India)": "День Конституції (Індія)",
    "Dagdha Tithi": "Даґдга-титхі",
    "Dandi March Day": "День Соляного походу",
    "Day of Arafah": "День Арафат",
    "Devashayani Ekadashi": "Девашаяні-екадаші",
    "Dhanus  Sankranthi": "Дхану-санкранті",
    "Diwali (Deepavali)": "Дівалі (Діпавалі)",
    "Durga Ashtami": "Дурґа-аштами",
    "Dwijapriya Sankashti/Sankatahara Chathurthi": "Двіджапрія" + _SANKASHTI,
    "Eid al-Adha (Bakrid)": "Ід аль-Адха (Курбан-байрам)",
    "Eid al-Adha Day 2": "Ід аль-Адха, 2-й день",
    "Eid al-Adha Day 3": "Ід аль-Адха, 3-й день",
    "Eid al-Fitr": "Ід аль-Фітр (Ураза-байрам)",
    "Ekadanta Sankashti/Sankatahara Chathurthi": "Екаданта" + _SANKASHTI,
    "English New Year": "Новий рік",
    "Epiphany": "Богоявлення (Водохреще)",
    "Gajanana Sankashti/Sankatahara Chathurthi": "Ґаджанана" + _SANKASHTI,
    "Ganadhipa Sankashti/Sankatahara Chathurthi": "Ґанадгіпа" + _SANKASHTI,
    "Gandhi Jayanti": "Ґанді-джаянті",
    "Ganesh Chathurthi": "Ґанеша-чатуртхі",
    "Ganga Jayanthi/Sapthami": "Ґанґа-джаянті/саптамі",
    "Gangaur/Gauri Trithyai": "Ґанґаур/Ґаурі-трітія",
    "Upakarma (rig/yajur)/Aavani avittam": "Упакарма (Ріґ/Яджур)/аавані-аввіттам",
    "Gayathri Jayanthi": "Ґаятрі-джаянті",
    "Gita Jayanthi": "Ґіта-джаянті",
    "Gokulashtami/Krishna Jayanthi/Janmashtami":
        "Ґокулаштами/Крішна-джаянті/Джанмаштами",
    "Govardhan Puja": "Ґовардган-пуджа",
    "Guru/Vyasa/Ashada Purnima": "Ґуру/В'яса/Ашадга-пурніма",
    "Guruvayur Ekadashi": "Ґуруваюр-екадаші",
    "Hajj Begins": "Початок хаджу",
    "Hanuman Jayanti": "Хануман-джаянті",
    "Hartalika Teej": "Харталіка-тідж",
    "Heramba Sankashti/Sankatahara Chathurthi": "Херамба" + _SANKASHTI,
    "Hindi Diwas": "Гінді-дівас",
    "Holi": "Холі",
    "Human Rights Day": "День прав людини",
    "Independence Day": "День незалежності",
    "India Tourism Day": "День туризму Індії",
    "Indian Air Force Day": "День ВПС Індії",
    "Indian Army Day": "День армії Індії",
    "Indian Navy Day": "День ВМС Індії",
    "Indira Ekadashi": "Індира-екадаші",
    "International Day Against Drug Abuse & Illicit Trafficking":
        "Міжнародний день боротьби зі зловживанням наркотиками "
        "та їх незаконним обігом",
    "International Day of Persons with Disabilities":
        "Міжнародний день людей з інвалідністю",
    "International Day of Older Persons": "Міжнародний день людей похилого віку",
    "International Literacy Day": "Міжнародний день грамотності",
    "International Women's Day": "Міжнародний жіночий день",
    "Islamic New Year": "Ісламський Новий рік",
    "Jallianwala Bagh Martyrs' Day": "День пам'яті жертв Джалліанвала-Баг",
    "Jamai Sashti": "Джамай-шаштхі",
    "Jaya Ekadashi": "Джая-екадаші",
    "Jyeshtha Amavasya": "Дж'єштга-амаваш'я",
    "Jyesta Purnima": "Дж'єштга-пурніма",
    "Kaalashtami": "Калаштами",
    "Kaanum Pongal": "Канум-понґал",
    "Kali Puja": "Калі-пуджа",
    "Kamada Ekadashi": "Камада-екадаші",
    "Kamika Ekadashi": "Каміка-екадаші",
    "Kanni  Sankranthi": "Канні-санкранті",
    "Karadaiyan Nonbu": "Карадайян-нонбу",
    "Kargil Vijay Diwas": "Карґіль-віджай-дівас",
    "Karthigai Deepam": "Карттіґай-діпам",
    "Kataka  Sankranthi": "Карка-санкранті",
    "Kedhaara gowri vratham end": "Кедара-ґаурі-вратам (кінець)",
    "Kedhaara gowri vratham start": "Кедара-ґаурі-вратам (початок)",
    "Kojagari Lakshmi Puja": "Коджаґарі-лакшмі-пуджа",
    "Krishnapingala Sankashti/Sankatahara Chathurthi": "Крішнапінґала" + _SANKASHTI,
    "Kumba  Sankranthi": "Кумбга-санкранті",
    "Kurma Jayanthi": "Курма-джаянті",
    "Labour Day": "День праці",
    "Lakshmi Puja": "Лакшмі-пуджа",
    "Lambodara Sankashti/Sankatahara Chathurthi": "Ламбодара" + _SANKASHTI,
    "Laylat al-Miraj": "Лейлят аль-Мірадж",
    "Laylat al-Qadr": "Лейлят аль-Кадр",
    "Maasi Magam": "Маші-маґам",
    "Maattu Pongal": "Матту-понґал",
    "Magha Purnima": "Маґга-пурніма",
    "Maha Shivaratri": "Мага-Шіваратрі",
    "Mahalaya Amavasya/Pitru Paksha Ends":
        "Магалая-амаваш'я / кінець Пітру-пакші",
    "Mahalaya Ashtami": "Магалая-аштами",
    "Mahalaya Chathurthi": "Магалая-чатуртхі",
    "Mahalaya Dhasami": "Магалая-дашамі",
    "Mahalaya Dhuvadhasi": "Магалая-двадаші",
    "Mahalaya dwithiyai": "Магалая-двітія",
    "Mahalaya Egadhasi": "Магалая-екадаші",
    "Mahalaya Navami": "Магалая-навамі",
    "Mahalaya Panchami": "Магалая-панчамі",
    "Mahalaya Prathamai / Pitru Paksha Start":
        "Магалая-пратхама / початок Пітру-пакші",
    "Mahalaya Sapthami": "Магалая-саптамі",
    "Mahalaya Sashti": "Магалая-шаштхі",
    "Mahalaya Sathuradasi": "Магалая-чатурдаші",
    "Mahalaya Thirayodasi": "Магалая-трайодаші",
    "Mahalaya Thiruthiyai": "Магалая-трітія",
    "Mahesh Navami": "Магеш-навамі",
    "Makara  Sankranthi": "Макара-санкранті",
    "Makara  ViLakku": "Макара-вілакку",
    "Margashirsha Purnima": "Марґашірша-пурніма",
    "Margazhi Bhajans/Thiruvempavai": "Марґазгі-бгаджани/Тірувемпавай",
    "Martyrs' Day (Shaheed Diwas)": "День мучеників (Шахід-дівас)",
    "Meena  Sankranthi": "Міна-санкранті",
    "Mesha  Sankranthi": "Меша-санкранті",
    "Milad-un-Nabi": "Мавлід ан-Набі",
    "Mithuna Sankranthi": "Мітхуна-санкранті",
    "Mohini Ekadashi": "Мохіні-екадаші",
    "Mokshadha Ekadashi": "Мокшада-екадаші",
    "Nag Panchami": "Наґ-панчамі",
    "Naradha Jayanthi": "Нарада-джаянті",
    "Narasimha Jayanti": "Нарасімха-джаянті",
    "National Education Day (India)": "Національний день освіти (Індія)",
    "National Energy Conservation Day (India)": "Національний день енергозбереження",
    "National Integration Day (India)": "Національний день єдності",
    "National Panchayati Raj Day": "Національний день панчаяту",
    "National Pollution Control Day (India)": "Національний день боротьби із забрудненням",
    "National Safety Day": "Національний день безпеки",
    "National Science Day": "Національний день науки",
    "National Technology Day (India)": "Національний день технологій",
    "National Unity Day (Rashtriya Ekta Diwas)":
        "Національний день єдності (Раштрія Екта Дівас)",
    "National Voluntary Blood Donation Day":
        "Національний день добровільного донорства крові",
    "National Youth Day": "Національний день молоді",
    "Nativity of Mary": "Різдво Богородиці",
    "Navaratri Begins": "Початок Наваратрі",
    "Netaji Subhas Chandra Bose Jayanti / Desh Prem Divas":
        "Нетаджі Субхас Чандра Босе джаянті / Деш-прем-дівас",
    "Nirjala Ekadashi": "Нірджала-екадаші",
    "Onam": "Онам",
    "Padmini Vishuddha Ekadashi": "Падміні-вішуддга-екадаші",
    "Panguni Utthiram": "Панґуні-уттірам",
    "Papavimochani Ekadashi": "Папавімочані-екадаші",
    "Parama Shuddha Ekadashi": "Парама-шуддга-екадаші",
    "Parashurama Jayanti": "Парашурама-джаянті",
    "Parsva Ekadashi": "Паршва-екадаші",
    "Parva Tithi": "Парва-титхі",
    "Pasankusa Ekadashi": "Пасанкуша-екадаші",
    "Pausha Purnima": "Пауша-пурніма",
    "Pausha Putrada Ekadashi": "Пауша-путрада-екадаші",
    "Phalguni Purnima": "Пхалґуні-пурніма",
    "Pongal": "Понґал",
    "Poush Sankranti": "Поуш-санкранті",
    "Prabodhini/Devuthana Ekadashi": "Прабодгіні/Девуттхана-екадаші",
    "Pradosham": "Прадошам",
    "Quit India Movement Day": "День руху «Покинь Індію»",
    "Raksha Bandhan": "Ракша-бандган",
    "Rama Navami": "Рама-навамі",
    "Ramaa Ekadashi": "Рама-екадаші",
    "Ramadan Start": "Початок Рамадану",
    "Ramanuja Jayanthi": "Рамануджа-джаянті",
    "Ranga Panchami": "Ранґа-панчамі",
    "Ratha Saptami": "Ратха-саптамі",
    "Republic Day": "День Республіки",
    "Rishaba Sankranthi": "Врішабга-санкранті",
    "Sama Veda Upakarma": "Сама-веда-упакарма",
    "Saphala Ekadashi": "Сапхала-екадаші",
    "Saraswati Puja": "Сарасваті-пуджа",
    "Savirtri Vrata": "Савітрі-врата",
    "Shab-e-Barat": "Шаб-е-Барат",
    "Shakambari Purnima": "Шакамбарі-пурніма",
    "Shani Jayanthi": "Шані-джаянті",
    "Sharad/Ashvina Purnima": "Шарад/Ашвіна-пурніма",
    "Sharannavaratri": "Шараднаваратрі",
    "Shattila Ekadashi": "Шаттіла-екадаші",
    "Sheetala Ashtami": "Шітала-аштами",
    "Shoonya Tithi": "Шунья-титхі",
    "Shravana Purnima": "Шравана-пурніма",
    "Shravana Putrada Ekadashi": "Шравана-путрада-екадаші",
    "Simha  Sankranthi": "Сімха-санкранті",
    "Sita Navami": "Сіта-навамі",
    "Skanda Sashti": "Сканда-шаштхі",
    "Sompad Tithi": "Сомпад-титхі",
    "St. Francis Xavier Feast": "Свято св. Франциска Ксав'єра",
    "St. Joseph's Feast": "Свято св. Йосипа",
    "St. Thomas Day": "День св. Томи",
    "Tamil New Year": "Тамільський Новий рік",
    "Teachers' Day": "День учителя",
    "Thai Poosam": "Тай-пунсам",
    "Thanksgiving": "День подяки",
    "Third Crescent": "Третій молодик",
    "Thirssur Pooram": "Трішур-пурам",
    "Thulaam  Sankranthi": "Тхула-санкранті",
    "Ugadi": "Уґаді",
    "United Nations Day (UN Day)": "День ООН",
    "Utpanna Ekadashi": "Утпанна-екадаші",
    "Vaikunta Ekadasi": "Вайкунтха-екадаші",
    "Vakrathunda Sankashti/Sankatahara Chathurthi": "Вакратхунда" + _SANKASHTI,
    "Varalakshmi Vratam": "Варалакшмі-вратам",
    "Varuthini Ekadashi": "Варутіні-екадаші",
    "Vasant Panchami": "Васант-панчамі",
    "Vignaraja Sankashti/Sankatahara Chathurthi": "Віґнараджа" + _SANKASHTI,
    "Vijaya Ekadashi": "Віджая-екадаші",
    "Vijayadashami/Ayutha Puja": "Віджаядашамі/Аюдга-пуджа",
    "Vikata Sankashti/Sankatahara Chathurthi": "Віката" + _SANKASHTI,
    "Vinayaka Chaturthi": "Вінаяка-чатуртхі",
    "Viruchiga  Sankranthi": "Врішчіка-санкранті",
    "Vishu": "Вішу",
    "Vishwakarma Puja": "Вішвакарма-пуджа",
    "Vivaha Panchami": "Віваха-панчамі",
    "World AIDS Day": "Всесвітній день боротьби зі СНІДом",
    "World Consumer Rights Day": "Всесвітній день захисту прав споживачів",
    "World Environment Day": "Всесвітній день довкілля",
    "World Food Day": "Всесвітній день продовольства",
    "World Health Day": "Всесвітній день здоров'я",
    "World No Tobacco Day": "Всесвітній день без тютюну",
    "World Population Day": "Всесвітній день народонаселення",
    "World Post Day": "Всесвітній день пошти",
    "World Press Freedom Day": "Всесвітній день свободи преси",
    "World Tuberculosis Day (World TB Day)":
        "Всесвітній день боротьби з туберкульозом",
    "Yamuna Chhath/Yamuna Jayanthi": "Ямуна-чгатх/Ямуна-джаянті",
    "Yogini Ekadashi": "Йоґіні-екадаші",
    "Memorial Day": "День пам'яті",
}

# Манаваді-шрартхі й юґа-шрартхі: однаковий хвіст, різні імена ману
for _en, _uk in {
    "Anuvashtaka Sratha tithi Sratha tithi": "Ануваштака-шрартха (шрартха-титхі)",
    "Ashtaka Sratha tithi Sratha tithi": "Аштака-шрартха (шрартха-титхі)",
    "Brahma Savarni Manvadi Sratha tithi Sratha tithi": "Брагма-саварні" + _MANVADI,
    "Chakshusha Manvadi Sratha tithi Sratha tithi": "Чакшуша" + _MANVADI,
    "Daiva Savarni Manvadi Sratha tithi Sratha tithi": "Дайва-саварні" + _MANVADI,
    "Daksha Savarni Manvadi Sratha tithi Sratha tithi": "Дакша-саварні" + _MANVADI,
    "Dharma Savarni Manvadi Sratha tithi Sratha tithi": "Дгарма-саварні" + _MANVADI,
    "Indra Savarni Manvadi Sratha tithi Sratha tithi": "Індра-саварні" + _MANVADI,
    "Purvedyu Sratha tithi Sratha tithi": "Пурведу (шрартха-титхі)",
    "Raivata Manvadi Sratha tithi Sratha tithi": "Райвата" + _MANVADI,
    "Rudra Savarni Manvadi Sratha tithi Sratha tithi": "Рудра-саварні" + _MANVADI,
    "Savarni Manvadi Sratha tithi Sratha tithi": "Саварні" + _MANVADI,
    "Swarochisha Manvadi Sratha tithi Sratha tithi": "Сварочіша" + _MANVADI,
    "Swayambhuva Manvadi Sratha tithi Sratha tithi": "Сваямбгува" + _MANVADI,
    "Tamasa Manvadi Sratha tithi Sratha tithi": "Тамаса" + _MANVADI,
    "Uttama Manvadi Sratha tithi Sratha tithi": "Уттама" + _MANVADI,
    "Vaivaswata Manvadi Sratha tithi Sratha tithi": "Вайвасвата" + _MANVADI,
    "Dwapara Yuga Sratha tithi Sratha tithi": "Двапара" + _YUGA,
    "Kali Yuga Sratha tithi Sratha tithi": "Калі" + _YUGA,
    "Sathya Yuga Sratha tithi Sratha tithi": "Сат'я" + _YUGA,
    "Tretha Yuga Sratha tithi Sratha tithi": "Трета" + _YUGA,
}.items():
    UK[_en] = _uk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    with open(CSV_PATH, encoding="utf-8-sig", newline="") as fp:
        rows = list(csv.DictReader(fp))
    fields = list(rows[0].keys())
    if "Festival_uk" not in fields:
        fields.append("Festival_uk")

    missing = set()
    for r in rows:
        en = (r.get("Festival_en") or "").strip()
        uk = UK.get(en)
        if uk is None and en:
            missing.add(en)
        r["Festival_uk"] = uk or ""
    print(f"рядків {len(rows)}, колонок {len(fields)}, без перекладу {len(missing)}")
    for m in sorted(missing):
        print("  немає:", m)

    if args.check:
        return 0
    with open(CSV_PATH, "w", encoding="utf-8-sig", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("записано", CSV_PATH)
    return 0


if __name__ == "__main__":
    sys.exit(main())
