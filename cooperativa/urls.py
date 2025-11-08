from django.urls import path
from . import views

app_name = 'cooperativa'

urlpatterns = [
    path('', views.home, name='home'),
    path('cadastrar/', views.cadastrar_cooperado, name='cadastrar_cooperado'),
]