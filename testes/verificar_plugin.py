"""Testa a API do plugin com contexto simulado. Não requer Hermes nem acesso de rede."""
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
NAME = "sharepoint-enterprise"


def load(directory):
    ns = "teste_spo2"
    spec = importlib.util.spec_from_file_location(ns, directory / "__init__.py",
                                                   submodule_search_locations=[str(directory)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[ns] = module
    spec.loader.exec_module(module)
    return module


plugin = load(ROOT)
from teste_spo2.skills.governanca.scripts import graph_leitura as graph


class Context:
    def __init__(self, **settings):
        self.settings = settings
        self.tools, self.skills, self.commands = {}, {}, {}
        plugin.register(self)

    def get_config(self, key, default=None):
        return self.settings.get(key, default)

    def register_tool(self, *, name, toolset, schema, handler):
        if name in self.tools or toolset != NAME or schema["name"] != name:
            raise RuntimeError(name)
        self.tools[name] = (handler, schema)

    def register_skill(self, name, path):
        self.skills[name] = path

    def register_command(self, name, *, handler, description):
        self.commands[name] = handler

    def call(self, action, **kw):
        return json.loads(self.tools["spo2_" + action][0](kw, conversation_id="fake", task_id="fake"))

    def cmd(self, args):
        return self.commands["spo2"](args)


class PluginTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name).resolve()
        self.p = self.tmp / "dados com espaço"
        shutil.copytree(ROOT / "laboratorio", self.p)
        self.cfg = self.p / "perfil.json"

    def config(self, **updates):
        data = json.loads(self.cfg.read_text(encoding="utf-8"))
        data.update(updates)
        self.cfg.write_text(json.dumps(data), encoding="utf-8")

    def test_manifesto(self):
        ctx = Context()
        manifest = (ROOT/"plugin.yaml").read_text(encoding="utf-8").splitlines()
        self.assertEqual(set(ctx.tools), {s.strip()[2:] for s in manifest if s.strip().startswith("- spo2_")})
        self.assertEqual(len(ctx.tools), 8)
        self.assertEqual(set(ctx.skills), {"governanca","administracao"})
        for name, path in ctx.skills.items():
            self.assertTrue(path.is_file())
            self.assertIn("name: "+name+"\n",path.read_text(encoding="utf-8"))
        self.assertEqual(set(ctx.call("status")["skills_registradas"]),set(ctx.skills))
        for _, schema in ctx.tools.values():
            self.assertFalse(schema["parameters"]["additionalProperties"])
        self.assertNotIn("triagem", sys.modules)
        self.assertNotIn("spo_v2", sys.modules)

    def test_sem_acesso_externo(self):
        with patch("socket.socket.connect", side_effect=AssertionError("rede")) as network:
            c = Context()
            self.assertIn("5 sites", c.cmd("demo"))
            self.assertIn("2 acima", c.cmd("demo"))
            self.assertIn("/spo2 status", c.cmd("ajuda"))
            self.assertEqual(c.call("demo")["fonte"], "demonstracao_ficticia")
            self.assertFalse(c.call("status")["escrita_microsoft_365"])
            self.assertIn("error", c.call("auditar", modo="compartilhamento"))
            network.assert_not_called()

    def test_guias(self):
        c = Context()
        for topic in plugin.DOCS:
            self.assertTrue(c.call("guia", tema=topic)["texto"].strip())
        self.assertIn("error", c.call("guia", tema="../perfil.json"))

    def test_comandos(self):
        c = Context(perfil=str(self.p))
        self.assertEqual(c.call("status")["perfil"], "laboratorio")
        for mode, total in zip(plugin.core.MODES, [5, 3, 3]):
            self.assertEqual(json.loads(c.cmd("auditar " + mode))["registros"], total)
        self.assertEqual(json.loads(c.cmd("auditar compartilhamento"))["classificacao"],
                         {"acima_do_limite":2, "evidencia_insuficiente":2, "dentro_do_limite":1})
        self.assertFalse(json.loads(c.cmd("plano S01"))["executado"])
        self.assertNotIn("S01", c.cmd("auditar compartilhamento"))

    def test_entrada_limitada(self):
        c = Context(perfil=str(self.p))
        for args in ({"site":"../privado"}, {"site":"https://fake.example"}, {"site":None},
                     {"site":"S01", "aplicar":True}, {"site":"A"*65}, {"site": ["S01"]}):
            self.assertIn("error", c.call("plano", **args))
        self.assertIn("error", c.call("auditar", modo="uso", perfil="/tmp"))
        self.assertIn("error", c.call("historico", modo="uso", save=True))
        self.assertIn("/spo2 ajuda".split()[0], c.cmd("plano S01 --aplicar"))
        self.assertIn("error", c.call("status", extra="segredo"))

    def test_perfil_invalido(self):
        for options in ({"perfil":"diretorio/relativo"}, {"graph":True},
                        {"perfil":str(self.p), "memoria":"false"}):
            c = Context(**options)
            self.assertIn("aviso", c.call("status"))
            self.assertIn("error", c.call("auditar", modo="compartilhamento"))
            self.assertIn("fictícia", c.cmd("demo"))

    def test_troca_de_organizacao(self):
        c = Context(perfil=str(self.p))
        self.config(organizacao="outra")
        self.assertIn("error", c.call("auditar", modo="compartilhamento"))
        self.assertIsNone(c.call("status")["perfil"])
        self.assertEqual(Context(perfil=str(self.p)).call("status")["perfil"], "outra")

    def test_memoria_somente_leitura(self):
        c = Context(perfil=str(self.p), memoria=True)
        mode = "compartilhamento"
        self.assertEqual(c.call("historico", modo=mode)["amostras"], [])
        db = self.p/"memoria.sqlite3"
        self.assertFalse(db.exists())
        plugin.core.Workspace(self.p, True).history(mode, True)
        original = db.read_bytes()
        self.assertFalse(c.call("historico", modo=mode)["gravado"])
        self.assertEqual(original, db.read_bytes())
        self.assertIn("error", Context(perfil=str(self.p)).call("historico", modo=mode))
        self.config(organizacao="outra")
        self.assertIn("error", Context(perfil=str(self.p), memoria=True).call("historico", modo=mode))

    def test_graph_com_respostas_simuladas(self):
        self.config(graph={"client_id":"22222222-2222-4222-8222-222222222222",
                           "certificado":str(self.p/"nao-existe.pem"),
                           "sites":{"S01":"/sites/Piloto"},"ler_politica":True})
        with patch.object(graph, "token_for", return_value="mock") as token, \
             patch.object(graph, "request_json") as get:
            disabled = Context(perfil=str(self.p))
            self.assertIn("error", disabled.call("politica"))
            c = Context(perfil=str(self.p), graph=True)
            self.assertIn("error", c.call("site", site="S02"))
            token.assert_not_called()
            get.return_value = {"sharingCapability":"disabled", "secretField":"privado"}
            self.assertEqual(c.call("politica")["sharingCapability"], "disabled")
            self.assertNotIn("privado", c.cmd("politica"))
            get.return_value = {"id":"exemplo.sharepoint.com,1,2",
                                "webUrl":"https://exemplo.sharepoint.com/sites/Piloto"}
            self.assertTrue(c.call("site", site="S01")["identidade_do_site_conferida"])
            self.assertNotIn("https:", c.cmd("site S01"))

    def test_excecao_sanitizada(self):
        c = Context(perfil=str(self.p))
        with patch.object(plugin.core.Workspace, "audit", side_effect=OSError("segredo")):
            out = c.call("auditar", modo="compartilhamento")
            self.assertIn("error", out)
            self.assertNotIn("segredo", str(out))

    def test_comando_desconhecido(self):
        c = Context(perfil=str(self.p))
        self.assertEqual(c.cmd("acao_invalida"), c.cmd("ajuda"))
        self.assertEqual(c.cmd("auditar uso extra"), c.cmd("ajuda"))
        self.assertIn("error",c.call("guia",tema="../outro"))

    def test_sem_api_de_skills(self):
        with self.assertRaises(RuntimeError):
            plugin.register(object())

    def test_pacote_nativo(self):
        self.assertTrue((ROOT/"plugin.yaml").is_file())
        self.assertFalse(list(ROOT.rglob("*.ps1")))
        self.assertFalse((ROOT/"instalar.py").exists())
        for path in Context().skills.values():
            self.assertTrue(path.resolve().is_relative_to(ROOT/"skills"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
