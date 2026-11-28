from portal.models import Service, db
from .test_web import login, post


def test_admin_service_management(app):
    admin = app.test_client()
    guest = app.test_client()
    login(admin, 'clerk')
    assert guest.get('/admin/services/new').status_code == 302
    data = {'category':'交通服务', 'name':'社区接驳咨询', 'detail':'接驳服务说明'}
    assert post(admin, '/admin/services/new', data).status_code == 302
    with app.app_context():
        sid = Service.query.filter_by(name=data['name']).one().id
    data['detail'] = '更新后的说明'
    assert post(admin, f'/admin/services/{sid}/edit', data).status_code == 302
    assert '更新后的说明' in admin.get(f'/services/{sid}').text
    assert post(admin, f'/admin/services/{sid}/delete', source='/admin').status_code == 302
    assert admin.get(f'/services/{sid}').status_code == 404
    assert post(admin, '/admin/services/1/delete', source='/admin').status_code == 409


def test_service_management_requires_staff(app):
    resident = app.test_client()
    assert login(resident).status_code == 302
    assert resident.get('/admin/services/new').status_code == 403
    assert resident.get('/admin/services/1/edit').status_code == 403
    assert post(resident, '/admin/services/1/delete', source='/profile').status_code == 403
    with app.app_context():
        assert db.session.get(Service, 1) is not None


def test_malicious_search_text_is_literal(app):
    client = app.test_client()
    for path in ['/services', '/notices']:
        response = client.get(path, query_string={'q': "' OR 1=1 --"})
        assert response.status_code == 200
        assert '无匹配结果' in response.text
        response = client.get(path, query_string={'q':'<script>alert(1)</script>'})
        assert '<script>alert(1)</script>' not in response.text
        assert '&lt;script&gt;' in response.text
