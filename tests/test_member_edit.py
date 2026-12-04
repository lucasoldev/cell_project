from datetime import date

import pytest
from django.urls import reverse

from members.models import Member
from person.models import Person


@pytest.fixture
def member(db):
    person = Person.objects.create(
        full_name='Ana Lima', birth_date=date(1990, 2, 1),
        phone='11912345678', gender='F', marital_status='SINGLE', address='Rua A',
    )
    return Member.objects.create(person=person, entry_date=date(2020, 3, 4))


def test_edit_member_name(admin_client, member):
    other = Person.objects.create(
        full_name='Ana Silva', birth_date=date(1985, 5, 1),
        phone='11923456789', gender='F', marital_status='SINGLE', address='Rua B',
    )
    url = reverse('member_update', args=[member.pk])
    html = admin_client.get(url).content.decode()
    assert 'name="full_name"' in html
    assert 'value="Ana Lima"' in html
    assert 'name="person"' not in html
    person_id = member.person_id
    data = dict(entry_date='2020-03-04', is_active='on', notes='Atualizado')
    for name in ('Ana Lima', other.full_name):
        response = admin_client.post(url, dict(data, full_name=name, person=other.pk))
        assert response.status_code == 302
        member.refresh_from_db()
        assert member.notes == 'Atualizado'
        assert member.person_id == person_id
        assert member.person.full_name == name


@pytest.mark.parametrize(('name', 'entry_date', 'field'), [
    ('', '2020-03-04', 'full_name'),
    ('Ana Silva', 'inválida', 'entry_date'),
])
def test_invalid_member_edit(admin_client, member, name, entry_date, field):
    response = admin_client.post(reverse('member_update', args=[member.pk]), {
        'full_name': name, 'entry_date': entry_date, 'notes': 'Alteração',
    })
    assert response.context['form'].has_error(field)
    member.refresh_from_db()
    assert member.person.full_name == 'Ana Lima'
    assert member.notes == ''
