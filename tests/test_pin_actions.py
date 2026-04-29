"""Pin 的创建/转存/删除/上传/评论等操作测试。

这些测试会创建真实的 Pin，并在结束时进行清理。
"""
import os
import uuid
import tempfile
import pytest

PINTEREST_USERNAME = os.environ.get("PINTEREST_USERNAME", "ccocoho")


@pytest.fixture(scope="module")
def test_board(pinterest):
    """为 Pin 操作测试创建一个临时画板。"""
    board_name = f"pin_test_{uuid.uuid4().hex[:8]}"
    resp = pinterest.create_board(name=board_name)
    board = resp.json()["resource_response"]["data"]
    yield board
    # 清理
    try:
        pinterest.delete_board(board_id=board["id"])
    except Exception:
        pass


@pytest.fixture(scope="module")
def owned_pin(pinterest, test_board):
    """创建一个当前用户拥有的 Pin，供需要的测试复用。"""
    resp = pinterest.pin(
        board_id=test_board["id"],
        image_url="https://upload.wikimedia.org/wikipedia/commons/thumb/c/c3/Python-logo-notext.svg/200px-Python-logo-notext.svg.png",
        description="Test pin for actions",
        title="Owned Test Pin",
    )
    pin = resp.json()["resource_response"]["data"]
    yield pin
    # 清理：如果 Pin 仍存在则删除
    try:
        pinterest.delete_pin(pin_id=pin["id"])
    except Exception:
        pass


class TestPinActions:
    """分组以共享 `test_board` fixture，并集中运行。"""

    def test_pin_from_url(self, pinterest, test_board):
        resp = pinterest.pin(
            board_id=test_board["id"],
            image_url="https://upload.wikimedia.org/wikipedia/commons/thumb/c/c3/Python-logo-notext.svg/200px-Python-logo-notext.svg.png",
            description="Integration test pin",
            title="Test Pin",
        )
        data = resp.json()
        assert "resource_response" in data
        pin = data["resource_response"]["data"]
        assert "id" in pin

        # 记录下来供后续清理
        self.__class__._created_pin_id = pin["id"]

    def test_delete_pin(self, pinterest):
        pin_id = getattr(self.__class__, "_created_pin_id", None)
        if pin_id is None:
            pytest.skip("No pin was created to delete")
        resp = pinterest.delete_pin(pin_id=pin_id)
        assert resp.status_code == 200

    def test_repin(self, pinterest, test_board):
        """从搜索结果中转存（repin）一个现有 Pin。"""
        results = pinterest.search(scope="pins", query="nature wallpaper", page_size=5, reset_bookmark=True)
        if not results:
            pytest.skip("No search results to repin")

        resp = pinterest.repin(board_id=test_board["id"], pin_id=results[0]["id"])
        data = resp.json()
        assert "resource_response" in data
        repin = data["resource_response"]["data"]

        # 清理
        if "id" in repin:
            pinterest.delete_pin(pin_id=repin["id"])


class TestUploadPin:

    @pytest.mark.xfail(reason="upload-image/ endpoint returns 400; Pinterest now uploads via service worker")
    def test_upload_pin(self, pinterest, test_board):
        """将本地图片文件上传为一个 Pin。"""
        # 创建一个最小可用的 PNG 文件
        import struct
        import zlib

        def make_png():
            """生成一个 1x1 的红色 PNG。"""
            raw_data = b'\x00\xff\x00\x00'  # filter 字节 + RGB
            compressed = zlib.compress(raw_data)

            def chunk(chunk_type, data):
                c = chunk_type + data
                return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)

            sig = b'\x89PNG\r\n\x1a\n'
            ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
            idat = chunk(b'IDAT', compressed)
            iend = chunk(b'IEND', b'')
            return sig + ihdr + idat + iend

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            f.write(make_png())
            tmp_path = f.name

        try:
            resp = pinterest.upload_pin(
                board_id=test_board["id"],
                image_file=tmp_path,
                description="Upload test pin",
                title="Upload Test",
            )
            data = resp.json()
            assert "resource_response" in data
            pin = data["resource_response"]["data"]
            assert "id" in pin

            # 清理
            pinterest.delete_pin(pin_id=pin["id"])
        finally:
            os.unlink(tmp_path)


class TestCommentActions:

    def test_comment_and_delete(self, pinterest, owned_pin):
        """在自己的 Pin 下创建评论，然后删除该评论。"""
        pin_id = owned_pin["id"]

        resp = pinterest.comment(pin_id=pin_id, text="Integration test comment")
        data = resp.json()
        assert "resource_response" in data
        comment = data["resource_response"]["data"]
        assert "id" in comment

        # 删除评论
        resp = pinterest.delete_comment(pin_id=pin_id, comment_id=comment["id"])
        assert resp.status_code == 200

    def test_get_comments_all(self, pinterest, owned_pin):
        """`get_comments_all` 内部通过循环调用 `get_comments` 来拉取全部评论。"""
        result = pinterest.get_comments_all(pin_id=owned_pin["id"])
        assert isinstance(result, list)


