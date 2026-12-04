from django.db import transaction
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from . import forms, models


class MemberListView(ListView):
    model = models.Member
    template_name = 'member_list.html'
    context_object_name = 'members'

    def get_queryset(self):
        queryset = super().get_queryset()
        person_name = self.request.GET.get('person_name')

        if person_name:
            queryset = queryset.filter(person__full_name__icontains=person_name)

        return queryset


class MemberCreateView(CreateView):
    model = models.Member
    template_name = 'member_create.html'
    form_class = forms.MemberForm
    success_url = reverse_lazy('member_list')


class MemberDetailView(DetailView):
    model = models.Member
    template_name = 'member_detail.html'
    context_object_name = 'member'


class MemberUpdateView(UpdateView):
    model = models.Member
    template_name = 'member_update.html'
    form_class = forms.MemberUpdateForm
    context_object_name = 'member'
    success_url = reverse_lazy('member_list')

    @transaction.atomic
    def form_valid(self, form):
        response = super().form_valid(form)
        if 'full_name' in form.changed_data:
            person = self.object.person
            person.full_name = form.cleaned_data['full_name']
            person.save(update_fields=['full_name', 'updated_at'])
        return response


class MemberDeleteView(DeleteView):
    model = models.Member
    template_name = 'member_delete.html'
    success_url = reverse_lazy('member_list')
