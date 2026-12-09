# Задача 1. Базовый мок requests.get
import requests
import pytest

def test_mocked_request(mocker):
    mock_get = mocker.patch('requests.get')
    fake_response = mocker.Mock()
    fake_response.status_code = 200
    fake_response.json.return_value = {'mocked': True}
    mock_get.return_value = fake_response

    response = requests.get('http://fake-url.com', timeout=5)

    assert response.status_code == 200
    assert response.json()['mocked'] == True

#Задача 2. side_effect — имитация Timeout
def test_timeout_exception(mocker):
    mock_get = mocker.patch('requests.get')
    mock_get.side_effect = requests.exceptions.Timeout('Mocked Timeout')

    with pytest.raises(requests.exceptions.Timeout):
        requests.get('https://fake-url.com', timeout=5)

# Задача 3. Проверка аргументов (шпионаж)
def test_request_args(mocker):
    mock_get = mocker.patch('requests.get')
    fake_response = mocker.Mock()
    fake_response.status_code = 200

    response = requests.get('https://fake-url.com/posts', timeout=10)

    mock_get.assert_called_once_with('https://fake-url.com/posts', timeout=10)

# Задача 4. Тестируем свою функцию (Ловушка патчинга)
# Вопрос: почему мы патчим 'api_client.requests.get', а не просто 'requests.get'? Потому что патчить объект нужно там, где он используется, то есть в файле api_client.py, но объясни еще разок
from api_client import get_user

def test_get_user_mocked(mocker):
    mock_get = mocker.patch('api_client.requests.get')
    fake_response = mocker.Mock()
    fake_response.status_code = 200
    fake_response.json.return_value = {'id': 1, 'name': 'Mocked User'}
    mock_get.return_value = fake_response

    user = get_user(1)

    assert user['name'] == 'Mocked User'

# Задача 5 (Комплексная). Проверка логики при 404
# Вопрос: почему этот тест нельзя написать через реальный requests.get к jsonplaceholder?
# Запрос не всегда однозначно может вернуть 404 ответ, вдруг появится такой юзер и будет 200, также мок работает намного быстрее

def test_get_user_not_found(mocker):
    mock_get = mocker.patch('api_client.requests.get')
    fake_response = mocker.Mock()
    fake_response.status_code = 404

    user = get_user(999)

    assert user is None


def test_timeout_error_in_get_user(mocker):
    # 1. Патчим запрос ВНУТРИ api_client
    mock_get = mocker.patch('api_client.requests.get')
    
    # 2. Говорим: когда вызовут get(), выброси Timeout
    mock_get.side_effect = requests.exceptions.Timeout("Сервер не ответил")
    
    # 3. Вызываем нашу функцию
    user = get_user(1)
    
    # 4. Проверяем, что сработал except и вернулась строка
    assert user == 'Timeout Error'