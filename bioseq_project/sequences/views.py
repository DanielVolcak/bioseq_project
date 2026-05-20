from django.shortcuts import render
from .forms import SequenceInputForm
from .validators import clean_sequence, validate_sequence_by_type
from .utils import analyze_sequence

def sequence_input(request):
    if request.method == 'POST':
        form = SequenceInputForm(request.POST)

        if form.is_valid():
            sequence_1 = clean_sequence(form.cleaned_data['sequence_1'])
            sequence_2 = clean_sequence(form.cleaned_data['sequence_2'])
            sequence_type = form.cleaned_data['sequence_type']

            seq1_valid = validate_sequence_by_type(sequence_1, sequence_type)
            seq2_valid = validate_sequence_by_type(sequence_2, sequence_type)

            if not seq1_valid:
                form.add_error('sequence_1', 'Pirma seka neatitinka pasirinkto sekos tipo.')

            if not seq2_valid:
                form.add_error('sequence_2', 'Antra seka neatitinka pasirinkto sekos tipo.')

            if seq1_valid and seq2_valid:
                analysis_1 = analyze_sequence(sequence_1, sequence_type)
                analysis_2 = analyze_sequence(sequence_2, sequence_type)
                return render(request, 'sequences/input.html', {
                    'form': form,
                    'success_message': 'Sekos sėkmingai išvalytos ir patikrintos.',
                    'cleaned_sequence_1': sequence_1,
                    'cleaned_sequence_2': sequence_2,
                    'selected_type': sequence_type,
                    'analysis_1': analysis_1,
                    'analysis_2': analysis_2,

                    
                })


            

    else:
        form = SequenceInputForm()

    return render(request, 'sequences/input.html', {
        'form': form
    })