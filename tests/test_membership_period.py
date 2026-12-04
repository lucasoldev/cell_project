from datetime import date

import pytest
from django.urls import reverse

from areas.models import Area
from cell_locations.models import CellLocation
from cell_meetings.models import CellMeeting
from cell_members.models import CellMember
from cells.models import Cell
from meeting_attendances.models import MeetingAttendance
from members.models import Member
from person.models import Person


@pytest.fixture
def membership(db):
    area = Area.objects.create(color=Area.AreaColor.AZUL)
    cell = Cell.objects.create(name='Origem', area=area)
    person = Person.objects.create(
        full_name='Ana',
        gender='F',
        birth_date=date(2000, 1, 1),
    )
    member = Member.objects.create(person=person, entry_date=date(2024, 1, 1))
    return CellMember.objects.create(
        cell=cell, member=member, start_date=date(2024, 1, 10)
    )


def test_transfer_form_and_period_display(admin_client, membership):
    create = reverse('cell_member_create')
    assert (
        'Data de saída da célula' in admin_client.get(create).content.decode()
    )
    detail = reverse('cell_member_detail', args=[membership.pk])
    assert (
        '10/01/2024 até o momento' in admin_client.get(detail).content.decode()
    )

    edit = reverse('cell_member_update', args=[membership.pk])
    data = dict(
        member=membership.member_id,
        cell=membership.cell_id,
        start_date='2024-01-10',
        end_date='2024-01-09',
    )
    assert admin_client.post(edit, data).context['form'].has_error('end_date')
    data['end_date'] = '2024-01-17'
    assert admin_client.post(edit, data).status_code == 302
    assert (
        '10/01/2024 a 17/01/2024' in admin_client.get(detail).content.decode()
    )

    destination = Cell.objects.create(
        name='Destino', area=membership.cell.area
    )
    data.update(
        cell=destination.pk,
        start_date='2024-01-18',
        end_date='',
        is_active='on',
    )
    assert admin_client.post(create, data).status_code == 302
    page = admin_client.get(reverse('cell_member_list')).content.decode()
    assert '10/01/2024 a 17/01/2024' in page
    assert '18/01/2024 até o momento' in page
    new = CellMember.objects.get(cell=destination, member=membership.member)
    del data['is_active']
    assert (
        admin_client.post(
            reverse('cell_member_update', args=[new.pk]), data
        ).status_code
        == 302
    )
    new.refresh_from_db()
    assert new.end_date == date.today()


def test_historical_grid_and_attendance_writes(admin_client, membership):
    location = CellLocation.objects.create(
        cell=membership.cell, address='Teste'
    )
    meetings = [
        CellMeeting.objects.create(
            cell=membership.cell,
            cell_location=location,
            meeting_date=date(2024, 1, day),
        )
        for day in (3, 10, 17, 24)
    ]
    # A previously recorded presence survives a retroactive change of period.
    old_mark = MeetingAttendance.objects.create(
        cell_meeting=meetings[3], member=membership.member, attended=True
    )
    membership.end_date = date(2024, 1, 17)
    membership.is_active = False
    membership.save()
    grid = reverse('monthly_attendance_grid', args=[membership.cell_id])
    save = reverse('save_attendance')

    def mark(meeting):
        return {
            'meeting_id': str(meeting.pk),
            'member_id': str(membership.member_id),
            'attended': 'true',
        }

    assert admin_client.post(save, mark(meetings[1])).status_code == 200

    def page():
        return admin_client.get(
            grid, {'year': 2024, 'month': 1}
        ).content.decode()

    assert '50%' in page()
    assert page().count('Não se aplica') == 2
    assert admin_client.post(save, mark(meetings[0])).status_code == 400
    batch = [dict(mark(meeting), attended=True) for meeting in meetings[2:]]
    assert (
        admin_client.post(
            save, {'attendances': batch}, content_type='application/json'
        ).status_code
        == 400
    )
    assert MeetingAttendance.objects.count() == 2
    old_mark.refresh_from_db()
    assert old_mark.attended

    assert (
        admin_client.post(
            save, {'attendances': batch[:1]}, content_type='application/json'
        ).status_code
        == 200
    )
    assert '100%' in page()
    # Return for a single day with no meeting, then return on the 24th.
    for day in (20, 24):
        CellMember.objects.create(
            cell=membership.cell,
            member=membership.member,
            start_date=date(2024, 1, day),
            end_date=date(2024, 1, day),
            is_active=False,
        )
    html = page()
    assert html.count(f'data-id="member_{membership.member_id}"') == 1
    assert html.count('Não se aplica') == 1
    assert admin_client.post(save, mark(meetings[3])).status_code == 200
    # No eligible meeting in February.
    CellMember.objects.create(
        cell=membership.cell,
        member=membership.member,
        start_date=date(2024, 2, 1),
    )
    response = admin_client.get(grid, {'year': 2024, 'month': 2})
    html = response.content.decode()
    percent_cell = html.split(f'id="percent-member_{membership.member_id}">')[
        1
    ].split('</td>')[0]
    assert percent_cell.strip() == '—'
