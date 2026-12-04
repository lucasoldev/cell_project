from datetime import date

from django.urls import reverse
from django.utils.html import escape

from areas.models import Area
from cell_locations.models import CellLocation
from cell_meetings.models import CellMeeting
from cells.models import Cell


def test_meeting_list_links_keep_filters_and_reach_older_dates(admin_client):
    area = Area.objects.create(color=Area.AreaColor.AZUL)
    cell = Cell.objects.create(name='Grupo A & B', area=area)
    location = CellLocation.objects.create(cell=cell, address='Local')
    for day in range(1, 27):
        CellMeeting.objects.create(
            cell=cell, cell_location=location, meeting_date=date(2024, 1, day)
        )

    CellMeeting.objects.create(
        cell=cell, cell_location=location, meeting_date=date(2024, 1, 27),
        took_place=False,
    )

    url = reverse('cell_meeting_list')
    filters = {'cell_name': cell.name, 'took_place': 'true'}
    first = admin_client.get(url, filters)
    assert 'Página 1 de 2' in first.content.decode()
    assert '1 a 15 de 26' in first.content.decode()
    for page, target in [
        (first, 2),
        (admin_client.get(url, dict(filters, page=2)), 1),
    ]:
        query = page.wsgi_request.GET.copy()
        query['page'] = target
        href = f'href="?{escape(query.urlencode())}"'
        footer = (
            page.content.decode()
            .split('<nav aria-label="Paginação">')[1]
            .split('</nav>')[0]
        )
        assert footer.count(href) == 2
        assert footer.count('href=') == 2

    assert '16 a 26 de 26' in footer
    assert 'Página 2 de 2' in footer
    assert '01/01/2024' in page.content.decode()
    empty = admin_client.get(
        url, {'cell_name': 'Inexistente'}
    ).content.decode()
    assert 'Página 1 de 1' in empty
    assert '0 reuniões' in empty
