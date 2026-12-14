# Задача 1. requests.Session() — базовое
import requests
import pytest

def test_session_get(api_session):
    response = api_session.get('https://jsonplaceholder.typicode.com/posts/1', timeout=5)
    assert response.status_code == 200
    assert response.json()['id'] == 1


def test_session_headers_applied(api_session):
    response = api_session.get('https://jsonplaceholder.typicode.com/posts/1', timeout=5)
    assert response.status_code == 200
    # проверь в коде: заголовки отправлены


def test_multiple_requests_share_connection(api_session):
    for i in range(1, 6):
        response = api_session.get(f'https://jsonplaceholder.typicode.com/posts/{i}', timeout=5)
        assert response.status_code == 200

# Задача 2. Session + per-request headers — переопределение
def test_per_request_headers_override(api_session):
    # session header Accept: application/json
    response = api_session.get(
        'https://jsonplaceholder.typicode.com/posts/1',
        headers={'Accept': 'text/plain'},   # переопределяем
        timeout=5,
    )
    print(response.request.headers) # вывести в терминал через параметр -s, т.е. pytest -s
    assert response.status_code == 200


def test_session_headers_still_apply(api_session):
    # после per-request header — session header не сломан
    response = api_session.get('https://jsonplaceholder.typicode.com/posts/1', timeout=5)
    assert response.status_code == 200

# Задача 3. jsonschema — позитивная проверка
from jsonschema import validate
from jsonschema.exceptions import ValidationError
from schemas import POST_SCHEMA


def test_post_schema_valid(api_session):
    response = api_session.get('https://jsonplaceholder.typicode.com/posts/1', timeout=5)
    data = response.json()
    validate(instance=data, schema=POST_SCHEMA)   # пройдёт, если структура верная

# Задача 4. jsonschema — негативная проверка
def test_invalid_id_type_raises():
    data = {'id': 'not-a-number', 'title': 'x', 'body': 'y', 'userId': 1}
    with pytest.raises(ValidationError):
        validate(instance=data, schema=POST_SCHEMA)


def test_missing_required_field_raises():
    data = {'id': 1, 'title': 'x', 'body': 'y'}   # нет userId
    with pytest.raises(ValidationError):
        validate(instance=data, schema=POST_SCHEMA)


def test_invalid_type_message():
    data = {'id': 'abc', 'title': 'x', 'body': 'y', 'userId': 1}
    with pytest.raises(ValidationError) as exc_info:
        validate(instance=data, schema=POST_SCHEMA)
    # проверь, что в сообщении упомянут 'id' и 'integer'
    assert 'id' in str(exc_info.value).lower()

# Задача 5. jsonschema — массив объектов
from schemas import POST_SCHEMA, POSTS_LIST_SCHEMA


def test_posts_list_schema(api_session):
    response = api_session.get('https://jsonplaceholder.typicode.com/posts', timeout=5)
    posts = response.json()
    validate(instance=posts, schema=POSTS_LIST_SCHEMA)
    assert len(posts) > 0


def test_empty_list_fails_min_items():
    with pytest.raises(ValidationError):
        validate(instance=[], schema=POSTS_LIST_SCHEMA)

# Задача 6 (комплексная). Session + jsonschema + pytest-html
def test_full_api_with_schema(typed_api_session):
    s = typed_api_session
    # GET одного поста
    r = s.get(f'{s.mock_base_url}/posts/1', timeout=s.timeout)
    assert r.status_code == 200
    validate(instance=r.json(), schema=POST_SCHEMA)

    # GET списка постов с query
    r = s.get(f'{s.mock_base_url}/posts', params={'userId': 1, '_limit': 3}, timeout=s.timeout)
    assert r.status_code == 200
    posts = r.json()
    assert len(posts) == 3
    validate(instance=posts, schema=POSTS_LIST_SCHEMA)
    assert all(p['userId'] == 1 for p in posts)

    # POST нового
    r = s.post(
        f'{s.mock_base_url}/posts',
        json={'title': 'T', 'body': 'B', 'userId': 1},
        timeout=s.timeout,
    )
    assert r.status_code == 201
    validate(instance=r.json(), schema=POST_SCHEMA)


def test_404_raises(typed_api_session):
    s = typed_api_session
    r = s.get(f'{s.mock_base_url}/posts/99999', timeout=s.timeout)
    assert r.status_code == 404
    with pytest.raises(requests.exceptions.HTTPError):
        r.raise_for_status()