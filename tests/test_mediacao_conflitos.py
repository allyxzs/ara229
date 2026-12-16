import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mediacao_conflitos.core import caso_demo, grafico_svg, mascarar, mediar
from mediacao_conflitos.server import criar_servidor


class TestNucleo(unittest.TestCase):
    def test_demo_viabilidade_e_clausulas(self):
        r = mediar(caso_demo())
        self.assertEqual(r["viabilidade"], 74)
        self.assertEqual(r["veredito"], "acordo provável")
        self.assertEqual(len(r["clausulas"]), 9)
        self.assertTrue(any("Reparação" in c for c in r["clausulas"]))
        self.assertTrue(any("Revisão em 30 dias" in c for c in r["clausulas"]))

    def test_temas_ordenados_por_tensao(self):
        r = mediar(caso_demo())
        tensoes = [t["tensao"] for t in r["temas"]]
        self.assertEqual(tensoes, sorted(tensoes, reverse=True))
        self.assertEqual(r["temas"][0]["tema"], "horário de silêncio")

    def test_impasse_derruba_viabilidade(self):
        caso = caso_demo()
        caso["partes"][0]["pedidos"][0].update(intensidade=5, flexibilidade=1)
        r = mediar(caso)
        self.assertTrue(r["temas"][0]["impasse"])
        self.assertLess(r["viabilidade"], 74)
        self.assertTrue(any("mediador humano" in x for x in r["riscos"]))

    def test_mascara_segredo(self):
        self.assertNotIn("exemplo-secreto", json.dumps(mediar(caso_demo())))
        self.assertEqual(mascarar("senha: abc123 fim"), "senha=*** fim")

    def test_validacao(self):
        with self.assertRaises(ValueError):
            mediar({"partes": [{"nome": "Só uma", "pedidos": []}]})
        caso = caso_demo()
        caso["partes"][1]["pedidos"][0]["intensidade"] = 9
        with self.assertRaises(ValueError):
            mediar(caso)

    def test_demo_e_grafico_deterministicos(self):
        self.assertEqual(mediar(caso_demo()), mediar(caso_demo()))
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("viabilidade 74/100", grafico_svg())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as resp:
            return resp.status, resp.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo), {"ok": True, "agente": "ara229", "porta": 2290})

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["resultado"]["viabilidade"], 74)
        _, pagina = self._get("/")
        self.assertIn("mesa redonda", pagina.lower())
        self.assertIn("229", pagina)

    def test_post_mediar(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/mediar",
            data=json.dumps(caso_demo()).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            r = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(r["veredito"], "acordo provável")


if __name__ == "__main__":
    unittest.main()
