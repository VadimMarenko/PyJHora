from jhora import const, utils
from jhora.panchanga import drik
from jhora.horoscope.chart import ashtakavarga, charts, house, strength
from jhora.horoscope.dhasa.graha import vimsottari

AVASTHA_MULTIPLIER_MAP = const.AVASTHA_MULTIPLIER_MAP
MOOLATRIKONA_SIGN = const.MOOLATRIKONA_SIGN
PAPA_HOUSES = const.PAPA_HOUSES
PAPA_HOUSE_WEIGHTS = const.PAPA_HOUSE_WEIGHTS
PAPA_PLANET_WEIGHTS = const.PAPA_PLANET_WEIGHTS
PAPA_REF_WEIGHTS = const.PAPA_REF_WEIGHTS
MARRIAGE_FOCUS_HOUSES = const.MARRIAGE_FOCUS_HOUSES

def _get_papa_avastha_multiplier(
    planet, zodiac, avastha_map=AVASTHA_MULTIPLIER_MAP, use_moolatrikona=True
):
  strength = const.house_strengths_of_planets[planet][zodiac]
  if strength == const._EXALTED_UCCHAM:
    return avastha_map.get(const._EXALTED_UCCHAM)
  if (
      use_moolatrikona
      and planet in MOOLATRIKONA_SIGN
      and MOOLATRIKONA_SIGN.get(planet) == zodiac
      and strength == const._OWNER_RULER
  ):
    return 0.25
  if planet in {7, 8}:
    return 1.0
  return avastha_map.get(strength)


def _calc_papa_samyam(
    boy_p_to_h,
    girl_p_to_h,
    avastha_map=AVASTHA_MULTIPLIER_MAP,
    use_moolatrikona=True,
    strict_ratio=True,
    max_ratio=2.0,
):
  def score_chart(p_to_h):
    breakdown = {}
    total = 0.0
    for ref, ref_mult in PAPA_REF_WEIGHTS.items():
      ref_z = p_to_h.get(ref)
      ref_score = 0.0
      for planet, p_weight in PAPA_PLANET_WEIGHTS.items():
        p_z = p_to_h.get(planet)
        house = ((p_z - ref_z) % 12) + 1
        if house in PAPA_HOUSES:
          avastha_mult = _get_papa_avastha_multiplier(
              planet,
              p_z,
              avastha_map=avastha_map,
              use_moolatrikona=use_moolatrikona,
          )
          ref_score += (
              PAPA_HOUSE_WEIGHTS.get(house) * p_weight * avastha_mult * ref_mult
          )
      breakdown[ref] = round(ref_score, 3)
      total += ref_score
    return round(total, 3), breakdown

  boy_total, boy_breakdown = score_chart(boy_p_to_h)
  girl_total, girl_breakdown = score_chart(girl_p_to_h)

  if girl_total > 0:
    ratio = round(boy_total / girl_total, 3)
  else:
    ratio = 1.0 if boy_total == 0 else float('inf')

  basic_compatible = boy_total >= girl_total
  strict_compatible = basic_compatible and (
      boy_total <= max_ratio * girl_total if girl_total > 0 else boy_total == 0
  )
  compatible = strict_compatible if strict_ratio else basic_compatible

  return {
      'boy_total': boy_total,
      'boy_breakdown': boy_breakdown,
      'girl_total': girl_total,
      'girl_breakdown': girl_breakdown,
      'boy_to_girl_ratio': ratio,
      'basic_compatible': basic_compatible,
      'strict_compatible': strict_compatible,
      'compatible': compatible,
  }
# ============================================================================
# PyJHora-based Dosha Samyam
# ============================================================================
# This calculation uses full birth data so PyJHora can calculate Bhava Bala,
# Shadbala, Ashtakavarga, D9, longevity, and Vimshottari Maha-Dasha boundaries.

MAHA_NAKSHATRAS = {
  5: 'Mrigashira',
  10: 'Magha',
  15: 'Swati',
  17: 'Anuradha',
}


def _classify_pyjhora_bhava(bhava_bala_ratio, sav_value):
  """Classify one bhava without inventing a weighted aggregate.

  Bhava Bala is the primary measurement. SAV is independent confirmation.
  Mixed evidence is kept as 'adequate' instead of being forced into a score.
  """
  bhava_meets = float(bhava_bala_ratio) >= 1.0
  sav_strong = int(sav_value) >= 30
  sav_weak = int(sav_value) < 25
  if bhava_meets and sav_strong:
    return 'strong'
  if not bhava_meets and sav_weak:
    return 'weak'
  return 'adequate'


