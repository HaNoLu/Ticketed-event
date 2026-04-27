def test_create_booking_no_auth(client):
    res = client.post('/api/v1/bookings', json={
        "event_id": 1,
        "seat_ids": [1]
    })
    assert res.status_code == 401

def test_create_booking_no_body(client):
    res = client.post('/api/v1/bookings', json={})
    assert res.status_code == 401