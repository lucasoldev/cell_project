import json
from calendar import monthrange
from datetime import date, timedelta
from itertools import groupby
from zoneinfo import ZoneInfo

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F, OuterRef, Subquery, Value
from django.db.models.functions import Coalesce
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from cell_members.models import CellMember
from cells.models import Cell
from meeting_attendances.models import MeetingAttendance
from members.models import (
    AttendanceHistoryStart,
    Member,
    MemberAttendanceStatus,
)
from visitors.models import Visitor

from . import forms, models

# ========== CRUD VIEWS (EXISTING) ==========

class CellMeetingListView(ListView):
    model = models.CellMeeting
    template_name = 'cell_meeting_list.html'
    context_object_name = 'cell_meetings'
    paginate_by = 15

    def get_queryset(self):
        queryset = super().get_queryset()
        cell_name = self.request.GET.get('cell_name')
        took_place = self.request.GET.get('took_place')

        if cell_name:
            queryset = queryset.filter(cell__name__icontains=cell_name)

        if took_place:
            queryset = queryset.filter(took_place=took_place == 'true')

        return queryset.select_related(
            'cell__area', 'cell_location__host__person', 'calendar_event__event_type'
        )


class CellMeetingCreateView(CreateView):
    model = models.CellMeeting
    template_name = 'cell_meeting_create.html'
    form_class = forms.CellMeetingForm
    success_url = reverse_lazy('cell_meeting_list')


class CellMeetingDetailView(DetailView):
    model = models.CellMeeting
    template_name = 'cell_meeting_detail.html'
    context_object_name = 'cell_meeting'

    def get_queryset(self):
        return super().get_queryset().select_related(
            'cell__area', 'cell_location__host__person', 'calendar_event__event_type'
        )


class CellMeetingUpdateView(UpdateView):
    model = models.CellMeeting
    template_name = 'cell_meeting_update.html'
    form_class = forms.CellMeetingForm
    context_object_name = 'cell_meeting'
    success_url = reverse_lazy('cell_meeting_list')


class CellMeetingDeleteView(DeleteView):
    model = models.CellMeeting
    template_name = 'cell_meeting_delete.html'
    success_url = reverse_lazy('cell_meeting_list')


# ========== ATTENDANCE GRID (NEW VIEWS) ==========

def monthly_memberships(cell, first_day, last_day):
    memberships = CellMember.during(cell, first_day, last_day).select_related(
        'member__person'
    ).order_by('member__person__full_name', 'member_id')
    history_start = AttendanceHistoryStart.objects.values_list('month', flat=True).get()
    if settings.ATTENDANCE_BACKFILL and first_day.year == 2026 and first_day < history_start:
        status = F('member__is_active')
    else:
        history = MemberAttendanceStatus.objects.filter(
            member_id=OuterRef('member_id'), month__lte=first_day,
        ).order_by('-month')
        status = Coalesce(Subquery(history.values('is_active')[:1]), Value(True))
    return memberships.annotate(regular=status)


def member_rows(memberships, meetings, present, last_day):
    rows_by_member = {}
    for membership in memberships:
        member_id = membership.member_id
        if member_id not in rows_by_member:
            rows_by_member[member_id] = {
                'id': f'member_{member_id}',
                'name': membership.member.person.full_name,
                'type': 'member',
                'type_label': 'Membro' if membership.regular else 'Não assíduo',
                'regular': membership.regular,
                'attendances': {},
            }
        eligible = rows_by_member[member_id]['attendances']
        last_date = membership.end_date or last_day
        for meeting in meetings:
            if membership.start_date <= meeting.meeting_date <= last_date:
                eligible[meeting.pk] = (member_id, meeting.pk) in present

    return rows_by_member


