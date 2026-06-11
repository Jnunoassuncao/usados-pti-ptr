from django import forms

from core.models.necessidade_model import NecessidadeProjetoModel


class NecessidadeProjetoForm(forms.ModelForm):
    """Formulário para criar ou editar uma necessidade de projeto."""

    class Meta:
        """Metadados do formulário NecessidadeProjetoForm."""

        model = NecessidadeProjetoModel
        fields = ("ficha_equipamento", "tipo_texto", "quantidade")

    def clean(self):
        cd = super().clean()
        print(cd)
        ficha = cd.get("ficha_equipamento")
        texto = cd.get("tipo_texto") or ""  # se for None, vira string vazia
        texto = texto.strip()
        print(ficha)
        if not ficha and not texto:
            msg = "Preencha 'ficha_equipamento' OU 'tipo_texto'."
            raise forms.ValidationError(msg)
        if ficha and texto:
            msg = "Preencha apenas um dos campos, não ambos."
            raise forms.ValidationError(msg)
        return cd
