from urllib.parse import urlparse
import requests
from requests.auth import HTTPBasicAuth
from config import settings


def _base_url(value):
    return settings.normalize_base_url(value)


def _session(username, password):
    s = requests.Session()
    s.auth = HTTPBasicAuth(username, password)
    s.headers.update({
        "Accept": "application/json",
        "REST-Framework-Version": "4",
        "User-Agent": "ConfigSnapshot/1.0",
    })
    return s


def _message(response):
    try:
        body = response.json()
        return body.get("title") or body.get("detail") or body.get("message") or str(body)[:300]
    except Exception:
        return (response.text or "").strip()[:300]


def _request_collection(session, url, limit=500):
    items, offset = [], 0
    while True:
        response = session.get(url, params={"limit": limit, "offset": offset, "onlyData": "true"}, timeout=60)
        if response.status_code != 200:
            raise RuntimeError(f"HTTP {response.status_code}: {_message(response)}")
        payload = response.json()
        batch = payload.get("items", [])
        items.extend(batch)
        if not payload.get("hasMore") or not batch:
            return items
        offset += len(batch)


def _subinventory_id(item):
    for key in ("SubinventoryId", "subinventoryId", "SubinventoryId2"):
        if item.get(key) is not None:
            return item[key]
    links = item.get("links") or []
    for link in links:
        href = link.get("href", "")
        marker = "/subinventories/"
        if marker in href and "/child/" not in href:
            return href.split(marker, 1)[1].split("/", 1)[0].split("?", 1)[0]
    return None


def get_data(base_url=None, username=None, password=None):
    """Fetch subinventories and embedded locators in one paginated REST flow.

    Oracle identifies a subinventory child resource with subinventoriesUniqID,
    which is a server-generated composite-key hash, not SubinventoryId. Using
    the numeric ID caused the repeated 404 loop. expand=locators avoids that
    incorrect N+1 child URL construction entirely.
    """
    base_url = _base_url(base_url if base_url is not None else settings.ORACLE_BASE_URL)
    username = username if username is not None else settings.USERNAME
    password = password if password is not None else settings.PASSWORD
    session = _session(username, password)
    try:
        sub_url = base_url + settings.SUBINVENTORY_ENDPOINT
        subinventories, locators, offset, limit = [], [], 0, 500

        while True:
            response = session.get(
                sub_url,
                params={
                    "limit": limit,
                    "offset": offset,
                    "onlyData": "true",
                    "expand": "locators",
                },
                timeout=90,
            )
            if response.status_code != 200:
                raise RuntimeError(f"HTTP {response.status_code}: {_message(response)}")

            payload = response.json()
            batch = payload.get("items", [])
            subinventories.extend(batch)

            for sub in batch:
                embedded = sub.get("locators") or sub.get("Locators") or []
                # Some Oracle payloads wrap expanded children as {items: [...]}.
                if isinstance(embedded, dict):
                    embedded = embedded.get("items", [])
                for locator in embedded:
                    if not isinstance(locator, dict):
                        continue
                    locator["_parentOrganizationCode"] = sub.get("OrganizationCode") or sub.get("organizationCode")
                    locator["_parentSubinventoryCode"] = sub.get("SecondaryInventoryName") or sub.get("SubinventoryCode") or sub.get("subinventoryCode")
                    locators.append(locator)

            print(f"Fetched {len(subinventories)} subinventories, {len(locators)} locators...")
            if not payload.get("hasMore") or not batch:
                break
            offset += len(batch)

        print(f"Oracle data fetched: {len(subinventories)} subinventories, {len(locators)} locators")
        return {"subinventories": subinventories, "locators": locators}
    except Exception as exc:
        print("Oracle Connection Failed:", exc)
        return {"subinventories": [], "locators": []}
    finally:
        session.close()


def test_connection():
    base_url = _base_url(settings.ORACLE_BASE_URL)
    username, password = settings.USERNAME, settings.PASSWORD
    if not base_url:
        return False, "Oracle Fusion URL is required."
    if not username or not password:
        return False, "Username and password are required."
    parsed = urlparse(base_url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False, "Oracle Fusion URL is invalid."
    session = _session(username, password)
    try:
        response = session.get(base_url + settings.SUBINVENTORY_ENDPOINT, params={"limit": 1, "onlyData": "true"}, timeout=30)
        if response.status_code == 200:
            return True, "Oracle Fusion REST connection successful."
        detail = _message(response)
        if response.status_code == 401:
            return False, f"Oracle REST authentication failed (HTTP 401). {detail}"
        if response.status_code == 403:
            return False, f"Credentials accepted but REST access is denied (HTTP 403). {detail}"
        if response.status_code == 404:
            return False, f"Oracle REST endpoint not found (HTTP 404). {detail}"
        return False, f"Oracle REST returned HTTP {response.status_code}. {detail}"
    except requests.exceptions.SSLError as exc:
        return False, f"SSL error: {exc}"
    except requests.exceptions.Timeout:
        return False, "Oracle REST connection timed out."
    except requests.exceptions.ConnectionError as exc:
        return False, f"Unable to reach Oracle REST host: {exc}"
    except Exception as exc:
        return False, f"Connection failed: {exc}"
    finally:
        session.close()
