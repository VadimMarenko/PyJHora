#!/usr/bin/env python3
# -*- coding: UTF-8 -*-
# Copyright (C) Open Astro Technologies, USA.
# Modified by Sundar Sundaresan, USA. carnaticmusicguru2015@comcast.net
# Downloaded from https://github.com/naturalstupid/PyJHora

# This file is part of the "PyJHora" Python library
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
# ---------------------------------------------------------------------------
# Modified 2026-12-08 by Vadim Marenko for the Ukrainian localisation fork
# of PyJHora (see FORK.md at the repository root).
# New file of the fork (not present upstream); fork code copyright (C) 2026
# Vadim Marenko. Upstream header kept because the CSV format and the
# upstream data files it rewrites are Open Astro Technologies' code.
# ---------------------------------------------------------------------------
"""Rebuild one country's block of geonames_places_5k.csv from the GeoNames dump.

Why this exists: the shipped CSV keeps the population > 5000 subset and was
built with INCLUDE_ONLY_ASCII_ALTERNATE_NAMES = True, so every Cyrillic
alternate name was thrown away - Ukraine had 994 places and not one Cyrillic
alias. GeoNames itself knows 33 758 Ukrainian populated places with Ukrainian
names, so the data, not a translation effort, was the limiting factor.

Usage:
    python3 tools/build_places_from_geonames.py --country UA
    python3 tools/build_places_from_geonames.py --country UA --country BY
    python3 tools/build_places_from_geonames.py --country UA --dry-run

The dump files (<CC>.txt, admin1CodesASCII.txt, timeZones.txt) are downloaded
into --dump-dir on first use; the dump is free data under CC-BY 4.0.

Only feature class P (populated places) is imported, and a place is kept when
it has a population figure or is an administrative seat - villages without a
population figure are still included when --include-zero-pop is given.
"""
import argparse
import csv
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
CSV_PATH = os.path.join(REPO, "src", "jhora", "data", "geonames_places_5k.csv")
COLUMNS = ["place_name", "alternate_names", "state", "country",
           "latitude", "longitude", "timezone_hours", "altitude/elevation"]
ALT_SEPARATOR = "|"
DUMP_URL = "https://download.geonames.org/export/dump/"

# Extra transliteration of the same name that is worth keeping searchable even
# when GeoNames did not list it (see place_db._ROMAN_UA / _ROMAN_UA_OFFICIAL).
MAX_ALIASES = 24


def fetch(dump_dir, name):
    path = os.path.join(dump_dir, name)
    if not os.path.exists(path):
        os.makedirs(dump_dir, exist_ok=True)
        url = DUMP_URL + name
        print("завантаження", url, file=sys.stderr)
        urllib.request.urlretrieve(url, path)
    return path


