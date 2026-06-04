from django.shortcuts import render

from sequences.modules import list_enabled_modules


def home(request):
    return render(request, 'core/home.html')


def about(request):
    return render(request, 'core/about.html')


def modules_view(request):
    """Rodo integruotų modulių katalogą (formalus modulio aprašas)."""
    return render(request, 'core/modules.html', {
        'modules': list_enabled_modules(),
    })
