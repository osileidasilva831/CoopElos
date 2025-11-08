from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import cache_page
from django.conf import settings
from django.core.cache import cache
from .forms import CooperadoForm
from .models import Cooperado, AtividadeProfissional


@login_required
@cache_page(settings.CACHE_TIMEOUT)
def home(request):
    # Get cached statistics or compute them
    stats_cache_key = 'cooperativa_stats'
    stats = cache.get(stats_cache_key)
    
    if stats is None:
        stats = {
            'total_cooperados': Cooperado.objects.count(),
            'cooperados_ativos': Cooperado.objects.filter(is_active=True).count(),
            'cooperados_inadimplentes': Cooperado.objects.filter(is_inadimplente=True).count(),
            'atividades': AtividadeProfissional.objects.select_related().all()
        }
        cache.set(stats_cache_key, stats, settings.CACHE_TIMEOUT)
    
    return render(request, 'cooperativa/home.html', stats)

@login_required
def cadastrar_cooperado(request):
    if request.method == 'POST':
        form = CooperadoForm(request.POST, request.FILES)
        if form.is_valid():
            cooperado = form.save()
            # Invalidate cache when a new cooperado is added
            cache.delete('cooperativa_stats')
            return redirect('cooperativa:home')
    else:
        form = CooperadoForm()
    
    return render(request, 'cooperativa/cooperado_form.html', {
        'form': form
    })