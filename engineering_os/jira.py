"""Read-only Jira Cloud REST v3 access for the design approval gate."""

import base64
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from engineering_os.approval import ApprovalError, collect_comments


class JiraClient:
    def __init__(self, site_url: str, email: str, api_token: str):
        site_url = site_url.rstrip("/")
        if not re.fullmatch(r"https://[a-z0-9-]+\.atlassian\.net", site_url):
            raise ApprovalError("JIRA_SITE_URL must be an HTTPS Atlassian Cloud site")
        if not email or not api_token:
            raise ApprovalError("JIRA_EMAIL and JIRA_API_TOKEN are required")
        self.site_url = site_url
        self.email = email
        self.api_token = api_token

    def get_json(self, path: str, params: dict | None = None) -> dict:
        query = "?" + urlencode(params) if params else ""
        credentials = base64.b64encode(f"{self.email}:{self.api_token}".encode("utf-8")).decode("ascii")
        request = Request(
            self.site_url + path + query,
            headers={"Accept": "application/json", "Authorization": f"Basic {credentials}"},
        )
        try:
            with urlopen(request, timeout=15) as response:
                data = json.load(response)
        except HTTPError as error:
            raise ApprovalError(f"Jira request failed: HTTP {error.code}") from None
        except (URLError, TimeoutError, OSError):
            raise ApprovalError("Jira request failed: network error") from None
        except (ValueError, UnicodeError):
            raise ApprovalError("Jira returned invalid JSON") from None
        if not isinstance(data, dict):
            raise ApprovalError("Jira returned invalid JSON object")
        return data

    def whoami(self) -> str:
        account_id = self.get_json("/rest/api/3/myself").get("accountId")
        if not isinstance(account_id, str) or not account_id:
            raise ApprovalError("Jira did not return an accountId")
        return account_id

    def comments(self, ticket: str) -> list[dict]:
        path = f"/rest/api/3/issue/{quote(ticket, safe='')}/comment"
        return collect_comments(
            lambda start, size: self.get_json(path, {"startAt": start, "maxResults": size}),
        )

    def issue(self, ticket: str) -> dict:
        path = f"/rest/api/3/issue/{quote(ticket, safe='')}"
        return self.get_json(path, {"fields": "summary,description"})
