from django import forms

from . import models


class PersonPhoneForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance._state.adding and self.initial.get('phone') == self.instance.phone:
            self.initial['phone'] = self.instance.formatted_phone

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not self.instance._state.adding and phone == self.instance.formatted_phone.strip():
            return self.instance.phone
        return phone


class PersonForm(PersonPhoneForm):

    class Meta:
        model = models.Person
        fields = [
            'full_name',
            'address',
            'gender',
            'marital_status',
            'birth_date',
            'phone',
            'notes',
        ]
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
        }
