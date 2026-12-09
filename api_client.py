# api_client.py
import requests

def get_user(user_id):
    try:
        response = requests.get(f'https://jsonplaceholder.typicode.com/users/{user_id}', timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except requests.exceptions.Timeout:
        return 'Timeout Error'   # <--- Новая ветка