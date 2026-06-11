from django import forms
from core.models.organizacao_model import OrganizacaoModel


class OrganizacaoForm(forms.ModelForm):
    class Meta:
        model = OrganizacaoModel
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["endereco"].required = False  # deixa o campo opcional no form
