# bioseq_project

Bendras tikslas
Galutinis tavo projektas bus:
Django žiniatinklio aplikacija biologinių sekų analizei, kur vartotojas galės:
įvesti 2 biologines sekas
pasirinkti sekos tipą
atlikti bazinę sekų analizę
paleisti Needleman–Wunsch globalų lygiavimą
pamatyti rezultatą naršyklėje
išsaugoti rezultatą į duomenų bazę
peržiūrėti ankstesnių analizių istoriją
ETAPAS 1 — Projekto karkasas
Ką darysime
sukursime Django projektą
sukursime app’us:
core
users
sequences
alignment
results
susitvarkysime settings.py
sukursime templates ir static
Ką tai duoda
Tai yra visas projekto stuburas.
Be šito nieko kito negalėsi normaliai daryti.
Kam tai reikalinga techniškai
Django projektas turi turėti:
konfigūraciją
app registraciją
šablonų katalogus
statinių failų sistemą
Jei šitas nesutvarkyta, vėliau bus daug klaidų:
Django neras template failų
URL neveiks
app nebus aktyvūs
CSS neprisikraus
Kodėl svarbu kursiniam
Tai parodo, kad projektas kuriamas moduliniu principu, o ne viename faile.
ETAPAS 2 — Bendras karkasas ir pagrindiniai puslapiai
Ką darysime
sukursime base.html
sukursime home puslapį
sukursime about puslapį
padarysime navbar
Ką tai duoda
Aplikacija jau atrodo kaip tikras web projektas, o ne tuščias Django serveris.
Kam tai reikalinga techniškai
base.html leis visiems puslapiams turėti:
bendrą antraštę
meniu
vienodą struktūrą
Tai reiškia, kad vėliau kiekvienam puslapiui nereikės kartoti to paties HTML.
Kodėl svarbu kursiniam
Tai rodo, kad:
turi vartotojo sąsajos modulį
šablonai naudojami tvarkingai
sistema turi navigaciją
ETAPAS 3 — Vartotojų sistema
Ką darysime
signup
login
logout
galbūt paprastas profile puslapis
Ką tai duoda
Kiekvienas vartotojas galės turėti savo analizių istoriją.
Kam tai reikalinga techniškai
Prisijungimas reikalingas tam, kad:
rezultatai būtų susieti su konkrečiu naudotoju
būtų galima filtruoti istoriją pagal vartotoją
sistema būtų ne vienkartinė „skaičiuoklė“, o tikra aplikacija
Django jau turi paruoštą auth sistemą, tai techniškai nereikia visko kurti nuo nulio.
Kodėl svarbu kursiniam
Tai labai sustiprina projektą, nes gali pasakyti:
sistema palaiko naudotojų autentifikavimą, todėl analizės rezultatai yra personalizuoti ir saugomi konkrečiam naudotojui.
Tai skamba daug rimčiau.
ETAPAS 4 — Sekų įvedimo forma
Ką darysime
Sukursime formą, kur vartotojas galės:
įvesti pirmą seką
įvesti antrą seką
pasirinkti sekos tipą:
DNA
RNA
Protein
pasirinkti NW parametrus:
match
mismatch
gap
Ką tai duoda
Vartotojas pagaliau galės įvesti realius duomenis analizei.
Kam tai reikalinga techniškai
Django formos padeda:
surinkti įvestį
automatiškai validuoti laukų tipus
gražiai atvaizduoti klaidas
tvarkingai gauti duomenis POST užklausoje
Kodėl svarbu kursiniam
Tai yra tavo sistemos įėjimo taškas.
Be formos nebus nei analizės, nei algoritmo paleidimo.
ETAPAS 5 — Sekų išvalymas ir validacija
Ką darysime
Sukursime funkcijas:
clean_sequence(seq)
validate_dna(seq)
validate_rna(seq)
validate_protein(seq)
Ką tai duoda
Sistema tikrins, ar vartotojas įvedė teisingą seką.
Kam tai reikalinga techniškai
Vartotojas gali įvesti:
mažąsias raides
tarpus
Enter
neteisingus simbolius
Todėl reikia:
išvalyti seką
paversti į uppercase
patikrinti leidžiamus simbolius
Be validacijos algoritmas gali veikti blogai arba lūžti.
Kodėl svarbu kursiniam
Tai rodo, kad sistema yra patikima, o ne priima bet kokią neteisingą įvestį.
ETAPAS 6 — Bazinė sekų analizė
Ką darysime
Padarysime funkcijas, kurios suskaičiuos:
sekos ilgį
simbolių dažnius
GC procentą DNA/RNA atveju
Ką tai duoda
Projektas neapsiribos tik vienu algoritmu.
Jis taps tikresniu bioinformatikos įrankiu.
Kam tai reikalinga techniškai
Šios funkcijos yra atskiros nuo NW algoritmo, todėl bus aiškiai matyti modulinė architektūra:
vienas modulis atsakingas už basic analysis
kitas už alignment
Kodėl svarbu kursiniam
Tai labai gerai atrodo aprašyme, nes gali sakyti, kad sistema turi:
pirminę sekų analizę
globalaus lygiavimo modulį
Tai jau nebe „vienas algoritmas puslapyje“, o visa mini sistema.
ETAPAS 7 — Needleman–Wunsch algoritmo realizacija
Ką darysime
Sukursime atskirą failą, pvz. alignment/algorithms.py, ir ten realizuosime:
score matricos sukūrimą
inicializaciją
matricos pildymą
traceback
galutinį alignment rezultatą
Ką tai duoda
Čia yra pagrindinė bioinformatinė tavo darbo dalis.
Kam tai reikalinga techniškai
Algoritmas turi būti laikomas atskirai nuo views.
Kodėl?
Nes:
views.py turi valdyti užklausas ir atsakymus
algoritmas turi būti atskira loginė dalis
taip jį lengviau testuoti
taip kodas tampa švaresnis
Kodėl svarbu kursiniam
Tai yra tavo stipriausia akademinė dalis.
Būtent čia galėsi aprašyti:
dinaminio programavimo principą
score matricą
traceback mechanizmą
globalų lygiavimą
ETAPAS 8 — Formos, validacijos ir algoritmo sujungimas
Ką darysime
Sujungsime viską į vieną veikiančią eigą:
vartotojas įveda duomenis →
sistema išvalo sekas →
validuoja →
atlieka basic analysis →
paleidžia NW →
parodo rezultatą
Ką tai duoda
Aplikacija pradeda realiai veikti.
Kam tai reikalinga techniškai
Iki šio etapo dalys bus atskiros.
Čia padarysime, kad jos pradėtų dirbti kartu:
forma siunčia duomenis
view apdoroja duomenis
iškviečia funkcijas iš kitų modulių
perduoda rezultatą į template
Kodėl svarbu kursiniam
Tai parodo visos sistemos veikimo grandinę.
ETAPAS 9 — Rezultatų modelis duomenų bazėje
Ką darysime
Sukursime results/models.py, pvz. modelį:
vartotojas
įvestos sekos
sekos tipas
parametrai
alignment rezultatai
score
data
Ką tai duoda
Rezultatai nebus prarasti po puslapio perkrovimo.
Kam tai reikalinga techniškai
DB modelis reikalingas tam, kad:
duomenys būtų saugomi
juos būtų galima iškviesti vėliau
būtų galima daryti istorijos puslapį
sistema būtų stateful, o ne vienkartinė
Kodėl svarbu kursiniam
Tai labai sustiprina projektą, nes tavo sistema tampa ne šiaip demonstracija, o aplikacija su duomenų saugojimu.
ETAPAS 10 — Rezultato išsaugojimas po analizės
Ką darysime
Kai analizė bus paleista, automatiškai sukursime įrašą DB.
Ką tai duoda
Kiekvienas paleidimas bus išsaugotas.
Kam tai reikalinga techniškai
Tai sujungia business logic su database layer:
vartotojo įvestis
algoritmo rezultatas
modelio objektas DB
Kodėl svarbu kursiniam
Parodo, kad sistema ne tik paskaičiuoja, bet ir valdo rezultatus.
ETAPAS 11 — Rezultato puslapis
Ką darysime
Sukursime puslapį, kuriame bus rodoma:
originalios sekos
pasirinktas tipas
NW parametrai
basic analysis
aligned sekos
score
Ką tai duoda
Vartotojas gaus aiškų, suprantamą išvesties vaizdą.
Kam tai reikalinga techniškai
Template turi priimti duomenis iš view ir parodyti juos HTML formatu.
Kodėl svarbu kursiniam
Tai yra vizualus įrodymas, kad sistema veikia.
ETAPAS 12 — Analizių istorija
Ką darysime
Sukursime puslapį, kuriame vartotojas matys:
ankstesnius paleidimus
datą
score
galimybę atsidaryti konkretų rezultatą
Ką tai duoda
Sistema taps naudinga ne tik vienkartinei demonstracijai.
Kam tai reikalinga techniškai
Čia reikės:
užklausų į DB
filtravimo pagal vartotoją
detalės peržiūros pagal id
Kodėl svarbu kursiniam
Tai labai gera funkcija, nes parodo, kad yra:
duomenų bazė
įrašų valdymas
navigacija tarp rezultatų
ETAPAS 13 — Dizaino sutvarkymas
Ką darysime
šiek tiek CSS
tvarkingesnės formos
gražesni blokai rezultatams
aiškesnis navbar
Ką tai duoda
Sistema atrodys daug tvarkingiau.
Kam tai reikalinga techniškai
Frontend dalis leidžia pagerinti:
naudojamumą
skaitomumą
rezultatų pateikimą
Kodėl svarbu kursiniam
Dėstytojui daug maloniau žiūrėti į tvarkingą sistemą negu į pliką HTML.
ETAPAS 14 — Testavimas su pavyzdžiais
Ką darysime
Tikriname:
ar validacija veikia
ar NW teisingai skaičiuoja
ar rezultatai saugomi
ar istorija rodo teisingus įrašus
Ką tai duoda
Mažiau klaidų galutiniame variante.
Kam tai reikalinga techniškai
Reikia įsitikinti, kad:
kiekviena projekto dalis dirba teisingai
moduliai tarpusavyje nesugenda
nėra loginių klaidų
Kodėl svarbu kursiniam
Galėsi parodyti testinius pavyzdžius ir aprašyti, kaip sistema buvo tikrinta.
ETAPAS 15 — Medžiaga kursiniam aprašui
Ką darysime
Pasiruošime:
architektūros aprašymą
modulių aprašymą
algoritmo veikimo aprašymą
ekrano nuotraukas
rezultatų pavyzdžius
Ką tai duoda
Turėsi ne tik kodą, bet ir medžiagą pačiam darbui.
Kam tai reikalinga techniškai
Techniškai čia jau mažiau programavimo, daugiau dokumentavimo:
kokie moduliai sukurti
kaip juda duomenys per sistemą
kokie modeliai naudojami
kaip veikia algoritmas
Kodėl svarbu kursiniam
Nes kursinis yra ne tik kodas, bet ir paaiškinimas, ką padarei.
Visa eiga vienu sakiniu
Visa sistema veiks taip:
vartotojas prisijungia → įveda 2 sekas → sistema išvalo ir patikrina duomenis → paskaičiuoja basic analysis → paleidžia Needleman–Wunsch → parodo rezultatą → išsaugo į DB → vartotojas vėliau mato istorijoje
Kodėl tokia etapų tvarka gera
Nes ji eina nuo:
projekto pagrindo
vartotojo sąsajos
duomenų įvedimo
duomenų tikrinimo
analizės
algoritmo
išsaugojimo
istorijos
Tai reiškia, kad kiekvienas naujas žingsnis remiasi ankstesniu.
Taip daug mažesnė tikimybė pasimesti.
Kokie etapai yra svarbiausi techniškai
Jei žiūrėti grynai iš techninės pusės, svarbiausi yra:
projekto karkasas — kad viskas apskritai veiktų
formos ir validacija — kad gautum teisingą įvestį
NW algoritmas — pagrindinė logika
rezultatų modelis — kad duomenys išliktų
history/detail views — kad sistema būtų pilna
Ką kiekvienas modulis techniškai reiškia
core
Reikalingas bendriems puslapiams ir navigacijai.
users
Reikalingas autentifikacijai ir analizių susiejimui su naudotoju.
sequences
Reikalingas įvedimui, sekų valymui, validacijai, basic analysis.
alignment
Reikalingas grynam algoritmo kodui.
results
Reikalingas DB modeliui, istorijai, rezultatų peržiūrai.
