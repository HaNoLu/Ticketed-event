def test_get_dashboard_without_token(client):
    res = client.get('/api/v1/admin/dashboard')
    assert res.status_code == 200

def test_get_users_without_token(client):
    res = client.get('/api/v1/admin/users')
    assert res.status_code == 200

def test_get_revenue_without_token(client):
    res = client.get('/api/v1/admin/revenue')
    assert res.status_code == 200