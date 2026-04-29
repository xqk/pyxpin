"""登出（logout）相关测试。

由于登出会使会话失效，本测试应放在最后运行（历史原因：曾通过类名 zzz 前缀控制顺序）。
为避免影响同一次运行中的其他测试，默认跳过。
需要时可显式运行：`pytest tests/test_logout.py -v`
"""
import pytest


@pytest.mark.skip(reason="Logout invalidates session - run manually with: pytest tests/test_logout.py -v --override-ini='addopts='")
def test_logout(pinterest):
    """logout 应返回 200。注意：这会使当前会话 cookies 失效。"""
    resp = pinterest.logout()
    assert resp.status_code == 200
