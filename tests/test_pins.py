"""Pin 相关 API 调用的测试。"""
import pytest
import json


@pytest.fixture(scope="module")
def sample_pin_id(pinterest):
    """从搜索结果中取一个 Pin ID 供测试使用。"""
    results = pinterest.search(scope="pins", query="landscape photography", page_size=5, reset_bookmark=True)
    assert len(results) > 0
    return results[0]["id"]


def test_load_pin(pinterest, sample_pin_id):
    pin_data = pinterest.load_pin(pin_id=sample_pin_id)
    assert pin_data is not None
    assert "id" in pin_data


def test_get_pinnable_images(pinterest):
    urls = pinterest.get_pinnable_images(url="https://en.wikipedia.org/wiki/Python_(programming_language)")
    assert isinstance(urls, list)


def test_home_feed(pinterest):
    result = pinterest.home_feed(page_size=10, reset_bookmark=True)
    assert isinstance(result, list)


def test_visual_search(pinterest, sample_pin_id):
    """使用 Pin 的图片进行视觉搜索（visual search）。"""
    pin_data = pinterest.load_pin(pin_id=sample_pin_id)
    # visual_search 需要 images.orig（包含 width/height）以及 image_signature
    if "images" not in pin_data or "orig" not in pin_data.get("images", {}):
        pytest.skip("Pin does not have images.orig data needed for visual search")
    if "image_signature" not in pin_data:
        pytest.skip("Pin does not have image_signature needed for visual search")

    results = pinterest.visual_search(pin_data=pin_data, reset_bookmark=True)
    # print(json.dumps(results))
    print(len(results))
    assert isinstance(results, list)
