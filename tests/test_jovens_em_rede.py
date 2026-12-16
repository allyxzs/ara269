import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from jovens_em_rede import core  # noqa: E402
from jovens_em_rede.server import fazer_handler  # noqa: E402


class TestNucleo(unittest.TestCase):
    def test_demo_totais(self):
        r = core.demo()
        self.assertEqual(r["total_projetos"], 6)
        self.assertEqual(r["total_participantes"], 99)
        self.assertEqual(r["concluidos"], 1)

    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.texto_relatorio(core.demo()),
                         core.texto_relatorio(core.demo()))

    def test_ordenacao_por_protagonismo(self):
        r = core.demo()
        valores = [p["protagonismo"] for p in r["projetos"]]
        self.assertEqual(valores, sorted(valores, reverse=True))

    def test_estados(self):
        por_nome = {p["nome"]: p["estado"] for p in core.demo()["projetos"]}
        self.assertEqual(por_nome["Mutirão da Praça"], "concluído")
        self.assertEqual(por_nome["Círculo de Leitura"], "parado")
        self.assertEqual(por_nome["Rádio do Bairro"], "esfriando")
        self.assertEqual(por_nome["Horta da Escola"], "em movimento")

    def test_alertas_citam_proxima_etapa(self):
        alertas = core.demo()["alertas"]
        self.assertTrue(any("Círculo de Leitura" in a for a in alertas))
        self.assertTrue(any("próximo livro" in a for a in alertas))

    def test_trilhas_agregam(self):
        trilhas = {t["trilha"]: t for t in core.demo()["trilhas"]}
        self.assertEqual(trilhas["território"]["projetos"], 2)
        self.assertEqual(trilhas["criação digital"]["participantes"], 21)

    def test_protagonismo_teto_e_piso(self):
        r = core.analisar({"projetos": [{
            "nome": "X", "meta": 1, "alcancado": 99, "etapas_total": 1,
            "etapas_feitas": 1, "participantes": 50, "horas_estudo": 99}]})
        self.assertLessEqual(r["projetos"][0]["protagonismo"], 100)
        r0 = core.analisar({"projetos": [{"nome": "Y"}]})
        self.assertEqual(r0["projetos"][0]["protagonismo"], 0)

    def test_etapas_feitas_limitadas_ao_total(self):
        r = core.analisar({"projetos": [{
            "nome": "X", "etapas_total": 3, "etapas_feitas": 9}]})
        self.assertEqual(r["projetos"][0]["etapas"], "3/3")

    def test_entrada_invalida(self):
        for ruim in ({}, {"projetos": []}, {"projetos": [{"meta": 1}]},
                     {"projetos": [{"nome": "X", "meta": -1}]},
                     {"projetos": [{"nome": "X", "meta": "muito"}]}):
            with self.assertRaises(core.ErroEntrada):
                core.analisar(ruim)

    def test_segredo_mascarado(self):
        r = core.analisar({"projetos": [{
            "nome": "Clube token=abc123secreto",
            "proxima_etapa": "usar senha: minhasenha"}]})
        texto = json.dumps(r, ensure_ascii=False)
        self.assertNotIn("abc123secreto", texto)
        self.assertNotIn("minhasenha", texto)
        self.assertIn("••••", texto)

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("Horta da Escola", svg)
        self.assertTrue(svg.startswith("<svg"))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara269", "porta": 2690})

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["total_projetos"], 6)
        _, pagina = self._get("/")
        self.assertIn("Jovens em", pagina)
        self.assertIn("2690", pagina)

    def test_post_analisar(self):
        dados = json.dumps({"projetos": [{"nome": "Novo", "meta": 2,
                                          "alcancado": 1}]}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=dados,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            self.assertEqual(json.loads(r.read())["total_projetos"], 1)

    def test_post_invalido_400(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=b"{}",
            headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
