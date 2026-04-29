"""评论（comment）相关 API 调用的测试。"""
import pytest


@pytest.fixture(scope="module")
def pin_with_comments(pinterest):
    """通过搜索找到一个 Pin，用于尝试读取其评论。"""
    results = pinterest.search(scope="pins", query="funny cats", page_size=10, reset_bookmark=True)
    assert len(results) > 0
    return results[0]["id"]


def test_get_comments(pinterest, pin_with_comments):
    comments = pinterest.get_comments(pin_id=pin_with_comments, reset_bookmark=True)
    assert isinstance(comments, list)
