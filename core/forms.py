from django import forms

from .models import Categoria


class FiltroExperienciasForm(forms.Form):
    q = forms.CharField(
        label="Buscar",
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Nombre o descripción",
            }
        ),
    )
    categoria = forms.ModelChoiceField(
        label="Categoría",
        queryset=Categoria.objects.order_by("nombre"),
        required=False,
        empty_label="Todas las categorías",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    ubicacion = forms.CharField(
        label="Ubicación",
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Ciudad o región",
            }
        ),
    )
    fecha = forms.DateField(
        label="Fecha",
        required=False,
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={"class": "form-control", "type": "date"},
        ),
    )
    disponibles = forms.BooleanField(
        label="Solo experiencias con cupos",
        required=False,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )
