from django.contrib import admin

from . import models
from .forms import PersonPhoneForm


class PersonAdmin(admin.ModelAdmin):
    form = PersonPhoneForm
    list_display = (
        'full_name',
        'formatted_phone',
        'gender',
        'marital_status',
        'birth_date',
    )
    search_fields = ('full_name', 'phone')
    list_filter = ('gender', 'marital_status')

    @admin.display(description='Telefone', ordering='phone')
    def formatted_phone(self, person):
        return person.formatted_phone


admin.site.register(models.Person, PersonAdmin)
