from django.urls import reverse


def test_staff_login_from_dashboard(client, admin_user):
    dashboard = reverse('dashboard')
    login_url = reverse('admin:login', query={'next': dashboard})
    notice = 'Para acessar o painel de células, entre com sua conta da equipe do Django Admin.'

    page = client.get(dashboard).content.decode()
    assert notice in page
    assert page.count(f'href="{login_url}"') == 2
    assert client.get(login_url).status_code == 200

    admin_user.set_password('test-dashboard-login')
    admin_user.save()
    response = client.post(login_url, {
        'username': admin_user.username,
        'password': 'test-dashboard-login',
        'next': dashboard,
    }, follow=True)

    assert response.redirect_chain == [(dashboard, 302)]
    assert response.status_code == 200
    page = response.content.decode()
    assert notice not in page
    assert 'id="sidebarMenu"' in page
