def reverse_complement(sequence):
    complement = { 
        "A" : "T",
        "T" : "A",
        "C" : "G",
        "G" : "C",
    }
    return {
        "reverse_complement" : "".join(complement[base] for base in reversed(sequence)
        )
    }  