"""
Bioinformatinio karkaso modulių registras.

Kiekvienas modulis turi formalų aprašą: tipą, entry_point, įvesties ir išvesties formatą.
Paleidimas vyksta per sequences.module_runner.run_module() — ne tiesiogiai iš view.
"""

AVAILABLE_MODULES = [
    {
        "name": "Basic Sequence Analysis",
        "slug": "basic-analysis",
        "description": "Apskaičiuoja sekos ilgį, simbolių dažnius ir GC procentą.",
        "app": "sequences",
        "type": "python",
        "entry_point": "sequences.utils.analyze_sequence",
        "input_format": ["sequence", "sequence_type"],
        "output_format": ["length", "frequencies", "gc_content"],
        "enabled": True,
    },
    {
        "name": "Needleman-Wunsch Alignment",
        "slug": "needleman-wunsch",
        "description": "Atlieka globalų sekų lygiavimą naudojant dinaminį programavimą.",
        "app": "alignment",
        "type": "python",
        "entry_point": "alignment.algorithms.needleman_wunsch",
        "input_format": [
            "sequence_1",
            "sequence_2",
            "match",
            "mismatch",
            "gap",
        ],
        "output_format": [
            "aligned_seq1",
            "aligned_seq2",
            "alignment_score",
            "score_matrix",
            "traceback_path",
        ],
        "enabled": True,
    },
    {
        "name" : "Reverse Complement",
        "slug" : "reverse-complement",
        "description" : "Apsakiciuoja DNR sekoa atvirkstine komplementaria seka",
        "app" : "sequences",
        "type" : "python",
        "entry_point" : "sequences.reverse_complement.reverse_complement",
        "input_format" : ["sequence"],
        "output_format": ["reverse_complement"],
        "enabled": True,
    },
    # Pavyzdys išoriniam moduliui (C, shell ir kt.) — įjungti, kai yra vykdomas failas:
    # {
    #     "name": "External GC Tool",
    #     "slug": "external-gc",
    #     "description": "GC skaičiavimas per išorinę programą.",
    #     "app": "external",
    #     "type": "command",
    #     "entry_point": "tools/gc_tool",
    #     "input_format": ["sequence"],
    #     "output_format": ["gc_content"],
    #     "enabled": False,
    # },
]


def get_module_by_slug(slug):
    """Grąžina modulio specifikaciją pagal slug."""
    for module in AVAILABLE_MODULES:
        if module["slug"] == slug and module.get("enabled", True):
            return module
    return None


def list_enabled_modules():
    """Moduliai, rodomi kataloge ir paleidžiami per runner."""
    return [m for m in AVAILABLE_MODULES if m.get("enabled", True)]
