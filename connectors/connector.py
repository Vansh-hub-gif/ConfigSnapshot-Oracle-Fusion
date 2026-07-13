from config import settings
from connectors.mock_connector import get_data as mock_data
from connectors.oracle_connector import get_data as oracle_data


def fetch_data(base_url=None, username=None, password=None):
    if settings.USE_MOCK:
        print("Using Mock Connector")
        return mock_data()
    print("Using Oracle Connector")
    return oracle_data(base_url=base_url, username=username, password=password)
