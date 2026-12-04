from django import forms

from person.models import Person

from . import models


class MemberForm(forms.ModelForm):

    class Meta:
        model = models.Member
        fields = ['person', 'entry_date', 'is_active', 'notes']
        widgets = {
            'entry_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Mostra apenas pessoas que AINDA NÃO são membros
        self.fields['person'].queryset = Person.objects.filter(
            member_profile__isnull=True
        ).order_by('full_name')


class MemberUpdateForm(forms.ModelForm):
    full_name = Person._meta.get_field('full_name').formfield(
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = models.Member
        fields = ['full_name', 'entry_date', 'is_active', 'notes']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.initial['full_name'] = self.instance.person.full_name