def _samya_jd(dob, tob):
  return utils.julian_day_number(dob, tob)


def _samya_positions(jd, place, divisional_chart_factor=1):
  return charts.divisional_chart(
      jd, place, divisional_chart_factor=divisional_chart_factor
  )[:const._pp_count_upto_ketu]


def _samya_planet_to_sign(planet_positions):
  return {planet: position[0] for planet, position in planet_positions}


def _samya_chart_1d(planet_positions):
  return utils.get_house_planet_list_from_planet_positions(planet_positions)


def _samya_house_sign(asc_sign, house_number):
  return (asc_sign + house_number - 1) % 12


def _samya_dignity_name(code):
  return const.house_strength_types.get(code, str(code))


def _build_pyjhora_bhava_profile(dob, tob, place):
  """Build the D1 strength profile of all twelve bhavas using PyJHora.

  Bhava Bala and SAV determine the classification. House-lord Shadbala and
  dignity are explanatory evidence only; they are not added again because
  lord strength already contributes to Bhava Bala.
  """
  jd = _samya_jd(dob, tob)
  pp = _samya_positions(jd, place, 1)
  p_to_sign = _samya_planet_to_sign(pp)
  asc_sign = p_to_sign[const._ascendant_symbol]

  bhava_virupas, bhava_rupas, bhava_ratios = strength.bhava_bala(jd, place)
  shadbala_ratios = strength.shad_bala(jd, place)[8]
  _bav, sav, _prastara = ashtakavarga.get_ashtaka_varga(_samya_chart_1d(pp))

  houses = {}
  for h in range(1, 13):
    sign = _samya_house_sign(asc_sign, h)
    lord = const.house_owners[sign]
    lord_sign = p_to_sign[lord]
    dignity_code = const.house_strengths_of_planets[lord][lord_sign]
    ratio = float(bhava_ratios[h - 1])
    sav_value = int(sav[sign])
    level = _classify_pyjhora_bhava(ratio, sav_value)
    houses[h] = {
        'house': h,
        'sign': sign,
        'lord': lord,
        'level': level,
        'bhava_bala_virupas': float(bhava_virupas[h - 1]),
        'bhava_bala_rupas': float(bhava_rupas[h - 1]),
        'bhava_bala_ratio': ratio,
        'sav': sav_value,
        'lord_shadbala_ratio': float(shadbala_ratios[lord]),
        'lord_dignity_code': dignity_code,
        'lord_dignity': _samya_dignity_name(dignity_code),
        'reasons': [
            f"Bhava Bala ratio {ratio:.2f} ({'meets' if ratio >= 1.0 else 'below'} requirement)",
            f"SAV {sav_value} ({'strong' if sav_value >= 30 else 'weak' if sav_value < 25 else 'average'})",
            f"lord {utils.PLANET_NAMES[lord]} Shadbala ratio {float(shadbala_ratios[lord]):.2f}",
            f"lord dignity {_samya_dignity_name(dignity_code)}",
        ],
    }
  return {
      'jd': jd,
      'asc_sign': asc_sign,
      'planet_positions': pp,
      'planet_to_sign': p_to_sign,
      'houses': houses,
  }


def _compare_pyjhora_bhava_levels(boy_level, girl_level):
  if boy_level == 'weak' and girl_level == 'strong':
    return 'compensated_by_girl'
  if girl_level == 'weak' and boy_level == 'strong':
    return 'compensated_by_boy'
  if boy_level == 'weak' and girl_level == 'weak':
    return 'not_compensated'
  if 'weak' in (boy_level, girl_level):
    return 'partly_compensated'
  return 'balanced'


