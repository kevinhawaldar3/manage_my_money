import os
from pathlib import Path
 
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
 
try:
    import keyring
    KEYRING_AVAILABLE = True
except ImportError:
    KEYRING_AVAILABLE = False
 
APP_NAME = "Manage My Money"
KEYRING_SERVICE = "ManageMyMoney"
 
DB_PATH = Path(__file__).parent / "manage_my_money.db"
 
 
def _get_secret(env_var_name, keyring_key_name):
    value = os.environ.get(env_var_name)
    if value:
        return value
    if KEYRING_AVAILABLE:
        try:
            value = keyring.get_password(KEYRING_SERVICE, keyring_key_name)
            if value:
                return value
        except Exception:
            pass
    return None
 
 
def _set_secret(keyring_key_name, value):
    if not KEYRING_AVAILABLE:
        raise RuntimeError("The 'keyring' package isn't installed. Run: pip install keyring")
    keyring.set_password(KEYRING_SERVICE, keyring_key_name, value)
 
 
def get_plaid_client_id():
    return _get_secret("PLAID_CLIENT_ID", "plaid_client_id")
 
 
def get_plaid_secret():
    return _get_secret("PLAID_SECRET", "plaid_secret")
 
 
def get_plaid_env():
    return os.environ.get("PLAID_ENV", "sandbox")
 
 
def save_plaid_credentials(client_id, secret):
    """Called by the Settings screen. Writes to the OS keychain, not to disk."""
    _set_secret("plaid_client_id", client_id)
    _set_secret("plaid_secret", secret)
 
 
def has_plaid_credentials():
    return bool(get_plaid_client_id() and get_plaid_secret())
