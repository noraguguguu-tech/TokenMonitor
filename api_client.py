import requests


from config import API_URL

import requests


def get_token():

    response = requests.get(API_URL)

    data = response.json()

    return data["total_tokens"]