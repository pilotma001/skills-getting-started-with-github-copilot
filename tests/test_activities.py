from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    snapshot = deepcopy(activities)
    try:
        for activity in activities.values():
            activity['participants'].clear()
        with TestClient(app) as client:
            yield client
    finally:
        activities.clear()
        activities.update(snapshot)


def test_list_activities(client):
    response = client.get('/activities')
    assert response.status_code == 200
    assert 'Riverside Rowing' in response.json()


def test_register(client):
    email = 'student@example.invalid'
    response = client.post('/activities/Riverside%20Rowing/signup', params={'email': email})
    assert response.status_code == 200
    assert client.get('/activities').json()['Riverside Rowing']['participants'] == [email]


def test_duplicate_registration_is_case_insensitive(client):
    path = '/activities/Riverside%20Rowing/signup'
    assert client.post(path, params={'email': 'Student@example.invalid'}).status_code == 200
    duplicate = client.post(path, params={'email': 'student@example.invalid'})
    assert duplicate.status_code == 409
    assert len(client.get('/activities').json()['Riverside Rowing']['participants']) == 1


def test_unregister(client):
    path = '/activities/Riverside%20Rowing/signup'
    email = 'student@example.invalid'
    assert client.post(path, params={'email': email}).status_code == 200
    response = client.delete(path, params={'email': email})
    assert response.status_code == 200
    assert client.get('/activities').json()['Riverside Rowing']['participants'] == []
