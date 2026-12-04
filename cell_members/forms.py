from django import forms

from . import models


class CellMemberForm(forms.ModelForm):

    class Meta:
        model = models.CellMember
        fields = [
            'member',
            'cell',
            'role',
            'start_date',
            'end_date',
            'is_active',
            'notes',
        ]
        labels = {'end_date': 'Data de saída da célula'}
        widgets = {
            'start_date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date', 'class': 'form-control'}),
        }
