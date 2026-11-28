import json
import threading
from urllib.error import HTTPError
from urllib.request import urlopen
import pytest
from server import make_server

@pytest.fixture
def base():
    server = make_server(0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()

def test_api_converts(base):
    data = json.load(urlopen(base + "/api/convert?r=255&g=165&b=0"))
    assert data["xyz"]["back"] == [255, 165, 0]
    assert data["yiq"]["values"][0] == pytest.approx(0.678824, abs=1e-5)

@pytest.mark.parametrize("query", ["r=999&g=0&b=0", "r=a&g=0&b=0", "r=1&g=2"])
def test_api_rejects_bad_input(base, query):
    with pytest.raises(HTTPError) as error:
        urlopen(base + "/api/convert?" + query)
    assert error.value.code == 400

def test_website_served(base):
    for path in ("/", "/style.css", "/script.js"):
        assert urlopen(base + path).status == 200
