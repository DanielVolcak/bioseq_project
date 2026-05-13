from django import forms

SEQUENCE_TYPE_CHOICES = [
    ('DNA', 'DNA'),
    ('RNA', 'RNA'),
    ('PROTEIN', 'Protein'),
]


class SequenceInputForm(forms.Form):
    sequence_1 = forms.CharField(
        label='Prima seka',
        widget=forms.Textarea(
            attrs={
                'rows': 5,
                'placeholder': 'Įveskite pirmą seką',
            }
        ),
    )

    sequence_2 = forms.CharField(
        label='Antra seka', 
        widget=forms.Textarea(
            attrs ={
                'rows': 5,
                'placeholder': 'Įveskite antrą seką',
            }
        )
    )


    sequence_type = forms.ChoiceField(
        label='Sekos tipas',
        choices=SEQUENCE_TYPE_CHOICES
    )

    match_score = forms.IntegerField(
        label='Match score',
        initial = 1
    )

    missmatch_penalty = forms.IntegerField(
        label='Missmatch penalty',
        initial = -1
    )

    gap_penalty = forms.IntegerField(
        label='Gap penalty',
        initial = -2
    ) 