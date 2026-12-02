"""
URL configuration for AgenciaTurismo project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic.base import RedirectView
from core import views

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="Turismo", permanent=False), name="home"),
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html', redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('api/experiencias/', views.ExperienciasAPI.as_view(), name='api_experiencias'),
    path('api/experiencias/<int:pk>/', views.ExperienciaAPI.as_view(), name='api_experiencia_detalle'),
    path('agencia/', views.Turismo, name='Turismo'),
    path('contacto/', views.Contacto, name='Contacto'),
    path('experiencias/', views.Experiencias, name='Experiencias'),
    path("experiencias/<int:pk>/", views.Experiencia_detalle, name="Experiencia_detalle"),
    path('experiencias/<int:pk>/reservar/', views.reservar_experiencia, name='Reservar_experiencia'),
    path("mis-reservas/", views.Mis_reservas, name="Mis_reservas"),
    path("reservas/<int:pk>/cancelar/", views.cancelar_reserva, name="Cancelar_reserva")
    
]
