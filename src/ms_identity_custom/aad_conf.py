import os
from dotenv import load_dotenv
import tempfile
import json

load_dotenv()

AZ_CLIENT_ID = os.getenv('AZ_CLIENT_ID')
AZ_CLIENT_SECRET = os.getenv('AZ_CLIENT_SECRET')
AZ_TENANT_ID = os.getenv('AZ_TENANT_ID')

def gen_aad_conf(return_type='path'):
    """
    Configure Azure AD settings. Creates a dictionary in the format of the original aad.conf.json file, converts to json, and writes to a temp file.

    return_type (str) 
        'path' for path to tmp file
        'dict' for dictionary containing env vars

    Defaults to path. For use with custom_config.py (modified AADConfig source code).

    Returns:
        filepath variable for created temporary file or dictionary with all environment variables
    """
    aad_config_dict = {
        "type": {
            "client_type": "CONFIDENTIAL",
            "authority_type": "SINGLE_TENANT",
            "framework": "FLASK"
        },
        "client": {
            "client_id": AZ_CLIENT_ID,
            "client_credential": AZ_CLIENT_SECRET,
            "authority": f"https://login.microsoftonline.com/{AZ_TENANT_ID}"
        },
        "auth_request": {
            "redirect_uri": "https://socials.housed.gov/signin-oidc",
            "scopes": [],
            "response_type": "code"
        },
        "flask": {
            "id_web_configs": "MS_ID_WEB_CONFIGS",
            "auth_endpoints": {
                "prefix": "/auth",
                "sign_in": "/sign_in",
                "edit_profile": "/edit_profile",
                "redirect": "/redirect",
                "sign_out": "/sign_out",
                "post_sign_out": "/post_sign_out"
            }
        }
    }

    aad_config_json = json.dumps(aad_config_dict)

    with tempfile.NamedTemporaryFile(mode='w+', delete=False) as tmp_file:
        tmp_file.write(aad_config_json)
        tmp_file_path = tmp_file.name

    if return_type == 'path':
        return tmp_file_path
    return aad_config_dict

if __name__ == "__main__":
    gen_aad_conf()