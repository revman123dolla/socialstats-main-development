import os
from dotenv import load_dotenv

load_dotenv()

def get_sb_values():
    """
    Return client ID and token used when calling the SocialBlade API.
    """
    SB_CLIENT_ID = os.getenv('SB_CLIENT_ID')
    SB_TOKEN = os.getenv('SB_TOKEN')

    return SB_CLIENT_ID, SB_TOKEN