@login_required
def monthly_attendance_grid(request, cell_pk):
    """Displays the monthly attendance grid for a cell"""

    cell = get_object_or_404(Cell, pk=cell_pk)

    # Define month/year (default: current month)
    today = timezone.localdate(timezone=ZoneInfo('America/Sao_Paulo'))
    year = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))

    # First and last day of the month
    first_day = date(year, month, 1)
    last_day = date(year, month, monthrange(year, month)[1])

    # Fetch all meetings for this cell in this month
    meetings = models.CellMeeting.objects.filter(
        cell=cell,
        meeting_date__gte=first_day,
        meeting_date__lte=last_day,
        took_place=True
    ).order_by('meeting_date')

    memberships = monthly_memberships(cell, first_day, last_day)
    present = set(MeetingAttendance.objects.filter(
        cell_meeting__in=meetings, attended=True
    ).values_list('member_id', 'cell_meeting_id'))

    # Fetch visitors for the month (who visited this cell)
    visitors = Visitor.objects.filter(
        cell=cell,
        visit_date__gte=first_day,
        visit_date__lte=last_day
    ).order_by('person__full_name', 'person_id', 'visit_date').values_list(
        'person_id', 'person__full_name', 'visit_date'
    )

    # Prepare grid data
    attendance_data = []

    rows_by_member = member_rows(memberships, meetings, present, last_day)
    occasional_options = {meeting.pk: [] for meeting in meetings}
    meeting_totals = dict.fromkeys((meeting.pk for meeting in meetings), 0)
    for member_id, row in rows_by_member.items():
        eligible = row['attendances']
        if row['regular'] or any(eligible.values()):
            attendance_data.append(row)
        if eligible:
            row['percentage'] = 100 * sum(eligible.values()) / len(eligible)
        for meeting_id, attended in eligible.items():
            meeting_totals[meeting_id] += attended
            if not row['regular'] and not attended:
                occasional_options[meeting_id].append((member_id, row['name']))

    for (person_id, name), visits in groupby(visitors, key=lambda visit: visit[:2]):
        attendance_data.append({
            'id': f'visitor_{person_id}',
            'name': name,
            'type': 'visitor',
            'type_label': 'Visitante',
            'visit_dates': [visit_date for _, _, visit_date in visits],
            'attendances': {},
        })

    # Month navigation
    prev_month = first_day - timedelta(days=1)
    next_month = last_day + timedelta(days=1)

    context = {
        'cell': cell,
        'year': year,
        'month': month,
        'month_name': first_day.strftime('%B/%Y'),
        'meetings': meetings,
        'meeting_totals': meeting_totals,
        'attendance_data': attendance_data,
        'occasional_meetings': [(m, occasional_options[m.pk]) for m in meetings if occasional_options[m.pk]],
        'prev_month': {'year': prev_month.year, 'month': prev_month.month},
        'next_month': {'year': next_month.year, 'month': next_month.month},
        'months': [
            (1, 'January'), (2, 'February'), (3, 'March'),
            (4, 'April'), (5, 'May'), (6, 'June'),
            (7, 'July'), (8, 'August'), (9, 'September'),
            (10, 'October'), (11, 'November'), (12, 'December')
        ],
    }

    return render(request, 'monthly_attendance_grid.html', context)


@login_required
def save_attendance(request):
    """Saves attendances via AJAX (accepts batch)"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    # Try to get data as JSON first (for batch)
    if request.content_type == 'application/json':
        try:
            data = json.loads(request.body)
            attendances = data.get('attendances', [])
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
    else:
        # Single mode (compatibility with individual checkbox)
        meeting_id = request.POST.get('meeting_id')
        member_id = request.POST.get('member_id')
        attended = request.POST.get('attended') == 'true'
        attendances = [{
            'meeting_id': meeting_id,
            'member_id': member_id,
            'attended': attended
        }]

    try:
        with transaction.atomic():
            results = []
            for item in attendances:
                meeting = models.CellMeeting.objects.select_for_update().get(pk=item['meeting_id'])
                member = Member.objects.get(pk=item['member_id'])

                defaults = {'attended': item['attended']}
                if item['attended']:
                    defaults['absence_reason'] = ''
                attendance, created = MeetingAttendance.objects.update_or_create(
                    cell_meeting=meeting,
                    member=member,
                    defaults=defaults
                )
                results.append({
                    'meeting_id': item['meeting_id'],
                    'member_id': item['member_id'],
                    'success': True,
                    'attended': attendance.attended
                })

        return JsonResponse({'success': True, 'results': results})

    except ValidationError as error:
        return JsonResponse({'error': ' '.join(error.messages)}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def attendance_report_select_cell(request):
    """Screen to select a cell and view the attendance grid"""
    cells = Cell.objects.all().order_by('name')
    return render(request, 'select_cell_for_attendance.html', {'cells': cells})
