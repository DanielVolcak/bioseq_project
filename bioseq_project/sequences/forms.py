from django import forms

SEQUENCE_TYPE_CHOICES = [
    ('DNA', 'DNA'),
    ('RNA', 'RNA'),
    ('PROTEIN', 'Protein'),
]


class SequenceInputForm(forms.Form):
    sequence_1 = forms.CharField(
        label='Pirmoji seka',
        widget=forms.Textarea(
            attrs={
                'rows': 5,
                'placeholder': 'Įveskite pirmą seką',
            }
        ),
    )

    sequence_2 = forms.CharField(
        label='Antroji seka', 
        widget=forms.Textarea(
            attrs={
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
        label='Sutapimo balas',
        initial=1,
    )

    mismatch_penalty = forms.IntegerField(
        label='Nesutapimo bauda',
        initial=-1,
    )

    gap_penalty = forms.IntegerField(
        label='Tarpo bauda',
        initial=-2,
    ) 