#!/usr/bin/env python3
# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Vadim Marenko <130446385+VadimMarenko@users.noreply.github.com>.
#
# New file of the Ukrainian localisation fork of PyJHora (see FORK.md at the
# repository root). Licensed under the same terms as PyJHora itself:
# GNU Affero General Public License v3 or later, see LICENSE.
"""Розбиття мовних JSON на пакети для перекладу і склеювання назад.

Ланцюжок:
    split   -> .l10n/batch_XXX.json   (id + англійський текст)
    [переклад]                        (id + український текст)
    merge   -> <файл>_uk.json

Структура цільового файлу НЕ перебудовується з нуля: береться англійський
оригінал і в ньому замінюються лише ті листки, для яких є переклад. Тому
merge фізично не може зіпсувати ключі, порядок чи типи.

    python3 tools/l10n_translate.py split  --out DIR [--chars 14000]
    python3 tools/l10n_translate.py merge  --out DIR [--lang uk]
    python3 tools/l10n_translate.py verify [--lang uk]
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG_DIR = os.path.join(ROOT, "src", "jhora", "lang")

# файл -> префікс uk-версії
FILES = {
    "yoga_msgs": "yoga_msgs",
    "dosha_msgs": "dosha_msgs",
    "raja_yoga_msgs": "raja_yoga_msgs",
    "amsa_rulers": "amsa_rulers",
    "prediction_msgs": "prediction_msgs",
    "dasha_predictions": "dasha_predictions",
}

# Підписи-КЛЮЧІ всередині JSON (не значення): у prediction_msgs це заголовки
# розділів звіту, які показуються користувачу. Значення переводяться пакетами,
# а ключі треба перейменувати окремо — інакше в українському звіті лишаються
# англійські заголовки.
HEADING_KEYS = {
    "Mental Tendencies": "Розумові схильності",
    "Physical Tendencies": "Фізичні особливості",
    "General Tendencies": "Загальні схильності",
    "Specific Characteristics": "Окремі риси",
    "Mental Qualities": "Якості розуму",
    "Physical Attributes": "Фізичні ознаки",
    "General State of Health": "Загальний стан здоров'я",
    "Education and Profession": "Освіта і професія",
    "Wealth and Inheritance": "Багатство і спадок",
    "Marriage and Married Life": "Шлюб і подружнє життя",
    "Lucky Stone": "Щасливий камінь",
    "Travel and Journeys": "Подорожі",
}


def rename_headings(obj, lang):
    """Перейменовує ключі-підписи; порядок ключів зберігається."""
    if lang != "uk":
        return obj
    if isinstance(obj, dict):
        return {(HEADING_KEYS.get(k, k) if " " in str(k) else k): rename_headings(v, lang)
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [rename_headings(v, lang) for v in obj]
    return obj


# порядок обходу листків, щоб сусідні за змістом рядки потрапляли в один пакет
def leaves(obj, path=()):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from leaves(v, path + (str(k),))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from leaves(v, path + (str(i),))


def load_en(name):
    return json.load(open(os.path.join(LANG_DIR, name + "_en.json"), encoding="utf-8"))


def cmd_split(args):
    os.makedirs(args.out, exist_ok=True)
    for f in os.listdir(args.out):
        if f.startswith("batch_") and f.endswith(".json"):
            os.remove(os.path.join(args.out, f))
    index = []
    for name in FILES:
        en = load_en(name)
        items = [(p, t) for p, t in leaves(en) if t.strip()]
        # ріжемо на пакети по сумі символів
        batch, size, n = [], 0, 0
        for i, (path, text) in enumerate(items):
            batch.append({"id": f"{i:04d}", "path": "/".join(path), "en": text})
            size += len(text)
            if size >= args.chars or i == len(items) - 1:
                n += 1
                fn = f"batch_{name}_{n:02d}.json"
                json.dump({"file": name, "count": len(batch), "items": batch},
                          open(os.path.join(args.out, fn), "w", encoding="utf-8"),
                          ensure_ascii=False, indent=1)
                index.append({"batch": fn, "file": name, "count": len(batch),
                              "chars": size,
                              "ids": [b["id"] for b in batch]})
                batch, size = [], 0
        print(f"{name:20s} листків {len(items):>4d}  пакетів {n}")

    # пакет з англійським словником на кожен файл — щоб діти бачили назви ключів
    json.dump({"files": list(FILES), "batches": index},
              open(os.path.join(args.out, "index.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"\nвсього пакетів: {len(index)} у {args.out}")


def _apply(obj, path, value):
    cur = obj
    for k in path[:-1]:
        cur = cur[int(k)] if isinstance(cur, list) else cur[k]
    last = path[-1]
    if isinstance(cur, list):
        cur[int(last)] = value
    else:
        cur[last] = value


def cmd_merge(args):
    lang = args.lang
    done = {}
    missing = []
    for fn in sorted(os.listdir(args.out)):
        if not fn.startswith("batch_") or not fn.endswith(f".{lang}.json"):
            continue
        data = json.load(open(os.path.join(args.out, fn), encoding="utf-8"))
        if not data.get("translated"):
            continue
        for item in data["items"]:
            if item.get("uk", "").strip():
                done.setdefault(data["file"], {})[(item["id"], item["path"])] = item["uk"]
    for name in FILES:
        en = load_en(name)
        items = [(p, t) for p, t in leaves(en) if t.strip()]
        got = done.get(name, {})
        cnt = 0
        for i, (path, text) in enumerate(items):
            uk = got.get((f"{i:04d}", "/".join(path)))
            if uk:
                _apply(en, path, uk)
                cnt += 1
        if cnt:
            en = rename_headings(en, lang)
            out = os.path.join(LANG_DIR, f"{name}_{lang}.json")
            json.dump(en, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"{name:20s} перекладено {cnt:>4d}/{len(items):>4d} -> {os.path.basename(out)}")
        else:
            missing.append(name)
    if missing:
        print("\nбез перекладу:", ", ".join(missing))


def cmd_verify(args):
    lang = args.lang
    ok = True
    for name in FILES:
        en = rename_headings(load_en(name), lang)
        p = os.path.join(LANG_DIR, f"{name}_{lang}.json")
        if not os.path.exists(p):
            print(f"{name:20s} НЕМА {os.path.basename(p)}")
            ok = False
            continue
        uk = json.load(open(p, encoding="utf-8"))
        le = [(pp, t) for pp, t in leaves(en) if t.strip()]
        lu = {(tuple(pp), t) for pp, t in leaves(uk) if t.strip()}
        # структура: ті самі шляхи
        if [tuple(p_) for p_, _ in le] != [tuple(p_) for p_, _ in leaves(uk) if _.strip()]:
            print(f"{name:20s} СТРУКТУРА РОЗІЙШЛАСЬ")
            ok = False
            continue
        same = sum(1 for (pp, t) in le if dict((tuple(a), b) for a, b in leaves(uk))[tuple(pp)] == t)
        chars = sum(len(t) for _, t in leaves(uk))
        print(f"{name:20s} листків {len(le):>4d}  без змін (англ.) {same:>3d}  символів uk {chars:>7d}")
    print("\nOK" if ok else "\nЄ ПРОБЛЕМИ")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("split"); s.add_argument("--out", required=True); s.add_argument("--chars", type=int, default=14000)
    m = sub.add_parser("merge"); m.add_argument("--out", required=True); m.add_argument("--lang", default="uk")
    v = sub.add_parser("verify"); v.add_argument("--lang", default="uk")
    args = ap.parse_args()
    if args.cmd == "split":
        cmd_split(args)
    elif args.cmd == "merge":
        cmd_merge(args)
    else:
        return cmd_verify(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
