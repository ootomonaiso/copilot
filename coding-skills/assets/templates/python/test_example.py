"""pytestのfixture/parametrizeの標準パターン。コピーして書き換える。"""

import pytest


@pytest.fixture
def client():
    """setup → yield → teardown。高コストでない限りfunctionスコープのまま使う。"""
    resource = create_resource()
    yield resource
    resource.close()


@pytest.mark.parametrize(
    "input_value,expected",
    [
        pytest.param(1, 1, id="identity"),
        pytest.param(-1, 1, id="negative"),
        pytest.param(0, 0, id="zero"),
    ],
)
def test_abs(input_value, expected):
    assert abs(input_value) == expected


class TestUserCreation:
    """関連するテストはクラスでグルーピングしてもよい(必須ではない)。"""

    def test_creates_with_valid_data(self, client):
        result = client.create_user(name="Alice", age=30)
        assert result.name == "Alice"

    def test_rejects_invalid_age(self, client):
        with pytest.raises(ValueError, match="age must be positive"):
            client.create_user(name="Bob", age=-1)


@pytest.mark.asyncio
async def test_async_fetch():
    """非同期関数のテストには pytest-asyncio を使う。"""
    result = await fetch_all(["https://example.com/a", "https://example.com/b"])
    assert len(result) == 2