def _compare_pyjhora_bhava_profiles(
    boy_profile, girl_profile, focus_houses=MARRIAGE_FOCUS_HOUSES
):
  """Compare like bhava with like bhava across the two horoscopes."""
  focus = set(focus_houses or [])
  comparison = {}
  not_compensated = []
  partly_compensated = []
  for h in range(1, 13):
    boy = boy_profile['houses'][h]
    girl = girl_profile['houses'][h]
    result = _compare_pyjhora_bhava_levels(boy['level'], girl['level'])
    comparison[h] = {
        'house': h,
        'boy': boy,
        'girl': girl,
        'result': result,
        'is_focus': h in focus,
    }
    if result == 'not_compensated':
      not_compensated.append(h)
    elif result == 'partly_compensated':
      partly_compensated.append(h)

  focus_not_compensated = [h for h in not_compensated if h in focus]
  if focus_not_compensated:
    verdict = 'needs_attention'
  elif not_compensated or partly_compensated:
    verdict = 'mostly_balanced'
  else:
    verdict = 'balanced'
  return {
      'comparison': comparison,
      'not_compensated_houses': not_compensated,
      'partly_compensated_houses': partly_compensated,
      'focus_not_compensated_houses': focus_not_compensated,
      'verdict': verdict,
      'compatible': not focus_not_compensated,
  }


def _d9_eighth_house_support(dob, tob, place):
  """D9 confirmation for Mangalya without applying D1 Bhava Bala to D9."""
  jd = _samya_jd(dob, tob)
  pp = _samya_positions(jd, place, 9)
  p_to_sign = _samya_planet_to_sign(pp)
  asc_sign = p_to_sign[const._ascendant_symbol]
  sign = _samya_house_sign(asc_sign, 8)
  lord = const.house_owners[sign]
  lord_sign = p_to_sign[lord]
  dignity_code = const.house_strengths_of_planets[lord][lord_sign]
  _bav, sav, _prastara = ashtakavarga.get_ashtaka_varga(_samya_chart_1d(pp))
  sav_value = int(sav[sign])

  dignity_good = dignity_code >= const._FRIEND
  dignity_bad = dignity_code <= const._ENEMY
  if sav_value >= 30 and dignity_good:
    level = 'strong'
  elif sav_value < 25 and dignity_bad:
    level = 'weak'
  else:
    level = 'adequate'
  return {
      'house': 8,
      'sign': sign,
      'lord': lord,
      'level': level,
      'sav': sav_value,
      'lord_dignity_code': dignity_code,
      'lord_dignity': _samya_dignity_name(dignity_code),
      'reasons': [
          f'D9 SAV {sav_value}',
          f'D9 8th lord {utils.PLANET_NAMES[lord]} dignity {_samya_dignity_name(dignity_code)}',
      ],
  }


def _calc_pyjhora_mangalya_profile(dob, tob, place, d1_profile=None):
  """Conservative Mangalya assessment from D1 and D9 eighth houses."""
  d1 = d1_profile or _build_pyjhora_bhava_profile(dob, tob, place)
  d1_h8 = d1['houses'][8]
  d9_h8 = _d9_eighth_house_support(dob, tob, place)
  if d1_h8['level'] == 'strong' and d9_h8['level'] != 'weak':
    level = 'strong'
  elif d1_h8['level'] == 'weak' and d9_h8['level'] == 'weak':
    level = 'weak'
  else:
    level = 'adequate'
  return {
      'level': level,
      'severe_dosha': level == 'weak',
      'd1_house_8': d1_h8,
      'd9_house_8': d9_h8,
  }


def _calc_pyjhora_longevity_profile(dob, tob, place):
  """Return a longevity class for matching; do not present a death age."""
  years = float(house.longevity(dob, tob, place))
  if years <= 32:
    level, name = 'short', 'alpaayu'
  elif years <= 70:
    level, name = 'middle', 'madhyaayu'
  else:
    level, name = 'long', 'poornaayu'
  return {
      'level': level,
      'class': name,
      'supportive_for_mangalya': level == 'long',
      'internal_year_result': years,
      'display_note': 'Show the class, not an exact death age.',
  }


def _pyjhora_maha_boundaries(dob, tob, place):
  _balance, rows = vimsottari.get_dhasa_antardhasa(
      dob,
      tob,
      place,
      dhasa_level_index=const.MAHA_DHASA_DEPTH.MAHA_DHASA_ONLY,
      return_exact_bounds=True,
  )
  result = []
  for row in rows:
    lords, start_jd, end_jd = row[:3]
    lord = lords[0] if isinstance(lords, (tuple, list)) else lords
    result.append({
        'lord': lord,
        'start_jd': float(start_jd),
        'end_jd': float(end_jd),
    })
  return result


