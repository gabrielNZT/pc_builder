from django import forms
from django.core.exceptions import ValidationError
from .models import Componente


class ComponenteAdminForm(forms.ModelForm):
    class Meta:
        model = Componente
        fields = '__all__'
    
    def clean_preco_estimado(self):
        preco = self.cleaned_data.get('preco_estimado')
        if preco is not None and preco < 0:
            raise ValidationError('O preço do componente não pode ser negativo.')
        return preco


class AjustarPrecoMarcaForm(forms.Form):
    percentual = forms.DecimalField(
        label='Percentual de Ajuste (%)',
        max_digits=5,
        decimal_places=2,
        help_text='Use valores positivos para aumento (ex: 10 para +10%) ou negativos para redução (ex: -5 para -5%)'
    )
