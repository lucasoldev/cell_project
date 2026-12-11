from datetime import date
from html.parser import HTMLParser

import pytest
from django.test.html import parse_html
from django.urls import reverse

from areas.models import Area
from cells.models import Cell
from person.models import Person


def test_person_can_be_viewed_updated_and_deleted(client, db):
    person = Person.objects.create(
        full_name='Ana Oliveira',
        address='Rua das Flores, 10',
        gender=Person.Genders.FEMALE,
        marital_status=Person.MaritalStatuses.SINGLE,
        birth_date=date(2000, 4, 15),
        phone='11999990000',
    )

    detail = client.get(
        reverse('person_detail', kwargs={'pk': person.pk})
    )
    assert detail.status_code == 200
    assert 'Ana Oliveira' in detail.content.decode()

    update = client.post(
        reverse('person_update', kwargs={'pk': person.pk}),
        {
            'full_name': 'Ana Silva',
            'address': 'Rua Nova, 20',
            'gender': Person.Genders.FEMALE,
            'marital_status': Person.MaritalStatuses.MARRIED,
            'birth_date': '2000-04-15',
            'phone': '11999990001',
            'notes': 'Cadastro atualizado',
        },
    )
    assert update.status_code == 302
    assert update.url == reverse('person_list')
    person.refresh_from_db()
    assert person.full_name == 'Ana Silva'
    assert person.phone == '11999990001'

    deletion = client.post(
        reverse('person_delete', kwargs={'pk': person.pk})
    )
    assert deletion.status_code == 302
    assert deletion.url == reverse('person_list')
    assert not Person.objects.filter(pk=person.pk).exists()

def test_create_person_saves_record_and_redirects_to_list(client, db):
    response = client.post(
        reverse('person_create'),
        {
            'full_name': 'Ana Oliveira',
            'address': 'Rua das Flores, 10',
            'gender': Person.Genders.FEMALE,
            'marital_status': Person.MaritalStatuses.SINGLE,
            'birth_date': '2000-04-15',
            'phone': '11999990000',
            'notes': '',
        },
    )

    assert response.status_code == 302
    assert response.url == reverse('person_list')
    assert Person.objects.filter(
        full_name='Ana Oliveira', phone='11999990000'
    ).exists()

def test_person_list_filters_names_without_hiding_other_matches(client, db):
    Person.objects.create(
        full_name='Ana Oliveira',
        address='Rua A',
        gender=Person.Genders.FEMALE,
        marital_status=Person.MaritalStatuses.SINGLE,
        birth_date=date(2000, 4, 15),
        phone='1111111111',
    )
    Person.objects.create(
        full_name='Ana Souza',
        address='Rua B',
        gender=Person.Genders.FEMALE,
        marital_status=Person.MaritalStatuses.SINGLE,
        birth_date=date(2001, 5, 20),
        phone='2222222222',
    )
    Person.objects.create(
        full_name='Bruno Lima',
        address='Rua C',
        gender=Person.Genders.MALE,
        marital_status=Person.MaritalStatuses.MARRIED,
        birth_date=date(1998, 8, 3),
        phone='3333333333',
    )

    response = client.get(reverse('person_list'), {'full_name': 'ana'})

    assert response.status_code == 200
    assert [person.full_name for person in response.context['persons']] == [
        'Ana Oliveira',
        'Ana Souza',
    ]


@pytest.mark.parametrize(
    ('field', 'choices', 'submitted', 'saved'),
    [
        ('gender', Person.Genders.values, 'M', 'F'),
        ('marital_status', Person.MaritalStatuses.values, 'MARRIED', 'SINGLE'),
    ],
)
def test_radio_choices_on_create_and_edit(admin_client, field, choices, submitted, saved):
    class RadioInputs(HTMLParser):
        def __init__(self):
            super().__init__()
            self.options = {}

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == 'input' and attrs.get('name') == field:
                assert attrs['type'] == 'radio'
                assert 'required' in attrs
                self.options[attrs['value']] = 'checked' in attrs

    def assert_options(response, selected=None):
        parser = RadioInputs()
        parser.feed(response.content.decode())
        assert parser.options == {choice: choice == selected for choice in choices}

    create_url = reverse('person_create')
    assert_options(admin_client.get(create_url))
    missing = admin_client.post(create_url, {})
    assert missing.context['form'].has_error(field, 'required')
    invalid = admin_client.post(create_url, {field: submitted})
    assert_options(invalid, submitted)

    person = Person.objects.create(
        full_name='Ana Oliveira', address='Rua A', gender='F',
        marital_status='SINGLE', birth_date=date(2000, 4, 15), phone='11999990000',
    )
    edit_url = reverse('person_update', args=[person.pk])
    assert_options(admin_client.get(edit_url), saved)


@pytest.fixture
def person_data():
    return dict(full_name='Ana', gender='F', marital_status='SINGLE',
                birth_date='2000-04-15', phone='11999990000')


def test_address_optional_on_create_and_edit(admin_client, person_data):
    create = reverse('person_create')
    label = '<label for="id_address" class="form-label"><i class="bi bi-house"></i> Endereço</label>'
    assert parse_html(label) in parse_html(admin_client.get(create).content.decode())

    assert admin_client.post(create, person_data).status_code == 302
    person = Person.objects.get(full_name='Ana')
    assert person.address == ''
    edit = reverse('person_update', args=[person.pk])
    for url in (create, edit):
        response = admin_client.get(url)
        assert not response.context['form'].fields['address'].required
        html = response.content.decode().split('name="address"', 1)[1].split('>', 1)[0]
        assert 'required' not in html
    for address in ('Rua A', 'Rua B', ''):
        assert admin_client.post(edit, {**person_data, 'address': address}).status_code == 302
        person.refresh_from_db()
        assert person.address == address
        assert admin_client.get(edit).context['form']['address'].value() == address

    detail = admin_client.get(reverse('person_detail', args=[person.pk]))
    assert parse_html(
        '<tr><th scope="row">Endereço</th><td><i class="bi bi-house me-1"></i> —</td></tr>'
    ) in parse_html(detail.content.decode())


def test_person_without_address_can_visit_and_join(admin_client, person_data):
    assert admin_client.post(reverse('person_create'), {**person_data, 'address': ''}).status_code == 302
    person = Person.objects.get(full_name='Ana')
    area = Area.objects.create(color=Area.AreaColor.AZUL)
    cell = Cell.objects.create(name='Origem', area=area)
    day = '2026-01-10'
    visit = admin_client.post(reverse('visitor_create'), dict(person=person.pk, cell=cell.pk, visit_date=day))
    assert visit.status_code == 302
    assert person.visits.filter(cell=cell).exists()
    member = admin_client.post(reverse('member_create'), dict(person=person.pk, entry_date=day, is_active='on'))
    assert member.status_code == 302
    membership = admin_client.post(reverse('cell_member_create'), dict(
        member=person.member_profile.pk, cell=cell.pk, start_date=day, is_active='on',
    ))
    assert membership.status_code == 302
    assert person.member_profile.cell_memberships.filter(cell=cell, is_active=True).exists()
