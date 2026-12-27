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
| **Testo failas** | `tests/test_runner.py` (v2: modulių registras pakeistas tool.yaml aprašais) |

---

## Scenarijus 7: Modulio paleidimas per karkasą (NW)

| Laukas | Reikšmė |
|--------|---------|
| **Tikslas** | NW modulis per modulių runner sluoksnį |
| **Įvestis** | `slug=needleman-wunsch`, payload su `sequence_1`, `sequence_2`, scoring |
| **Veiksmas** | `run_module("needleman-wunsch", payload)` |
| **Laukiamas rezultatas** | `alignment_score=1` (ACGT vs ACT) |
| **Testo failas** | `tests/test_runner.py` (v2: modulių registras pakeistas tool.yaml aprašais) |

---

## Scenarijus 8: Neegzistuojantis modulis registre

| Laukas | Reikšmė |
|--------|---------|
| **Tikslas** | Patikrinti klaidos apdorojimą |
| **Įvestis** | `slug=neegzistuojantis-modulis` |
| **Veiksmas** | `run_module()` |
| **Laukiamas rezultatas** | `UnknownModuleError` |
| **Testo failas** | `tests/test_runner.py` (v2: modulių registras pakeistas tool.yaml aprašais) |

---

## Komandos demonstracijai

```bash
make test        # visi 8+ scenarijų testai
make test-nw     # scenarijai 1–2 (NW)
make check       # Django sistemos patikra
```

---

# v2 scenarijai (įskiepių architektūra, MSA, HMM, AlphaFold)

| Nr. | Scenarijus | Veiksmai | Laukiamas rezultatas | Automatinis testas |
| --- | --- | --- | --- | --- |
| 9 | Įrankių aprašai | Paleisti sistemą | Visi `tools/*/tool.yaml` nuskaityti, kataloge 8 įrankiai | `test_registry` |
| 10 | Klaidingas aprašas | `tool.yaml` be `entry_point` | Aiški `ToolConfigError` klaida | `test_registry` |
| 11 | FASTA įkėlimas | Įkelti 5 sekų FASTA | Dataset su 5 įrašais, pasiūlytas MAFFT | `test_datasets` |
| 12 | Neteisinga seka | DNR tipui įvesti `ACGU` | Formos klaida, Job nesukuriamas | `test_forms`, `test_jobs` |
| 13 | Netinkamas formatas | hmmbuild pateikti FASTA vietoj lygiavimo | Formos klaida | `test_pipeline` |
| 14 | Visa grandinė | FASTA → MAFFT → profilis → hmmbuild → hmmsearch | Šeimos nariai rasti, atsitiktinės sekos – ne | `test_pipeline` |
| 15 | Nėra programos | Paleisti command įrankį be MAFFT | Job būsena „Klaida“ su paaiškinimu | `test_runner` |
| 16 | Struktūra iš AlphaFold DB | UniProt P69905 | Struktūra išsaugota, pLDDT apskaičiuotas | `test_structures` |
| 17 | Pakartotinė užklausa | Tas pats P69905 antrą kartą | Imama iš savos DB, išorinis API nekviečiamas | `test_structures` |
| 18 | Nežinomas baltymas | AlphaFold DB grąžina 404 | Job klaida, DB nepakinta | `test_structures` |
