"""
Demonstraciniai duomenys:  python manage.py load_demo

Globinų šeima iš UniProt (MSA -> HMM mokymui) ir paieškos rinkinys, kuriame
yra tolimų globinų (neuroglobinas, citoglobinas) ir visai kitų baltymų.
Jei UniProt nepasiekiamas, sukuriami sintetiniai duomenys.
"""

from django.core.management.base import BaseCommand

from datasets.services import DatasetError, create_fasta_dataset, import_from_uniprot

TRAINING = {
    "P69905": "HBA_HUMAN", "P68871": "HBB_HUMAN", "P02144": "MYG_HUMAN",
    "P69891": "HBG1_HUMAN", "P02042": "HBD_HUMAN", "P01942": "HBA_MOUSE",
    "P02088": "HBB1_MOUSE", "P02185": "MYG_PHYMC", "P01966": "HBA_BOVIN",
    "P02070": "HBB_BOVIN",
}

SEARCH = {
    "P02100": "HBE_HUMAN", "Q9NPG2": "NGB_HUMAN", "Q8WWM9": "CYGB_HUMAN",
    "P00698": "LYSC_CHICK", "P01308": "INS_HUMAN", "P0DP23": "CALM1_HUMAN",
    "P02768": "ALBU_HUMAN",
}


class Command(BaseCommand):
    help = "Įkelia demonstracinius duomenis (globinai iš UniProt)"

    def handle(self, *args, **options):
        try:
            train = import_from_uniprot(list(TRAINING), name="Globinai (mokymo rinkinys)")
            search = import_from_uniprot(list(SEARCH), name="Paieškos rinkinys (globinai + kiti)")
        except DatasetError as exc:
            message = f"UniProt nepasiekiamas ({exc}), kuriami sintetiniai duomenys"
            self.stdout.write(self.style.WARNING(message))
            from tests.helpers import make_family, make_random

            train = create_fasta_dataset("Sintetinė šeima", make_family(n=8, length=120), "PROTEIN")
            search = create_fasta_dataset(
                "Sintetinis paieškos rinkinys",
                make_family(n=3, length=120, mutation_rate=0.25) + make_random(n=5, length=120),
                "PROTEIN",
            )
        self.stdout.write(self.style.SUCCESS(f"Sukurta: {train} ir {search}"))
        self.stdout.write("Toliau: /tools/mafft/ -> hmmbuild -> hmmsearch, struktūra: P69905")
