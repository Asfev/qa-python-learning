# Задача 1. requests.get + response — базовое
import requests


def test_get_post_status():
    response = requests.get('https://jsonplaceholder.typicode.com/posts/1', timeout=5)
    assert response.status_code == 200


def test_get_post_body():
    response = requests.get('https://jsonplaceholder.typicode.com/posts/1', timeout=5)
    data = response.json()
    assert data['id'] == 1
    assert 'title' in data
    assert 'body' in data
    assert 'userId' in data


def test_get_post_headers():
    response = requests.get('https://jsonplaceholder.typicode.com/posts/1', timeout=5)
    assert response.headers['Content-Type'].startswith('application/json')


def test_get_post_fast():
    response = requests.get('https://jsonplaceholder.typicode.com/posts/1', timeout=5)
    assert response.elapsed.total_seconds() < 10.0

# Задача 2. params= — query-параметры
def test_get_posts_with_params():
    response = requests.get(
        'https://jsonplaceholder.typicode.com/posts',
        params={'userId': 1, '_limit': 3},
        timeout=5,
    )
    assert response.status_code == 200
    assert 'userId=1' in response.url
    assert '_limit=3' in response.url

    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 3
    assert all(post['userId'] == 1 for post in data)


def test_params_none_skipped():
    response = requests.get(
        'https://jsonplaceholder.typicode.com/posts',
        params={'userId': 1, 'search': None, '_limit': 2},
        timeout=5,
    )
    assert 'userId=1' in response.url
    assert 'search' not in response.url      # None пропущен

# Задача 3. requests.post + json=
def test_create_post():
    new_post = {'title': 'QA test', 'body': 'from pytest', 'userId': 1}
    response = requests.post(
        'https://jsonplaceholder.typicode.com/posts',
        json=new_post,
        timeout=5,
    )
    assert response.status_code == 201
    data = response.json()
    assert data['title'] == 'QA test'
    assert data['body'] == 'from pytest'
    assert data['userId'] == 1
    assert 'id' in data           # сервер присвоил id

# Задача 4. raise_for_status + pytest.raises
import pytest
import requests


def test_404_no_exception():
    response = requests.get('https://jsonplaceholder.typicode.com/posts/99999', timeout=5)
    assert response.status_code == 404
    assert response.ok is False


def test_404_raises_http_error():
    response = requests.get('https://jsonplaceholder.typicode.com/posts/99999', timeout=5)
    with pytest.raises(requests.exceptions.HTTPError):
        response.raise_for_status()


def test_connection_error():
    with pytest.raises(requests.exceptions.ConnectionError):
        requests.get('https://nonexistent.invalid.example', timeout=2)

# Задача 5. .env + conftest.py — фикстуры
def test_api_client_fixture(api_http_client):
    assert api_http_client['base'].startswith('https://')
    assert api_http_client['timeout'] >= 1


def test_get_with_client(api_http_client):
    response = requests.get(
        f"{api_http_client['base']}/posts/1",
        timeout=api_http_client['timeout'],
    )
    assert response.status_code == 200

# Задача 6 (комплексная). Всё вместе
import pytest
import requests


def test_full_crud_flow(api_http_client):
    base = api_http_client['base']
    timeout = api_http_client['timeout']

    # CREATE
    new = {'title': 'Full test', 'body': 'CRUD', 'userId': 1}
    create_response = requests.post(f'{base}/posts', json=new, timeout=timeout)
    assert create_response.status_code == 201
    created_id = create_response.json()['id']
    assert created_id is not None

    # READ
    read_response = requests.get(f'{base}/posts/{created_id}', timeout=timeout)
    assert read_response.status_code == 404   # jsonplaceholder НЕ сохраняет реально

    # UPDATE
    update_response = requests.put(f'{base}/posts/1', json={**new, 'id': 1}, timeout=timeout)
    assert update_response.status_code == 200
    assert update_response.json()['title'] == 'Full test'

    # DELETE
    delete_response = requests.delete(f'{base}/posts/1', timeout=timeout)
    assert delete_response.status_code == 200


def test_json_decode_error():
    response = requests.get('https://httpbin.org/html', timeout=5)
    with pytest.raises(requests.exceptions.JSONDecodeError):
        response.json()