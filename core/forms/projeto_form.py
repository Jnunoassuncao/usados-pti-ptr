from django import forms
from datetime import date
from core.models.projeto_model import ProjetoBeneficenciaModel


class ProjetoBeneficenciaForm(forms.ModelForm):
    class Meta:
        model = ProjetoBeneficenciaModel
        exclude: list[str] = ["estado"]  # controlamos estado noutro sítio

    def clean_data_limite(self):
        dl = self.cleaned_data["data_limite"]
        if dl < date.today():
            raise forms.ValidationError("Data-limite não pode ser no passado.")
        return dl
