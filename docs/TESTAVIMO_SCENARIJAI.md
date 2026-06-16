# Testavimo scenarijai (kursiniam darbui / LaTeX)

Formalūs, trumpi scenarijai demonstracijai ir dokumentui.

---

## Scenarijus 1: Needleman–Wunsch modulio testavimas

| Laukas | Reikšmė |
|--------|---------|
| **Tikslas** | Patikrinti globalų sekų lygiavimą per `needleman_wunsch()` |
| **Įvestis** | `sequence_1=ACGT`, `sequence_2=ACT`, `match=1`, `mismatch=-1`, `gap=-2` |
| **Veiksmas** | Kviečiama `alignment.algorithms.needleman_wunsch()` |
| **Laukiamas rezultatas** | Grąžinamas `dict` su `alignment_score`, `aligned_seq1`, `aligned_seq2`, `score_matrix`, `traceback_path`; `alignment_score=1` |
| **Testo failas** | `tests/test_needleman_wunsch.py` |
| **Paleidimas** | `make test-nw` |

---

## Scenarijus 2: Identiškų sekų lygiavimas

| Laukas | Reikšmė |
|--------|---------|
| **Tikslas** | Patikrinti pilną sutapimą |
| **Įvestis** | `sequence_1=ACGT`, `sequence_2=ACGT`, scoring parametrai: `1`, `-1`, `-2` |
| **Veiksmas** | Kviečiama `needleman_wunsch()` |
| **Laukiamas rezultatas** | `alignment_score=4`, lygiuotų sekų ilgis = 4 |
| **Testo failas** | `tests/test_needleman_wunsch.py` |

---

## Scenarijus 3: DNR validacijos klaida

| Laukas | Reikšmė |
|--------|---------|
| **Tikslas** | Patikrinti, ar atmestina netinkama DNR seka |
| **Įvestis** | Seka `ATCX`, tipas `DNA` |
| **Veiksmas** | Kviečiama `validate_sequence_by_type()` |
| **Laukiamas rezultatas** | `False` (validacija nepavyko) |
| **Testo failas** | `tests/test_validators.py` |
| **Paleidimas** | `make test` |

---

## Scenarijus 4: Sekos valymas (normalizavimas)

| Laukas | Reikšmė |
|--------|---------|
| **Tikslas** | Pašalinti tarpus ir konvertuoti į didžiąsias raides |
| **Įvestis** | `"a c\n g t"` |
| **Veiksmas** | Kviečiama `clean_sequence()` |
| **Laukiamas rezultatas** | `"ACGT"` |
| **Testo failas** | `tests/test_validators.py` |

---

## Scenarijus 5: Basic analysis modulis

| Laukas | Reikšmė |
|--------|---------|
| **Tikslas** | Patikrinti bazinę sekos analizę |
| **Įvestis** | `sequence=ACGT`, `sequence_type=DNA` |
| **Veiksmas** | Kviečiama `analyze_sequence()` |
| **Laukiamas rezultatas** | `length=4`, `gc_content=50.0`, simbolių dažniai `{A:1, C:1, G:1, T:1}` |
| **Testo failas** | `tests/test_basic_analysis.py` |

---

## Scenarijus 6: Modulio paleidimas per karkasą (run_module)

| Laukas | Reikšmė |
|--------|---------|
| **Tikslas** | Parodyti, kad modulis paleidžiamas per `run_module()`, ne tiesiogiai |
| **Įvestis** | `slug=basic-analysis`, `payload={sequence: ACGT, sequence_type: DNA}` |
| **Veiksmas** | Kviečiama `run_module()` → registras → `analyze_sequence()` |
| **Laukiamas rezultatas** | Grąžinamas analizės `dict` su `length=4` |
| **Testo failas** | `tests/test_module_runner.py` |

---

## Scenarijus 7: Modulio paleidimas per karkasą (NW)

| Laukas | Reikšmė |
|--------|---------|
| **Tikslas** | NW modulis per modulių runner sluoksnį |
| **Įvestis** | `slug=needleman-wunsch`, payload su `sequence_1`, `sequence_2`, scoring |
| **Veiksmas** | `run_module("needleman-wunsch", payload)` |
| **Laukiamas rezultatas** | `alignment_score=1` (ACGT vs ACT) |
| **Testo failas** | `tests/test_module_runner.py` |

---

## Scenarijus 8: Neegzistuojantis modulis registre

| Laukas | Reikšmė |
|--------|---------|
| **Tikslas** | Patikrinti klaidos apdorojimą |
| **Įvestis** | `slug=neegzistuojantis-modulis` |
| **Veiksmas** | `run_module()` |
| **Laukiamas rezultatas** | `UnknownModuleError` |
| **Testo failas** | `tests/test_module_runner.py` |

---

## Komandos demonstracijai

```bash
make test        # visi 8+ scenarijų testai
make test-nw     # scenarijai 1–2 (NW)
make check       # Django sistemos patikra
```
