def test_get_featured_events(client):
    res = client.get('/api/v1/events/featured')
    assert res.status_code == 200
    assert res.get_json()["status"] == "success"

def test_get_seats_invalid_event(client):
    res = client.get('/api/v1/events/99999/seats')
    assert res.status_code == 404

def test_search_events(client):
    res = client.get('/api/v1/events/search?keyword=test')
    assert res.status_code == 200

def test_get_events_by_category(client):
    res = client.get('/api/v1/events/category/MUSIC')
    assert res.status_code == 200

def test_get_event_by_id_invalid(client):
    res = client.get('/api/v1/events/99999')
    assert res.status_code == 404