def _calc_pyjhora_dasha_sandhi(
    boy_dob,
    boy_tob,
    boy_place,
    girl_dob,
    girl_tob,
    girl_place,
    maximum_days=183,
    minimum_jd=None,
    maximum_age=80,
):
  """Find marriage-relevant Maha-Dasha transitions within about six months.

  minimum_jd:
      Earliest transition date to consider. Ideally the proposed marriage
      date. If None, today's date is used.

  maximum_age:
      Ignore transitions occurring after this age for either person.

  all_matches:
      Retains every lifetime match for testing/debugging.

  matches:
      Contains only marriage-relevant matches after date/age filtering.
  """

  boy = _pyjhora_maha_boundaries(
      boy_dob, boy_tob, boy_place
  )
  girl = _pyjhora_maha_boundaries(
      girl_dob, girl_tob, girl_place
  )

  boy_birth_jd = _samya_jd(
      boy_dob, boy_tob
  )
  girl_birth_jd = _samya_jd(
      girl_dob, girl_tob
  )

  # If no proposed marriage date is supplied,
  # consider transitions from today onward.
  import datetime
  if minimum_jd is None:
    today = datetime.date.today()
    minimum_jd = utils.julian_day_number(
        drik.Date(
            today.year,
            today.month,
            today.day,
        ),
        (0, 0, 0),
    )
  all_matches = []
  relevant_matches = []

  for bi in range(len(boy) - 1):

    boy_change_jd = boy[bi]['end_jd']
    boy_age = (
        boy_change_jd - boy_birth_jd
    ) / 365.2425

    for gi in range(len(girl) - 1):

      girl_change_jd = girl[gi]['end_jd']
      girl_age = (
          girl_change_jd - girl_birth_jd
      ) / 365.2425

      gap = abs(
          boy_change_jd -
          girl_change_jd
      )

      if gap > maximum_days:
        continue

      match = {
          'boy_from': boy[bi]['lord'],
          'boy_to': boy[bi + 1]['lord'],
          'boy_date': utils.jd_to_gregorian(
              boy_change_jd
          )[:3],

          'girl_from': girl[gi]['lord'],
          'girl_to': girl[gi + 1]['lord'],
          'girl_date': utils.jd_to_gregorian(
              girl_change_jd
          )[:3],

          'difference_days': round(gap, 2),

          'boy_age': round(boy_age, 2),
          'girl_age': round(girl_age, 2),
      }

      # Keep it for diagnostic/history purposes.
      all_matches.append(match)

      # Marriage-relevant filtering.
      if boy_change_jd < minimum_jd:
        continue

      if girl_change_jd < minimum_jd:
        continue

      if (
          maximum_age is not None
          and (
              boy_age > maximum_age
              or girl_age > maximum_age
          )
      ):
        continue

      relevant_matches.append(match)

  all_matches.sort(
      key=lambda item: item[
          'difference_days'
      ]
  )

  relevant_matches.sort(
      key=lambda item: item[
          'difference_days'
      ]
  )

  return {
      'present': bool(relevant_matches),

      'maximum_days': maximum_days,
      'maximum_age': maximum_age,
      'minimum_jd': minimum_jd,

      # Public/marriage-relevant matches.
      'matches': relevant_matches,

      # Debug/testing only.
      'all_matches': all_matches,
  }


def _calc_pyjhora_mahanakshatra(dob, tob, place):
  jd = _samya_jd(dob, tob)
  star = int(drik.nakshatra(jd, place)[0])
  return {
      'nakshatra': star,
      'name': utils.NAKSHATRA_LIST[star-1],
      'traditional_exemption': star in MAHA_NAKSHATRAS,
      'normal_matching_still_shown': True,
  }


