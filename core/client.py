"""Meta Business Agent HTTP client. Mirrors ezchat BizAiApiBridge."""
import json

import requests

from .errors import (
    ApiError, ClientError, RateLimitError, TransportError, InvalidResponseError,
)

DEFAULT_BASE_URL = "https://api.facebook.com"
DEFAULT_API_VERSION = "2.0.0"


class MetaBusinessAgentClient:
    def __init__(self, access_token, phone_number_id, api_version=DEFAULT_API_VERSION,
                 base_url=DEFAULT_BASE_URL, timeout=60, session=None):
        self.access_token = access_token
        self.phone_number_id = phone_number_id
        self.api_version = api_version or DEFAULT_API_VERSION
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()

    def _build_url(self, path):
        # "~/..." is root-relative: skip the phone_number_id segment (thread control).
        if path.startswith("~/"):
            return f"{self.base_url}/{path[2:]}"
        return f"{self.base_url}/{self.phone_number_id}/{path}"

    def _build_headers(self, has_body, method):
        headers = {
            "Authorization": f"Bearer {str(self.access_token).strip()}",
            "X-API-Version": self.api_version,
            "Accept": "application/json",
        }
        if has_body or method in ("POST", "PUT"):
            headers["Content-Type"] = "application/json"
        return headers

    def request(self, method, path, body=None, query=None):
        method = method.upper()
        url = self._build_url(path)

        send_body = None
        if method in ("POST", "PUT"):
            # Empty POST/PUT body must serialize as {} (not []), per Meta strict endpoints.
            send_body = json.dumps(body if body is not None else {})
        elif method == "DELETE" and body is not None:
            send_body = json.dumps(body)

        headers = self._build_headers(send_body is not None, method)

        try:
            resp = self.session.request(
                method, url, params=query, data=send_body,
                headers=headers, timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise TransportError(str(exc)) from exc

        return self._parse(resp, method, url)

    def _parse(self, resp, method, url):
        status = resp.status_code
        text = resp.text or ""

        if status >= 400:
            message = self._extract_message(resp, text)
            if status == 429:
                raise RateLimitError(message, status_code=status, method=method, url=url, body=text)
            if status < 500:
                raise ClientError(message, status_code=status, method=method, url=url, body=text)
            raise ApiError(message, status_code=status, method=method, url=url, body=text)

        if status == 204 or not text.strip():
            return {}

        try:
            return resp.json()
        except ValueError as exc:
            raise InvalidResponseError(
                f"Expected JSON from {method} {url}, got: {text[:280]}"
            ) from exc

    @staticmethod
    def _extract_message(resp, text):
        try:
            data = resp.json()
        except ValueError:
            return text[:280] or "Unknown error"
        if isinstance(data, dict):
            for key in ("title", "detail", "message"):
                if data.get(key):
                    return str(data[key])
            err = data.get("error")
            if isinstance(err, dict) and err.get("message"):
                return str(err["message"])
            if isinstance(err, str) and err:
                return err
        return text[:280] or "Unknown error"
