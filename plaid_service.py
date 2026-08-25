import config

try:
    import plaid
    from plaid.api import plaid_api
    from plaid.model.transactions_get_request import TransactionsGetRequest
    from plaid.model.link_token_create_request import LinkTokenCreateRequest
    from plaid.model.link_token_create_request_user import LinkTokenCreateRequestUser
    from plaid.model.item_public_token_exchange_request import ItemPublicTokenExchangeRequest
    from plaid.model.products import Products
    from plaid.model.country_code import CountryCode
    PLAID_AVAILABLE = True
except ImportError:
    PLAID_AVAILABLE = False

try:
    import keyring
except ImportError:
    keyring = None

ACCESS_TOKEN_KEYRING_KEY = "plaid_access_token"


def _get_plaid_host():
    env = config.get_plaid_env()
    return {
        "sandbox": plaid.Environment.Sandbox,
        "production": plaid.Environment.Production,
    }.get(env, plaid.Environment.Sandbox)


def get_client():
    if not PLAID_AVAILABLE:
        raise RuntimeError("plaid-python is not installed. Run: pip install plaid-python")
    client_id = config.get_plaid_client_id()
    secret = config.get_plaid_secret()
    if not client_id or not secret:
        raise RuntimeError(
            "No Plaid API keys found. Add them from the Settings screen in the app, "
            "or set the PLAID_CLIENT_ID / PLAID_SECRET environment variables. "
            "See USER_MANUAL.md for step-by-step instructions."
        )
    configuration = plaid.Configuration(
        host=_get_plaid_host(),
        api_key={"clientId": client_id, "secret": secret},
    )
    return plaid_api.PlaidApi(plaid.ApiClient(configuration))


def create_link_token(user_id="manage-my-money-user"):
    client = get_client()
    request = LinkTokenCreateRequest(
        products=[Products("transactions")],
        client_name=config.APP_NAME,
        country_codes=[CountryCode("US")],
        language="en",
        user=LinkTokenCreateRequestUser(client_user_id=user_id),
    )
    response = client.link_token_create(request)
    return response.link_token


def exchange_public_token(public_token):
    """Called once, right after the user finishes Plaid Link in the browser."""
    client = get_client()
    request = ItemPublicTokenExchangeRequest(public_token=public_token)
    response = client.item_public_token_exchange(request)
    access_token = response.access_token
    if keyring:
        keyring.set_password(config.KEYRING_SERVICE, ACCESS_TOKEN_KEYRING_KEY, access_token)
    return access_token


def get_saved_access_token():
    if not keyring:
        return None
    try:
        return keyring.get_password(config.KEYRING_SERVICE, ACCESS_TOKEN_KEYRING_KEY)
    except Exception:
        return None


def fetch_transactions(start_date, end_date):
    """Returns a list of {"date", "merchant", "amount"} dicts, or [] if nothing is connected."""
    access_token = get_saved_access_token()
    if not access_token:
        return []
    client = get_client()
    request = TransactionsGetRequest(access_token=access_token, start_date=start_date, end_date=end_date)
    response = client.transactions_get(request)
    return [
        {"date": str(t.date), "merchant": t.merchant_name or t.name, "amount": t.amount}
        for t in response.transactions
    ]