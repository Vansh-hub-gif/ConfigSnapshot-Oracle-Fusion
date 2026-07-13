from urllib.parse import urlparse

USE_MOCK = False
ORACLE_BASE_URL = "https://your-oracle-instance.oraclecloud.com"
USERNAME = ""
PASSWORD = ""
OUTPUT_FOLDER = "output"
REST_API_VERSION = "11.13.18.05"
SUBINVENTORY_ENDPOINT = f"/fscmRestApi/resources/{REST_API_VERSION}/subinventories"


def normalize_base_url(value):
    value = (value or "").strip()
    if value and not value.lower().startswith(("http://", "https://")):
        value = "https://" + value
    parsed = urlparse(value)
    if not parsed.netloc:
        return value.rstrip("/")
    return f"{parsed.scheme or 'https'}://{parsed.netloc}".rstrip("/")


def apply_credentials(base_url=None, username=None, password=None, use_mock=None):
    global USE_MOCK, ORACLE_BASE_URL, USERNAME, PASSWORD
    if base_url is not None:
        ORACLE_BASE_URL = normalize_base_url(base_url)
    if username is not None:
        USERNAME = username.strip()
    if password is not None:
        PASSWORD = password
    if use_mock is not None:
        USE_MOCK = bool(use_mock)
    return get_current_config()


def get_current_config():
    return {
        "USE_MOCK": USE_MOCK,
        "ORACLE_BASE_URL": ORACLE_BASE_URL,
        "USERNAME": USERNAME,
        "PASSWORD": "*" * len(PASSWORD) if PASSWORD else "",
        "SUBINVENTORY_ENDPOINT": SUBINVENTORY_ENDPOINT,
    }


def is_configured():
    return True if USE_MOCK else bool(ORACLE_BASE_URL and USERNAME and PASSWORD)
