import requests
import os
from dotenv import load_dotenv

load_dotenv()

payload = ""
headers = {
    "User-Agent": "insomnia/8.3.0",
    "Ocp-Apim-Subscription-Key": os.getenv('SUBSCRIPTION_KEY')
}

compiled_response = []

def call_clerk_api(id=None):
    """
    Calls the Clerk API for the specific committee according to the provided committee office ID.

    Returns:
    - compiled response of all API data
    """
    if id is None:
        return False
    url = f"https://apim-houseapi-test.azure-api.net/schema/2/Committees/{id}"

    response = requests.request("GET", url, data=payload, headers=headers)

    if response.status_code == 200:
        data = response.json()

        return data.get('data')

    else:
        print("Error:", response.status_code)
    
    return compiled_response

if __name__ == "__main__":
    response = call_clerk_api('AG00')

    print(response)

    print(len(compiled_response))
