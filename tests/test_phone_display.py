import pytest
from django.urls import reverse

from person.models import Person


@pytest.mark.parametrize(
    ('raw', 'display'),
    [
        ('11912345678', '(11)91234-5678'),
        ('(01) 91234.5678', '(01)91234-5678'),
        ('(11)91234-5678', '(11)91234-5678'),
        ('(11) 1234-5678', '(11) 1234-5678'),
        ('+55 11 91234-5678', '+55 11 91234-5678'),
        ('', ''),
    ],
)
def test_phone_display(raw, display):
    assert Person(phone=raw).formatted_phone == display


@pytest.mark.parametrize(
    ('create', 'edit', 'listing'),
    [
        ('person_create', 'person_update', 'person_list'),
        (
            'admin:person_person_add',
            'admin:person_person_change',
            'admin:person_person_changelist',
        ),
    ],
)
def test_phone_through_person_screens(admin_client, create, edit, listing):
    data = dict(
        full_name='Ana',
        address='Rua A',
        phone='11912345678',
        birth_date='2000-01-01',
        gender='F',
        marital_status='SINGLE',
    )
    assert admin_client.post(reverse(create), data).status_code == 302
    person = Person.objects.get(full_name='Ana')
    edit_url = reverse(edit, args=[person.pk])
    assert (
        'value="(11)91234-5678"' in admin_client.get(edit_url).content.decode()
    )
    data.update(full_name='Ana Silva', phone='(11)91234-5678')
    assert admin_client.post(edit_url, data).status_code == 302
    person.refresh_from_db()
    assert person.phone == '11912345678'
    response = admin_client.get(reverse(listing), {'q': person.phone})
    assert '(11)91234-5678' in response.content.decode()
    data.update(phone='(21) 98765-4321', full_name='')
    assert (
        'value="(21) 98765-4321"'
        in admin_client.post(edit_url, data).content.decode()
    )
    data['full_name'] = 'Ana'
    assert admin_client.post(edit_url, data).status_code == 302
    assert (
        'value="(21)98765-4321"' in admin_client.get(edit_url).content.decode()
    )


def test_edit_keeps_legacy_landline_spacing(admin_client):
    raw = ' (11) 1234-5678 '
    data = dict(
        full_name='Ana',
        address='Rua A',
        phone=raw,
        birth_date='2000-01-01',
        gender='F',
        marital_status='SINGLE',
    )
    person = Person.objects.create(**data)
    data['full_name'] = 'Ana Silva'
    url = reverse('person_update', args=[person.pk])
    assert admin_client.post(url, data).status_code == 302
    person.refresh_from_db()
    assert person.phone == raw
