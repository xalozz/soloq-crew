"""Avisos a Discord: la URL del webhook (lleva el token) no puede acabar en el registro."""

import io
import logging
import unittest

import httpx

from soloq.discord import send_discord


class TestDiscord(unittest.TestCase):
    def test_webhook_fuera_del_registro(self):
        salida = io.StringIO()
        handler = logging.StreamHandler(salida)
        root = logging.getLogger()
        nivel = root.level
        root.addHandler(handler)
        root.setLevel(logging.INFO)      # como soloq.bucle y soloq.update
        try:
            for codigo in (200, 400):
                http = httpx.Client(transport=httpx.MockTransport(lambda r, c=codigo: httpx.Response(c)))
                res = send_discord([{"title": "x"}], url="https://discord.test/api/webhooks/1/TOKEN", http=http)
                self.assertEqual(res["ok"], codigo == 200)
        finally:
            root.removeHandler(handler)
            root.setLevel(nivel)
        self.assertNotIn("TOKEN", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
