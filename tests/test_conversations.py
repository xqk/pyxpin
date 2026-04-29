"""会话/消息（conversation/message）相关 API 调用的测试。"""
import pytest


def test_get_conversations(pinterest):
    result = pinterest.get_conversations()
    assert isinstance(result, list)


def test_initiate_conversation_and_send_message(pinterest):
    """与另一位用户发起会话并发送消息。"""
    # 获取自己的用户 ID
    user_data = pinterest.get_user_overview()
    own_user_id = user_data["id"]

    # 通过搜索找到另一位用户
    results = pinterest.search(scope="pins", query="art", page_size=10, reset_bookmark=True)
    other_user_id = None
    for r in results:
        if "pinner" in r and "id" in r["pinner"] and r["pinner"]["id"] != own_user_id:
            other_user_id = r["pinner"]["id"]
            break
    if other_user_id is None:
        pytest.skip("Could not find another user for conversation test")

    resp = pinterest.initiate_conversation(user_ids=[own_user_id, other_user_id])
    data = resp.json()
    assert "resource_response" in data
    conversation = data["resource_response"]["data"]
    conversation_id = conversation["id"]

    # 发送后续消息
    resp = pinterest.send_message(message="integration test", conversation_id=conversation_id)
    assert resp.status_code == 200

    # 加载会话消息列表
    messages = pinterest.load_conversation(conversation_id=conversation_id)
    assert isinstance(messages, list)
    assert len(messages) >= 1
