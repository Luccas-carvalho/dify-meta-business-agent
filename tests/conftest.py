import json as _json


class FakeResponse:
    def __init__(self, status_code=200, text="", json_body=None):
        self.status_code = status_code
        if json_body is not None:
            self.text = _json.dumps(json_body)
            self._json = json_body
        else:
            self.text = text
            self._json = None

    def json(self):
        if self._json is not None:
            return self._json
        return _json.loads(self.text)  # raises ValueError on bad text


class FakeSession:
    """Captures the last request and returns a queued FakeResponse."""

    def __init__(self, response=None, exc=None):
        self.response = response or FakeResponse(json_body={})
        self.exc = exc
        self.calls = []

    def request(self, method, url, params=None, data=None, headers=None, timeout=None):
        self.calls.append(
            {"method": method, "url": url, "params": params, "data": data,
             "headers": headers, "timeout": timeout}
        )
        if self.exc is not None:
            raise self.exc
        return self.response


class FakeClient:
    """Records request() calls and returns a canned value; mimics MetaBusinessAgentClient."""

    def __init__(self, phone_number_id="PNID", return_value=None):
        self.phone_number_id = phone_number_id
        self.return_value = return_value if return_value is not None else {"ok": True}
        self.calls = []

    def request(self, method, path, body=None, query=None):
        self.calls.append({"method": method, "path": path, "body": body, "query": query})
        return self.return_value
