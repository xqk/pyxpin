import json
import os
import shutil


class Registry:
    path = None
    cookies = dict()

    def __init__(self, root, username, remove_cred_file=True):
        """
        :param root: 凭据文件夹路径
        :param username: 用户名
        :param remove_cred_file: 是否删除凭据文件，默认 True
        :return: None
        """
        self.root = root
        self.username = username
        self.remove_cred_file = remove_cred_file

        cred_file_path = self._get_cred_file_path()

        # Optionally reset persisted credentials between runs/tests.
        # if self.remove_cred_file and os.path.exists(cred_file_path):
        #     if os.path.isdir(cred_file_path):
        #         shutil.rmtree(cred_file_path)
        #     else:
        #         os.remove(cred_file_path)

        if not os.path.exists(root):
            os.makedirs(root)

        try:
            with open(cred_file_path) as f:
                content = f.read()
                self.cookies = json.loads(content)
        except Exception as e:
            print("未存储凭据", e)

    def get(self, cookie_name):
        return self.cookies[cookie_name]

    def get_all(self):
        return self.cookies

    def update_all(self, cookie_dict):
        self.cookies = cookie_dict
        self._persist()

    def set(self, key, value):
        self.cookies[key] = value
        self._persist()

    def _persist(self):
        cred_file_path = self._get_cred_file_path()
        print("将凭据写入文件 " + cred_file_path)
        f = open(cred_file_path, "w")
        f.write(json.dumps(self.cookies))
        f.close()

    def _get_cred_file_path(self):
        return os.path.join(self.root, self.username)
