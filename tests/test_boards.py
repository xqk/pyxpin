"""画板（board）相关 API 调用的测试。"""
import os
import uuid
import pytest

PINTEREST_USERNAME = os.environ.get("PINTEREST_USERNAME", "ccocoho")

TEST_BOARD_NAME = f"integration_test_{uuid.uuid4().hex[:8]}"


def test_boards_list(pinterest):
    result = pinterest.boards(username=PINTEREST_USERNAME, reset_bookmark=True)
    assert isinstance(result, list)


def test_boards_all(pinterest):
    result = pinterest.boards_all(username=PINTEREST_USERNAME)
    assert isinstance(result, list)


@pytest.fixture(scope="module")
def created_board(pinterest):
    """创建一个用于测试的画板，yield 出数据，最后在清理阶段删除。"""
    resp = pinterest.create_board(name=TEST_BOARD_NAME, description="Auto-generated integration test board")
    data = resp.json()
    assert "resource_response" in data
    board = data["resource_response"]["data"]
    assert board["name"] == TEST_BOARD_NAME
    yield board
    # 清理
    try:
        pinterest.delete_board(board_id=board["id"])
    except Exception:
        pass


def test_create_board(created_board):
    """画板创建逻辑已在 fixture 中完成校验。"""
    assert "id" in created_board


def test_board_feed(pinterest, created_board):
    result = pinterest.board_feed(board_id=created_board["id"], reset_bookmark=True)
    assert isinstance(result, list)


def test_board_sections_empty(pinterest, created_board):
    result = pinterest.get_board_sections(board_id=created_board["id"], reset_bookmark=True)
    assert isinstance(result, list)


def test_create_and_delete_board_section(pinterest, created_board):
    resp = pinterest.create_board_section(
        board_id=created_board["id"], section_name="test_section"
    )
    section = resp.json()["resource_response"]["data"]
    assert section["title"] == "test_section"

    # 删除分区
    pinterest.delete_board_section(section_id=section["id"])


def test_section_pins(pinterest, created_board):
    """创建分区并添加 Pin，读取分区内 Pins，最后清理。"""
    # 创建分区
    resp = pinterest.create_board_section(
        board_id=created_board["id"], section_name="pins_section"
    )
    section = resp.json()["resource_response"]["data"]
    section_id = section["id"]

    # 向分区添加 Pin
    resp = pinterest.pin(
        board_id=created_board["id"],
        image_url="https://upload.wikimedia.org/wikipedia/commons/thumb/c/c3/Python-logo-notext.svg/200px-Python-logo-notext.svg.png",
        description="Section pin test",
        title="Section Test",
        section_id=section_id,
    )
    pin = resp.json()["resource_response"]["data"]

    # 读取分区内 Pins
    result = pinterest.get_section_pins(section_id=section_id, reset_bookmark=True)
    assert isinstance(result, list)

    # 清理
    pinterest.delete_pin(pin_id=pin["id"])
    pinterest.delete_board_section(section_id=section_id)


def test_board_recommendations(pinterest, created_board):
    result = pinterest.board_recommendations(board_id=created_board["id"], reset_bookmark=True)
    assert isinstance(result, list)


def test_board_invites(pinterest, created_board):
    result = pinterest.get_board_invites(board_id=created_board["id"])
    assert isinstance(result, list)


def test_board_invites_all(pinterest, created_board):
    result = pinterest.get_board_invites_all(board_id=created_board["id"])
    assert isinstance(result, list)
