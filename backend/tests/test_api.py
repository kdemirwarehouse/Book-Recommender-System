from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok", "books": 5}


def test_search_and_detail(client: TestClient) -> None:
    found = client.get("/api/v1/books", params={"q": "sea"}).json()
    assert [b["isbn"] for b in found] == ["E"]
    assert client.get("/api/v1/books/E").json() == found[0]


def test_popular(client: TestClient) -> None:
    found = client.get("/api/v1/books/popular", params={"limit": 2}).json()
    assert [b["isbn"] for b in found] == ["A", "B"]


def test_recommendations(client: TestClient) -> None:
    response = client.post("/api/v1/recommendations", json={"isbns": ["A"], "limit": 1})
    assert response.status_code == 200
    assert response.json()[0]["book"]["isbn"] == "B"
    assert response.json()[0]["because"]["isbn"] == "A"


def test_errors(client: TestClient) -> None:
    assert client.get("/api/v1/books/none").status_code == 404
    unknown = client.post("/api/v1/recommendations", json={"isbns": ["none"]})
    assert unknown.json() == {"detail": "Unknown ISBN: none"}
    assert client.post("/api/v1/recommendations", json={"isbns": []}).status_code == 422
    assert client.get("/api/v1/books").status_code == 422


def test_model_info(client: TestClient) -> None:
    assert client.get("/api/v1/model").json() == {"metadata": {"model": "test"}}


def test_cors(client: TestClient) -> None:
    allowed = client.get("/health", headers={"Origin": "https://example.com"})
    assert allowed.headers["access-control-allow-origin"] == "https://example.com"
