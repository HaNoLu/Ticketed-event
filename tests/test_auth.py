def test_register_missing_fields(client):
    res = client.post('/api/v1/auth/register', data={
        "email": "test@test.com",
        "username": "testuser"
    })
    assert res.status_code == 400
    assert res.get_json()["status"] == "error"

def test_login_invalid(client):
    res = client.post('/api/v1/auth/login', json={
        "username": "nobody",
        "password": "wrong"
    })
    assert res.status_code == 401

def test_login_missing_fields(client):
    res = client.post('/api/v1/auth/login', json={
        "username": "test"
    })
    assert res.status_code == 400

def test_get_me_without_token(client):
    res = client.get('/api/v1/auth/me')
    assert res.status_code == 401