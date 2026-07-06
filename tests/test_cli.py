import builtins
import json
from unittest.mock import patch
from cli import main


def _fake_response(status_code=200, data=None):
    class FakeResponse:
        def __init__(self, status_code, data):
            self.status_code = status_code
            self._data = data

        def raise_for_status(self):
            if self.status_code >= 400:
                raise Exception(f"HTTP {self.status_code}")

        def json(self):
            return self._data

    return FakeResponse(status_code, data or {})


def test_cli_list(monkeypatch, capsys):
    with patch("requests.get", return_value=_fake_response(200, {"inventory": []})):
        main(["list"])
    captured = capsys.readouterr()
    assert "inventory" in captured.out


def test_cli_view(monkeypatch, capsys):
    with patch("requests.get", return_value=_fake_response(200, {"id": 1, "product_name": "Test"})):
        main(["view", "1"])
    captured = capsys.readouterr()
    assert "Test" in captured.out


def test_cli_add(monkeypatch, capsys):
    response_data = {"id": 10, "product_name": "Test"}
    with patch("requests.post", return_value=_fake_response(201, response_data)):
        main(["add", "--name", "Test", "--quantity", "5", "--price", "2.99"])
    captured = capsys.readouterr()
    assert "Test" in captured.out


def test_cli_update(monkeypatch, capsys):
    response_data = {"id": 1, "price": 4.99}
    with patch("requests.patch", return_value=_fake_response(200, response_data)):
        main(["update", "1", "--price", "4.99"])
    captured = capsys.readouterr()
    assert "4.99" in captured.out


def test_cli_delete(monkeypatch, capsys):
    response_data = {"message": "Item deleted"}
    with patch("requests.delete", return_value=_fake_response(200, response_data)):
        main(["delete", "1"])
    captured = capsys.readouterr()
    assert "Item deleted" in captured.out


def test_cli_refresh(monkeypatch, capsys):
    response_data = {"id": 1, "ingredients": "Updated"}
    with patch("requests.post", return_value=_fake_response(200, response_data)):
        main(["refresh", "1"])
    captured = capsys.readouterr()
    assert "Updated" in captured.out
