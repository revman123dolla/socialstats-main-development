import requests
import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://apim-houseapi-test.azure-api.net/schema/2/Members"
payload = ""
headers = {
    "User-Agent": "insomnia/8.3.0",
    "Ocp-Apim-Subscription-Key": os.getenv('SUBSCRIPTION_KEY')
}

compiled_response = []

def call_clerk_api(url=BASE_URL):
    """
    Calls the Clerk API using the provided URL. Finds the next URL to use from the API response. Continues until all API response pages have been retrieved.

    Returns:
    - compiled response of all API data
    """
    while url:
        response = requests.request("GET", url, data=payload, headers=headers)

        if response.status_code == 200:
            data = response.json()
            
            results = data.get('results')
            if results:
                compiled_response.extend(results)
 
            # Check for odata.nextLink and update the url to call this next
            url = data.get('odata.nextLink')
        else:
            print("Error:", response.status_code)
            break
    
    return compiled_response

if __name__ == "__main__":
    call_clerk_api()
    print(len(compiled_response))
