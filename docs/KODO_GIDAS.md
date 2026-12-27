# Kaip skaityti kodą (v2)

Rekomenduojama tvarka – nuo aprašo iki rezultato. Kiekvienas žingsnis – vienas failas.

| # | Failas | Ką suprasti |
| --- | --- | --- |
| 1 | `tools/mafft/tool.yaml` | Kaip atrodo įrankio aprašas: įvestys, išvestys, komanda |
| 2 | `tools/needleman-wunsch/tool.yaml` | Python tipo įrankis, `alphabet: $sequence_type`, `internal`, `keys` |
| 3 | `toolkit/registry.py` | Kaip aprašai nuskaitomi ir tikrinami (`parse_tool`, `load_tools`) |
| 4 | `toolkit/forms.py` | Kaip iš aprašo atsiranda forma (`FIELD_BUILDERS`, `ToolForm.clean`) |
| 5 | `toolkit/views.py` | Vienas view visiems įrankiams (`tool_run`) |
| 6 | `toolkit/tasks.py` | Job sukūrimas ir vykdymas (`submit_job`, `run_job`) |
| 7 | `toolkit/runner.py` | Python ir command vykdymas, vietos žymės (`build_command`) |
| 8 | `datasets/models.py` | Dataset ir Job – ką saugome DB |
| 9 | `toolkit/render.py` + `templates/toolkit/outputs/` | Rezultatų rodymas pagal tipą |
| 10 | `structures/services.py` | Sava struktūrų DB: pirma DB, tada AlphaFold |
| 11 | `alignment/profile.py` | Entropija ir konservatyvumas (bioinformatinė dalis) |
| 12 | `tests/test_pipeline.py` | Visa grandinė viename teste – geras apibendrinimas |

## Klausimai sau (vadovas gali paklausti)

- Kodėl `runner.py` nėra nė vieno įrankio pavadinimo? Kas būtų, jei reikėtų pridėti Clustal Omega?
- Kaip forma žino, kad hmmbuild galima paduoti tik lygiavimą, o ne FASTA?
- Kodėl komanda paleidžiama be `shell=True`? Kas galėtų nutikti su `shell=True`?
- Kur saugomi failai, o kur metaduomenys? Kodėl ne viskas DB?
- Ką daro `transaction.on_commit` ir kodėl užduotis paleidžiama tik po jo?
- Kas pasikeistų, jei `ImmediateBackend` pakeistume foniniu?
- Kodėl pLDDT skaičiuojamas iš B-faktoriaus stulpelio?
- Kaip įrodyti, kad naujam įrankiui branduolio keisti nereikia? (`git diff` po naujo tool.yaml)

## Ko dar nėra (sąmoningai)

- Darbo tėkmių (workflows) išsaugojimo – įrankiai jungiami rankiniu būdu per istoriją.
- Naudotojų paskyrų – visa istorija bendra.
- Foninio vykdymo – užduotys vykdomos iš karto (ImmediateBackend).
- Naujų struktūrų prognozavimo – tik AlphaFold DB (AlphaFold Server neturi API).
