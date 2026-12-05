from datetime import date, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from areas.models import Area
from cell_locations.models import CellLocation
from cell_meetings.models import CellMeeting
from cell_members.models import CellMember
from cells.models import Cell
from meeting_attendances.models import MeetingAttendance
from members.models import (
    AttendanceHistoryStart,
    Member,
    MemberAttendanceStatus,
)
from monthly_attendances.models import MonthlyAttendance
from person.models import Person
from visitors.models import Visitor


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


def test_nonregular_member_can_join_cell(admin_client, membership):
    member = membership.member
    member.is_active = False
    member.save(update_fields=['is_active'])
    cell = Cell.objects.create(name='Outra célula', area=membership.cell.area)
    response = admin_client.post(reverse('cell_member_create'), {
        'member': member.pk, 'cell': cell.pk, 'start_date': '2026-01-01', 'is_active': 'on',
    })
    assert response.status_code == 302
    link = CellMember.objects.get(member=member, cell=cell)
    assert link.is_active
    assert link.end_date is None
    assert not link.member.is_active


def test_occasional_attendance_and_backfill(admin_client, membership, settings, monkeypatch):
    class EndOfYear(date):
        @classmethod
        def today(cls):
            return cls(2026, 12, 31)

    monkeypatch.setattr('cell_meetings.models.date', EndOfYear)
    settings.ATTENDANCE_BACKFILL = True
    member = membership.member
    member.is_active = False
    member.save()
    membership.save()
    location = CellLocation.objects.create(cell=membership.cell, address='Teste')
    grid = reverse('monthly_attendance_grid', args=[membership.cell_id])
    save = reverse('save_attendance')

    def page(month):
        return admin_client.get(grid, {'year': 2026, 'month': month})

    def summary(month):
        result = MonthlyAttendance.calculate_for_member_cell_month(
            member, membership.cell, 2026, month,
        )
        result.calculate_derived_fields()
        return result.total_meetings - result.attendances, result.attendance_percentage

    # Fix the rollout month independently of when the suite is executed.
    AttendanceHistoryStart.objects.update(month=date(2026, 12, 1))
    status = MemberAttendanceStatus.objects.get(member=member)
    status.month = date(2026, 12, 1)
    status.save()
    row = f'data-id="member_{member.pk}">'
    hidden_row = f'data-id="member_{member.pk}" hidden>'
    for month in (3, 4, 5, 12):
        meetings = [
            CellMeeting.objects.create(
                cell=membership.cell, cell_location=location,
                meeting_date=date(2026, month, day),
            )
            for day in (2, 9, 16, 23)
        ]
        html = page(month).content.decode()
        assert hidden_row in html
        assert html.count(f'value="member_{member.pk}"') == 1
        assert not MeetingAttendance.objects.filter(cell_meeting__in=meetings).exists()
        assert 'Adicionar presença avulsa' in html
        if month in (3, 5):
            payload = dict(meeting_id=meetings[0].pk, member_id=member.pk, attended='true')
            for _ in range(2):
                assert admin_client.post(save, payload).status_code == 200
            assert row in page(month).content.decode()
            assert summary(month) == (3, 25)
            meetings[0].refresh_from_db()
            assert meetings[0].total_attendees == 1
        else:
            assert summary(month) == (4, 0)
    settings.ATTENDANCE_BACKFILL = False
    assert row in page(4).content.decode()
    assert row not in page(12).content.decode()
    assert summary(3) == (3, 25)
    assert summary(4) == (4, 0)
    settings.ATTENDANCE_BACKFILL = True
    assert admin_client.post(save, dict(payload, attended='false')).status_code == 200
    assert row not in page(5).content.decode()
    assert summary(5) == (4, 0)
    meetings[0].took_place = False
    meetings[0].save()
    assert admin_client.post(save, dict(payload, meeting_id=meetings[0].pk)).status_code == 400
    assert summary(12) == (3, 0)


def test_status_changes_through_panel_and_admin(admin_client, membership, monkeypatch):
    member = membership.member
    history = MemberAttendanceStatus.objects.filter(member=member)
    today = history.get().month
    next_month = (today + timedelta(days=32)).replace(day=1)
    monkeypatch.setattr(timezone, 'localdate', lambda **kwargs: next_month)
    payload = dict(entry_date='2024-01-01', full_name=member.full_name)
    assert admin_client.post(reverse('member_update', args=[member.pk]), payload).status_code == 302
    assert list(history.order_by('month').values_list('is_active', flat=True)) == [True, False]
    grid = reverse('monthly_attendance_grid', args=[membership.cell_id])
    membership.start_date = min(today, membership.start_date)
    membership.save()
    row = f'data-id="member_{member.pk}"'
    assert row in admin_client.get(grid, {'year': today.year, 'month': today.month}).content.decode()
    params = {'year': next_month.year, 'month': next_month.month}
    assert row not in admin_client.get(grid, params).content.decode()
    next_after = (next_month + timedelta(days=32)).replace(day=1)
    assert row not in admin_client.get(grid, {'year': next_after.year, 'month': next_after.month}).content.decode()
    payload.update(person=member.person_id, is_active='on')
    admin_url = reverse('admin:members_member_change', args=[member.pk])
    assert admin_client.post(admin_url, payload).status_code == 302
    assert history.count() == 2
    assert history.get(month=next_month).is_active
    assert row in admin_client.get(grid, params).content.decode()


def test_monthly_grid_groups_visits_by_person(admin_client, membership):
    cell = membership.cell
    other_cell = Cell.objects.create(name='Destino', area=cell.area)
    name = 'Visitante de teste'
    first, second = [
        Person.objects.create(full_name=name, birth_date=date(2000, 1, 1))
        for _ in range(2)
    ]
    for person, group, month, day in [
        (first, cell, 8, 8), (first, cell, 8, 15), (second, cell, 8, 15),
        (first, other_cell, 8, 22), (first, cell, 9, 19),
    ]:
        Visitor.objects.create(person=person, cell=group, visit_date=date(2026, month, day))

    location = CellLocation.objects.create(cell=cell, address='Teste')
    for day in (8, 15, 22):
        CellMeeting.objects.create(cell=cell, cell_location=location, meeting_date=date(2026, 8, day))

    response = admin_client.get(reverse('monthly_attendance_grid', args=[cell.pk]),
                                {'month': 8, 'year': 2026})
    rows = [r for r in response.context['attendance_data'] if r['type'] == 'visitor']
    assert len(rows) == 2
    dates = {r['id']: r['visit_dates'] for r in rows}
    assert dates[f'visitor_{first.pk}'] == [date(2026, 8, 8), date(2026, 8, 15)]
    assert dates[f'visitor_{second.pk}'] == [date(2026, 8, 15)]
    assert '2 visitas' in response.content.decode()
    for person, expected in [(first, [True, True, False]), (second, [False, True, False])]:
        html = response.content.decode().split(f'data-id="visitor_{person.pk}">')[1].split('</tr>')[0]
        columns = html.split('</td>')[1:4]
        assert ['Visita registrada' in column for column in columns] == expected
        assert 'attendance-check' not in html
