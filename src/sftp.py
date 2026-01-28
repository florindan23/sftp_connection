"""SFTP connection with paramiko"""

import paramiko


class SFTP:
    def __init__(self, hostname: str, username: str, password: str, *,  port=22, timeout=10, allow_unknown_hosts=True):
        self.hostname = hostname
        self.__username = username
        self.__password = password
        self.port = port
        self.timeout = timeout
        self.allow_unknown_hosts = allow_unknown_hosts
        self._ssh = None
        self._sftp = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close_connection()

    def connect(self) -> None:
        if self._ssh or self._sftp:
            return None

        client = paramiko.SSHClient()

        if self.allow_unknown_hosts:
            client.set_missing_host_key_policy(paramiko.MissingHostKeyPolicy())

        client.connect(
            hostname=self.hostname,
            username=self.__username,
            password=self.__password,
            port=self.port,
            timeout=self.timeout,
        )
        self._ssh = client
        self._sftp = client.open_sftp()

    def close_connection(self):
        if self._sftp is not None:
            self._sftp.close()
        if self._ssh is not None:
            self._ssh.close()

    def is_alive(self) -> bool:
        """Return True if alive.
        Return False otherwise
        """

        if not self._ssh:
            return False
        t = self._ssh.get_transport()
        if not t or not t.is_active():
            return False
        try:
            t.send_ignore()
            return True
        except Exception:
            return False

    def read_text(self, remote_file: str) -> str:
        """Read text from remote file"""

        if self._sftp is None:
            raise RuntimeError("There is no SFTP connection")
        with self._sftp.open(remote_file, mode="r") as fr:
            data = fr.read()
            return data.decode()


if __name__ == '__main__':
    # with SFTP("hostname", "username", "your_pass", port=22, timeout=20) as sftp:
    #     while sftp.is_alive():
    #         try:
    #             content = sftp.read_text("remote_path_to_text_file")
    #             print(content)
    #         except Exception:
    #             if not sftp.is_alive():
    #                 sftp.connect()

    with SFTP("hostname", "username", "your_pass", port=22, timeout=20) as sftp:
        content = sftp.read_text("remote_path_to_text_file")