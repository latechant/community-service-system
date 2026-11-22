from unittest.mock import patch
from time import time
from .test_web import login


def test_expired_session(app):
    client = app.test_client()
    with patch("itsdangerous.timed.TimestampSigner.get_timestamp", return_value=int(time())-1860):
        assert login(client).status_code == 302
    response = client.get("/mine")
    assert response.status_code == 302
    assert "/login" in response.location