def _calc_pyjhora_dosha_samyam(
    boy_dob,
    boy_tob,
    boy_place,
    girl_dob,
    girl_tob,
    girl_place,
    focus_houses=MARRIAGE_FOCUS_HOUSES,
    dasha_sandhi_days=183,
):
  """Complete PyJHora Dosha Samyam report from full birth data."""
  boy_profile = _build_pyjhora_bhava_profile(boy_dob, boy_tob, boy_place)
  girl_profile = _build_pyjhora_bhava_profile(girl_dob, girl_tob, girl_place)
  comparison = _compare_pyjhora_bhava_profiles(
      boy_profile, girl_profile, focus_houses=focus_houses
  )
  boy_mangalya = _calc_pyjhora_mangalya_profile(
      boy_dob, boy_tob, boy_place, boy_profile
  )
  girl_mangalya = _calc_pyjhora_mangalya_profile(
      girl_dob, girl_tob, girl_place, girl_profile
  )
  boy_longevity = _calc_pyjhora_longevity_profile(boy_dob, boy_tob, boy_place)
  girl_longevity = _calc_pyjhora_longevity_profile(girl_dob, girl_tob, girl_place)
  dasha_sandhi = _calc_pyjhora_dasha_sandhi(
      boy_dob,
      boy_tob,
      boy_place,
      girl_dob,
      girl_tob,
      girl_place,
      maximum_days=dasha_sandhi_days,
  )

  special_rules = {
      'male_weak_lagna_female_strong_mangalya': (
          boy_profile['houses'][1]['level'] == 'weak'
          and girl_mangalya['level'] == 'strong'
      ),
      'female_mangalya_dosha_male_long_longevity': (
          girl_mangalya['severe_dosha']
          and boy_longevity['supportive_for_mangalya']
      ),
      'boy_weak_ninth_compensated': (
          boy_profile['houses'][9]['level'] == 'weak'
          and girl_profile['houses'][9]['level'] == 'strong'
      ),
      'girl_weak_ninth_compensated': (
          girl_profile['houses'][9]['level'] == 'weak'
          and boy_profile['houses'][9]['level'] == 'strong'
      ),
  }

  return {
      'boy_profile': boy_profile,
      'girl_profile': girl_profile,
      **comparison,
      'boy_mangalya': boy_mangalya,
      'girl_mangalya': girl_mangalya,
      'boy_longevity': boy_longevity,
      'girl_longevity': girl_longevity,
      'dasha_sandhi': dasha_sandhi,
      'boy_mahanakshatra': _calc_pyjhora_mahanakshatra(
          boy_dob, boy_tob, boy_place
      ),
      'girl_mahanakshatra': _calc_pyjhora_mahanakshatra(
          girl_dob, girl_tob, girl_place
      ),
      'special_rules': special_rules,
      # Dasha Sandhi remains an advisory warning. Mahanakshatra is reported
      # separately and does not silently bypass the normal assessment.
      'dosha_samyam_compatible': comparison['compatible'],
      'dasha_sandhi_warning': dasha_sandhi['present'],
      'overall_compatible': comparison['compatible'],
  }


__all__ = ['get_paapa_samyam', 'get_dosha_samyam']


def _jd_to_dob_tob(jd):
  """Convert a Julian day to the Date/time inputs used by legacy helpers."""
  year, month, day, hours = utils.jd_to_gregorian(jd)
  hour = int(hours)
  minutes = (hours - hour) * 60.0
  minute = int(minutes)
  second = int(round((minutes - minute) * 60.0))
  if second >= 60:
    second -= 60
    minute += 1
  if minute >= 60:
    minute -= 60
    hour += 1
  return drik.Date(year, month, day), (hour, minute, second)


def get_paapa_samyam(
    boy_jd,
    boy_place,
    girl_jd,
    girl_place,
    avastha_map=AVASTHA_MULTIPLIER_MAP,
    use_moolatrikona=True,
    strict_ratio=True,
    max_ratio=2.0,
):
  """Public Paapa Samyam API using Julian days and PyJHora places."""
  boy_positions = charts.rasi_chart(boy_jd, boy_place)
  girl_positions = charts.rasi_chart(girl_jd, girl_place)
  boy_p_to_h = utils.get_planet_house_dictionary_from_planet_positions(
      boy_positions
  )
  girl_p_to_h = utils.get_planet_house_dictionary_from_planet_positions(
      girl_positions
  )
  return _calc_papa_samyam(
      boy_p_to_h,
      girl_p_to_h,
      avastha_map=avastha_map,
      use_moolatrikona=use_moolatrikona,
      strict_ratio=strict_ratio,
      max_ratio=max_ratio,
  )


def get_dosha_samyam(
    boy_jd,
    boy_place,
    girl_jd,
    girl_place,
    focus_houses=MARRIAGE_FOCUS_HOUSES,
    dasha_sandhi_days=183,
):
  """Public Dosha Samyam API using Julian days and PyJHora places."""
  boy_dob, boy_tob = _jd_to_dob_tob(boy_jd)
  girl_dob, girl_tob = _jd_to_dob_tob(girl_jd)
  return _calc_pyjhora_dosha_samyam(
      boy_dob,
      boy_tob,
      boy_place,
      girl_dob,
      girl_tob,
      girl_place,
      focus_houses=focus_houses,
      dasha_sandhi_days=dasha_sandhi_days,
  )


