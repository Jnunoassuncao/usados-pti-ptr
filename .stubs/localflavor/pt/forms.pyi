from _typeshed import Incomplete
from django.forms.fields import CharField, RegexField
from django.forms.widgets import Select

from .pt_regions import REGION_CHOICES as REGION_CHOICES

CITIZEN_CARD_NUMBER_REGEX: Incomplete
SOCIAL_SECURITY_NUMBER_MULTIPLIERS: Incomplete
SOCIAL_SECURITY_NUMBER_REGEX: Incomplete
ZIP_CODE_REGEX: Incomplete

class PTCitizenCardNumberField(CharField):
    def clean(self, value): ...
    @staticmethod
    def compute(index, value): ...

class PTRegionSelect(Select):
    def __init__(self, attrs: Incomplete | None = None) -> None: ...

class PTSocialSecurityNumberField(CharField):
    def clean(self, value): ...

class PTZipCodeField(RegexField):
    def __init__(self, **kwargs) -> None: ...