def load_admin1(dump_dir):
    """admin1 code ('UA.23') -> display name ('Vinnytsia')."""
    mapping = {}
    with open(fetch(dump_dir, "admin1CodesASCII.txt"), encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2:
                mapping[parts[0]] = parts[1]
    return mapping


def load_raw_offsets(dump_dir):
    """TimeZoneId -> standard (non-DST) offset in hours."""
    offsets = {}
    with open(fetch(dump_dir, "timeZones.txt"), encoding="utf-8-sig") as f:
        next(f)  # header
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 5:
                try:
                    offsets[parts[1]] = float(parts[4])
                except ValueError:
                    pass
    return offsets


def has_cyrillic(text):
    return any("\u0400" <= ch <= "\u04ff" for ch in text)


def load_dump(dump_dir, country, include_zero_pop):
    """Populated places of one country: dicts with name, coords, aliases..."""
    admin1 = load_admin1(dump_dir)
    offsets = load_raw_offsets(dump_dir)

    places = []
    with open(fetch(dump_dir, country + ".txt"), encoding="utf-8") as f:
        for line in f:
            c = line.rstrip("\n").split("\t")
            if len(c) < 19 or c[6] != "P" or c[8] != country:
                continue
            population = int(c[14] or 0)
            feature = c[7]
            is_seat = feature.startswith("PPLA")
            if population <= 0 and not (include_zero_pop or is_seat):
                continue

            raw_alt = [a.strip() for a in c[3].split(",") if a.strip()]
            cyrillic = [a for a in raw_alt if has_cyrillic(a)]

            state = admin1.get(c[8] + "." + c[10], "")
            # The existing data drops the "Oblast" suffix; keep that shape so a
            # state name is spelled one way only.
            if state.endswith(" Oblast"):
                state = state[:-len(" Oblast")]

            places.append({
                "place_name": c[2] or c[1],
                "aliases": raw_alt,
                "cyrillic": cyrillic,
                "state": state,
                "latitude": round(float(c[4]), 4),
                "longitude": round(float(c[5]), 4),
                "timezone_hours": offsets.get(c[17], 0.0),
                "population": population,
            })
    return places


def build_aliases(place):
    """Latin forms first, then Cyrillic - both are searchable after romanising."""
    seen, ordered = set(), []

    def add(alias):
        alias = alias.strip()
        if not alias or alias in seen:
            return
        seen.add(alias)
        ordered.append(alias)

    add(place["place_name"])
    for alias in place["aliases"]:
        if not has_cyrillic(alias):
            add(alias)
    for alias in place["cyrillic"]:
        add(alias)
    return ALT_SEPARATOR.join(ordered[:MAX_ALIASES])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--country", action="append", required=True,
                        help="ISO country code(s), e.g. UA (repeatable)")
    parser.add_argument("--csv", default=CSV_PATH)
    parser.add_argument("--dump-dir", default="/tmp/geonames")
    parser.add_argument("--include-zero-pop", action="store_true",
                        help="also import places whose population is unknown")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    countries = [c.upper() for c in args.country]

    with open(args.csv, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    before = len(rows)

    # Elevation is not in the place dump; keep whatever the current file has.
    def elevation_for(place):
        for row in rows:
            if row["country"] != place["country"]:
                continue
            if (abs(float(row["latitude"]) - place["latitude"]) <= 0.02
                    and abs(float(row["longitude"]) - place["longitude"]) <= 0.02):
                try:
                    return float(row["altitude/elevation"] or 0.0)
                except ValueError:
                    return 0.0
        return 0.0

    kept = [r for r in rows if r["country"] not in [
        # country names are spelled out in the CSV, not by ISO code
        {"UA": "Ukraine", "BY": "Belarus", "RU": "Russia", "MD": "Moldova",
         "KZ": "Kazakhstan", "GE": "Georgia", "AM": "Armenia",
         "AZ": "Azerbaijan", "UZ": "Uzbekistan"}.get(c, c) for c in countries]]

    added = []
    for code in countries:
        places = load_dump(args.dump_dir, code, args.include_zero_pop)
        country_name = {"UA": "Ukraine"}.get(code, code)
        print(f"{code}: {len(places)} населених пунктів у дампі", file=sys.stderr)
        # Biggest places first: the row order is the index order, and both
        # engines now fall back to it when two places share a name, so
        # "Кам'янське" offers the city before the village.
        places.sort(key=lambda p: -p["population"])
        for place in places:
            place["country"] = country_name
            added.append({
                "place_name": place["place_name"],
                "alternate_names": build_aliases(place),
                "state": place["state"],
                "country": country_name,
                "latitude": f"{place['latitude']:.5f}",
                "longitude": f"{place['longitude']:.5f}",
                "timezone_hours": str(place["timezone_hours"]),
                "altitude/elevation": str(elevation_for(place)),
            })

    result = kept + added
    print(f"було {before} рядків, прибрано {before - len(kept)}, "
          f"додано {len(added)}, стало {len(result)}", file=sys.stderr)

    if args.dry_run:
        for row in added[:5]:
            print(row)
        return

    with open(args.csv, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(result)
    print("записано", args.csv, file=sys.stderr)


if __name__ == "__main__":
    main()