if __name__ == '__main__':
  boy_dob = drik.Date(1994, 10, 14)
  boy_tob = (3, 28, 0)
  boy_place = drik.Place('Al Khubar', 26.28, 50.21, 3.0)
  boy_jd = utils.julian_day_number(boy_dob, boy_tob)
  girl_dob = drik.Date(1996, 12, 7)
  girl_tob = (10, 34, 0)
  girl_place = drik.Place('Chennai,India', 13.03862, 80.261818, 5.5)
  girl_jd = utils.julian_day_number(girl_dob, girl_tob)

  papa_res = get_paapa_samyam(
      boy_jd,
      boy_place,
      girl_jd,
      girl_place,
      strict_ratio=True,
      max_ratio=2.0,
  )

  print('=== 1. PAPA SAMYAM ===')
  print(f"Boy Total  : {papa_res['boy_total']}  {papa_res['boy_breakdown']}")
  print(f"Girl Total : {papa_res['girl_total']}  {papa_res['girl_breakdown']}")
  print(
      f"Ratio (B/G): {papa_res['boy_to_girl_ratio']} | Basic:"
      f" {papa_res['basic_compatible']} | Strict (<=2x):"
      f" {papa_res['strict_compatible']}"
  )
  print(f"Papa Match : {papa_res['compatible']}\n")

  # ----------------------------------------------------------------------
  # PyJHora Dosha Samyam: astrological Bhava/D9/longevity/dasha assessment.
  # ----------------------------------------------------------------------
  print('\n=== 2. PYJHORA DOSHA SAMYAM (FULL BIRTH-DATA TEST) ===')

  pyjhora_res = get_dosha_samyam(
      boy_jd,
      boy_place,
      girl_jd,
      girl_place,
      focus_houses=MARRIAGE_FOCUS_HOUSES,
      dasha_sandhi_days=183,
  )

  print(
      f"{'House':<6} {'Boy':<10} {'Girl':<10} {'Compensation':<24} "
      f"{'Boy BB':>7} {'Girl BB':>7} {'Boy SAV':>8} {'Girl SAV':>9}"
  )
  for h, info in pyjhora_res['comparison'].items():
    boy = info['boy']
    girl = info['girl']
    print(
        f"{h:<6} {boy['level']:<10} {girl['level']:<10} "
        f"{info['result']:<24} {boy['bhava_bala_ratio']:>7.2f} "
        f"{girl['bhava_bala_ratio']:>7.2f} {boy['sav']:>8} {girl['sav']:>9}"
    )

  print('\nPyJHora Verdict          :', pyjhora_res['verdict'])
  print('Not Compensated Houses  :', pyjhora_res['not_compensated_houses'])
  print('Focus Houses Needing Care:', pyjhora_res['focus_not_compensated_houses'])
  print('Boy Mangalya            :', pyjhora_res['boy_mangalya']['level'])
  print('Girl Mangalya           :', pyjhora_res['girl_mangalya']['level'])
  print('Boy Longevity Class     :', pyjhora_res['boy_longevity']['class'])
  print('Girl Longevity Class    :', pyjhora_res['girl_longevity']['class'])
  print(
      'Dasha Sandhi Present    :',
      pyjhora_res['dasha_sandhi']['present']
  )

  if pyjhora_res['dasha_sandhi']['present']:
    for m in pyjhora_res['dasha_sandhi']['matches']:
      print(
          '  Boy:',
          utils.PLANET_NAMES[m['boy_from']],
          '->',
          utils.PLANET_NAMES[m['boy_to']],
          m['boy_date'],
          '| Girl:',
          utils.PLANET_NAMES[m['girl_from']],
          '->',
          utils.PLANET_NAMES[m['girl_to']],
          m['girl_date'],
          '| Gap:',
          m['difference_days'],
          'days'
      )
  print('Boy Mahanakshatra       :', pyjhora_res['boy_mahanakshatra'])
  print('Girl Mahanakshatra      :', pyjhora_res['girl_mahanakshatra'])
  print('Special Rules           :', pyjhora_res['special_rules'])
  print('PyJHora Overall Match   :', pyjhora_res['overall_compatible'])
