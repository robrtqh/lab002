import pytest
from fastapi.testclient import TestClient

from lab6.application import create_app


@pytest.fixture
def app(tmp_path):
    return create_app(tmp_path / "heroes.json")


@pytest.fixture
def client(app):
    return TestClient(app)


def create_hero(client, name="Merlin", hero_class="mage"):
    response = client.post("/api/v1/heroes", json={"name": name, "heroClassCode": hero_class})
    assert response.status_code == 201
    return response


# --- успешные сценарии ---

def test_created_hero_can_be_read_by_location(client):
    created = create_hero(client, "Маг Артур")  # кириллица и пробел в имени

    found = client.get(created.headers["location"])

    assert found.status_code == 200
    assert found.json()["name"] == "Маг Артур"
    assert found.json() == created.json()


def test_new_hero_has_starting_state(client):
    hero = create_hero(client).json()

    assert hero["gold"] == 50
    assert hero["maxHealth"] == 85
    assert hero["inventory"] == []
    assert hero["achievements"] == []


def test_unknown_fields_in_request_are_ignored(client):
    response = client.post(
        "/api/v1/heroes", json={"name": "Merlin", "heroClassCode": "mage", "gold": 1000}
    )

    assert response.status_code == 201
    assert response.json()["gold"] == 50


def test_catalog_endpoints(client):
    classes = client.get("/api/v1/hero-classes").json()
    assert {item["code"] for item in classes} == {"warrior", "ranger", "mage"}
    assert all(len(item["starterKit"]) == 2 for item in classes)

    assert len(client.get("/api/v1/locations").json()) == 4
    assert len(client.get("/api/v1/tactics").json()) == 3
    assert len(client.get("/api/v1/shop/items").json()) == 5
    assert client.get("/api/v1/heroes").json() == []  # пустой список, а не ошибка


def test_trade_and_equipment_flow_changes_game_state(client):
    create_hero(client)

    bought = client.post("/api/v1/heroes/Merlin/purchases", json={"itemCode": "chainmail"})
    assert bought.status_code == 200
    assert bought.json()["goldChange"] == -40
    assert bought.json()["hero"]["gold"] == 10

    equipped = client.post("/api/v1/heroes/Merlin/equipment-changes", json={"inventoryIndex": 0})
    assert equipped.status_code == 200
    assert equipped.json()["hero"]["armor"]["code"] == "chainmail"
    assert equipped.json()["hero"]["inventory"][0]["item"]["code"] == "linen-robe"

    sold = client.post("/api/v1/heroes/Merlin/sales", json={"inventoryIndex": 0})
    assert sold.status_code == 200
    assert sold.json()["goldChange"] == 7
    assert sold.json()["hero"]["gold"] == 17
    assert sold.json()["hero"]["inventory"] == []


def test_expedition_returns_report_and_hero_and_fills_journal(client):
    create_hero(client)
    assert client.get("/api/v1/heroes/Merlin/expeditions").json() == []

    result = client.post(
        "/api/v1/heroes/Merlin/expeditions", json={"locationCode": "forest", "tacticCode": "cautious"}
    )

    assert result.status_code == 200
    body = result.json()
    assert body["expedition"]["locationCode"] == "forest"
    assert body["expedition"]["tacticCode"] == "cautious"
    assert body["expedition"]["battle"]["outcome"] in ("victory", "defeat")
    assert body["hero"]["name"] == "Merlin"
    assert len(client.get("/api/v1/heroes/Merlin/expeditions").json()) == 1


# --- ошибки ---

def test_blank_name_gives_validation_error(client):
    response = client.post("/api/v1/heroes", json={"name": " ", "heroClassCode": "mage"})

    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert body["fields"][0]["field"] == "name"


def test_missing_inventory_index_gives_validation_error(client):
    create_hero(client)

    response = client.post("/api/v1/heroes/Merlin/sales", json={})

    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"


def test_duplicate_hero_name_gives_409(client):
    create_hero(client)

    response = client.post("/api/v1/heroes", json={"name": "Merlin", "heroClassCode": "warrior"})

    assert response.status_code == 409
    assert response.json()["code"] == "HERO_NAME_TAKEN"


def test_unknown_hero_gives_404(client):
    for response in (
        client.get("/api/v1/heroes/Nobody"),
        client.get("/api/v1/heroes/Nobody/expeditions"),
    ):
        assert response.status_code == 404
        assert response.json()["code"] == "HERO_NOT_FOUND"


def test_unknown_codes_give_400(client):
    assert client.post(
        "/api/v1/heroes", json={"name": "A", "heroClassCode": "dwarf"}
    ).json()["code"] == "UNKNOWN_CODE"

    create_hero(client)
    response = client.post("/api/v1/heroes/Merlin/purchases", json={"itemCode": "no-such-item"})
    assert response.status_code == 400
    assert response.json()["code"] == "UNKNOWN_CODE"


def test_purchase_without_enough_gold_gives_409(client):
    create_hero(client)

    response = client.post("/api/v1/heroes/Merlin/purchases", json={"itemCode": "iron-sword"})

    assert response.status_code == 409
    assert response.json()["code"] == "INSUFFICIENT_GOLD"
    assert client.get("/api/v1/heroes/Merlin").json()["gold"] == 50  # золото не списано


def test_sale_with_wrong_index_keeps_purchase_in_inventory(client):
    create_hero(client)
    bought = client.post("/api/v1/heroes/Merlin/purchases", json={"itemCode": "chainmail"})
    assert bought.status_code == 200

    sale = client.post("/api/v1/heroes/Merlin/sales", json={"inventoryIndex": 1})

    assert sale.status_code == 400
    assert sale.json()["code"] == "INVALID_INVENTORY_INDEX"
    assert client.get("/api/v1/heroes/Merlin").json() == bought.json()["hero"]


def test_unknown_url_has_same_error_format(client):
    response = client.get("/api/v1/nothing")

    assert response.status_code == 404
    assert response.json()["code"] == "HTTP_ERROR"


def test_unexpected_error_gives_500_without_stacktrace(app, monkeypatch):
    def boom():
        raise RuntimeError("секретная причина")

    monkeypatch.setattr(app.state.service, "get_heroes", boom)
    client = TestClient(app, raise_server_exceptions=False)  # иначе тест сам получит исключение

    response = client.get("/api/v1/heroes")

    assert response.status_code == 500
    assert response.json()["code"] == "INTERNAL_ERROR"
    assert "секретная" not in response.text
    assert "Traceback" not in response.text


# --- документация ---

def test_swagger_ui_is_available(client):
    assert client.get("/docs").status_code == 200


@pytest.mark.parametrize("method, path", [
    ("get", "/api/v1/hero-classes"),
    ("get", "/api/v1/locations"),
    ("get", "/api/v1/tactics"),
    ("get", "/api/v1/shop/items"),
    ("get", "/api/v1/heroes"),
    ("post", "/api/v1/heroes"),
    ("get", "/api/v1/heroes/{heroName}"),
    ("post", "/api/v1/heroes/{heroName}/purchases"),
    ("post", "/api/v1/heroes/{heroName}/sales"),
    ("post", "/api/v1/heroes/{heroName}/equipment-changes"),
    ("post", "/api/v1/heroes/{heroName}/expeditions"),
    ("get", "/api/v1/heroes/{heroName}/expeditions"),
])
def test_openapi_describes_every_operation_of_the_contract(client, method, path):
    paths = client.get("/openapi").json()["paths"]

    assert method in paths[path]