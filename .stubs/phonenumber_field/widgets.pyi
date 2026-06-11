from _typeshed import Incomplete
from django.forms.widgets import MultiWidget, TextInput
from phonenumber_field.phonenumber import PhoneNumber as PhoneNumber, to_python as to_python

class PhoneNumberPrefixWidget(MultiWidget):
    def decompress(self, value): ...

class RegionalPhoneNumberWidget(TextInput):
    input_type: str
    region: Incomplete
    def __init__(self, region: Incomplete | None = None, attrs: Incomplete | None = None) -> None: ...
    def format_value(self, value): ...
