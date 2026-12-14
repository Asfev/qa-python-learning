import pytest
import os
import requests

@pytest.fixture
def sample_bug():
    return {'id': 1, 'severity': 'high', 'status': 'open'}

@pytest.fixture
def mock_base_url():
    return 'https://api.example.com'

@pytest.fixture
def users_endpoint(mock_base_url):
    return f'{mock_base_url}/users'

@pytest.fixture
def per_test():
    print('\n[SETUP per_test]')
    yield {'data': 1}
    print('[TEARDOWN per_test]')

@pytest.fixture(scope='session')
def once_per_run():
    print('\n[SETUP once_per_run]')
    yield {'config': 'https://api'}
    print('[TEARDOWN once_per_run]')

@pytest.fixture
def auth_headers():
    return {'Authorization': 'token abc123', 'Content-Type': 'application/json'}

@pytest.fixture
def api_client(mock_base_url, auth_headers):
    return {'url': mock_base_url, 'headers': auth_headers}

@pytest.fixture
def temp_report():
    path = 'api_report.txt'
    with open(path, 'w', encoding='utf-8') as f:
        pass
    yield path
    if os.path.exists(path):
        os.remove(path)


from dotenv import load_dotenv

load_dotenv()


@pytest.fixture
def api_base_url():
    return os.getenv('API_BASE_URL')


@pytest.fixture
def api_timeout():
    return int(os.getenv('API_TIMEOUT', '5'))


@pytest.fixture
def api_http_client(api_base_url, api_timeout):
    return {'base': api_base_url, 'timeout': api_timeout}


@pytest.fixture
def api_session():
    with requests.Session() as s:
        s.headers.update({'Accept': 'application/json', 'User-Agent': 'qa-tests/1.0'})
        yield s


@pytest.fixture
def typed_api_session(api_base_url, api_timeout):
    with requests.Session() as s:
        s.headers.update({'Accept': 'application/json'})
        s.base_url = api_base_url          # своё поле — допустимо
        s.timeout = api_timeout
        yield s


@pytest.fixture(scope="session", autouse=True)
def configure_test_id(playwright):
    playwright.selectors.set_test_id_attribute("data-test")