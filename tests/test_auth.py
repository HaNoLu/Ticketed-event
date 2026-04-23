def test_register_missing_field(client):
    response = client.post('/api/v1/auth/register', data={
        "email": "test@gmail.com",
        "username": "testuser"
        # no pass
    })
    assert response.status_code == 400
    json_data = response.get_json()
    assert json_data["status"] == "error"


