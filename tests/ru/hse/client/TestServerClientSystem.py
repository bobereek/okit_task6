import os
import time
import socket
from http.client import HTTPConnection
from pathlib import Path
from shutil import which
from subprocess import PIPE, STDOUT, Popen, TimeoutExpired
from uuid import uuid4

import pytest

from ru.hse.client.Client import Client


def _wait_for_server(host: str, port: int, timeout_s: float = 12.0) -> None:
    deadline = time.monotonic() + timeout_s
    last_error = ""
    while time.monotonic() < deadline:
        connection = HTTPConnection(host, port, timeout=0.3)
        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            body = response.read().decode(errors="replace")
            if response.status == 200 and "Server is online" in body:
                return
            last_error = f"HTTP {response.status}: {body[:200]}"
        except (OSError, ConnectionError) as error:
            last_error = str(error)
        finally:
            connection.close()
        time.sleep(0.1)
    raise RuntimeError(
        f"Java server not ready on {host}:{port} after {timeout_s}s: {last_error}"
    )


def _stop_server(process):
    if process.poll() is not None:
        return
    try:
        if process.stdin is not None:
            process.stdin.write("stop\n")
            process.stdin.flush()
        process.wait(timeout=5)
    except (BrokenPipeError, TimeoutExpired):
        process.terminate()
        try:
            process.wait(timeout=3)
        except TimeoutExpired:
            process.kill()
            process.wait(timeout=3)


class TestServerClientSystem:
    @pytest.fixture(scope="module")
    def server_for_tests(self, tmp_path_factory):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield server_url
            return

        project_root = Path(__file__).resolve().parents[4]
        jar_path = project_root / "server" / "HomeTask04Java.jar"
        java = which("java")
        if java is None:
            pytest.fail("Java is required for the system tests")

        host = "127.0.0.1"
        with socket.socket() as available_socket:
            available_socket.bind((host, 0))
            port = available_socket.getsockname()[1]

        workdir = tmp_path_factory.mktemp("bank-server")
        log_path = workdir / "server.log"
        with log_path.open("w") as log, Popen(
            [java, "-jar", str(jar_path), str(port)],
            cwd=workdir,
            stdin=PIPE,
            stdout=log,
            stderr=STDOUT,
            text=True,
        ) as process:
            try:
                try:
                    _wait_for_server(host, port)
                except RuntimeError as error:
                    server_output = log_path.read_text(errors="replace")[-2000:]
                    raise RuntimeError(
                        f"{error}\nJava server log:\n{server_output}"
                    ) from error
                yield f"http://{host}:{port}"
            finally:
                _stop_server(process)
                print(log_path.read_text(errors="replace")[-3000:])

    @pytest.fixture
    def client(self, server_for_tests):
        return Client(server_for_tests, None)

    def test_client_register_success(self, client):
        # arrange
        rand_value = uuid4().hex[:12]
        login = f"loginRegisterCorrect_{rand_value}"

        # act
        account = client.register(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        client.logout(account)

    def test_client_login_success(self, client):
        # arrange
        rand_value = uuid4().hex[:12]
        login = f"loginCorrectForRelogin_{rand_value}"
        account = client.register(login, "somePassword")
        client.logout(account)

        # act
        account = client.login(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        client.logout(account)
