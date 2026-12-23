"""Testes locais da v2 para o Hermes Agent. Não acessam contas reais."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch,MagicMock

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
import spo_v2 as s
import graph_leitura as graph
EXPECTED={"acima_do_limite":2,"evidencia_insuficiente":2,"dentro_do_limite":1}


class Local(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.p=Path(folder.name).resolve()
        self.pref=self.p/"perfil.json"
        self.csv=self.p/"compartilhamento.csv"
        shutil.copyfile(s.DEMO,self.csv)
        self.c=json.loads((BASE.parent/"assets"/"perfil.exemplo.json").read_text(encoding="utf-8"))
        self.write()

    def write(self):
        self.pref.write_text(json.dumps(self.c),encoding="utf-8")

    def enable(self):
        self.c["graph"]={"client_id":"22222222-2222-4222-8222-222222222222",
                         "certificado":str(self.p/"ficticio.pem"),
                         "sites":{"S01":"/sites/Teste"},"ler_politica":True}
        self.write()

    def test_demo(self):
        self.assertEqual(s.demo()["classificacao"],EXPECTED)
        self.assertFalse(s.inspect_install()["escrita_microsoft_365"])

    def test_rows(self):
        w=s.Workspace(self.p)
        self.assertEqual(w.audit("compartilhamento")["classificacao"],EXPECTED)
        self.assertNotIn("S01",json.dumps(w.audit("compartilhamento")))
        self.assertEqual(w.plan("S01")["decisao"],"revisao_humana")
        self.assertEqual(w.plan("S03")["decisao"],"manter_sem_ampliar")
        for key in ("S02","S04"):
            self.assertEqual(w.plan(key)["decisao"],"coletar_evidencia")
        for key in ("../dados","inexistente",""):
            self.assertRaises(s.Problem,w.plan,key)

    def test_invalid_csv(self):
        for body in ("X,Y\nA,B\n",s.DEMO.read_text()+"S01,Identity,Disabled,Disabled\n"):
            self.csv.write_text(body)
            self.assertRaises(s.Problem,s.Workspace(self.p).audit,"compartilhamento")

    def test_modes(self):
        w=s.Workspace(self.p)
        (self.p/"uso.csv").write_text(",".join(s.triagem.USO)+"\nA,2026-06-01,180,False,2026-01-01,850,1000\n")
        (self.p/"licencas.csv").write_text(",".join(s.triagem.SKU)+"\nB,User,Enabled,100,96\n")
        self.assertEqual(w.audit("licencas")["contagens"],{"revisar_saldo":1})
        self.assertEqual(w.audit("uso")["contagens"],{"revisar_atividade":1})
        self.c["cota_manual_percentual"]=85
        self.write()
        self.assertRaises(s.Problem,w.audit,"uso")
        self.assertIn("revisar_cota",s.Workspace(self.p).audit("uso")["contagens"])

    def test_memory_and_drift(self):
        self.assertRaises(s.Problem,s.Workspace(self.p).history,"compartilhamento")
        w=s.Workspace(self.p,True)
        w.history("compartilhamento",True)
        self.csv.write_text(self.csv.read_text().replace("ExternalUserAndGuestSharing","Disabled"))
        self.assertEqual(w.history("compartilhamento",True)["delta_registros_com_sinal"],-1)
        self.assertNotIn("S01",json.dumps(w.history("compartilhamento")))
        self.c["tenant_id"]="33333333-3333-4333-8333-333333333333"
        self.write()
        self.assertRaises(s.Problem,w.audit,"compartilhamento")
        self.assertRaises(s.Problem,s.Workspace(self.p,True).history,"compartilhamento")

    def test_retention(self):
        w=s.Workspace(self.p,True)
        for _ in range(92):
            w.history("compartilhamento",True)
        db=s.sqlite3.connect(self.p/"memoria.sqlite3")
        try:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM journal").fetchone()[0],90)
        finally:
            db.close()

    def test_profile_boundary(self):
        self.assertRaises(s.Problem,s.Workspace().audit,"uso")
        self.assertRaises(s.Problem,s.Workspace(self.p).audit,"../outro")
        self.c["host"]="exemplo.sharepoint.com.invalid"
        self.write()
        self.assertRaises(s.Problem,s.Workspace,self.p)

    def test_graph_closed(self):
        self.enable()
        with patch.object(graph,"token_for") as token:
            self.assertRaises(s.Problem,s.Workspace(self.p).graph,"site","S01")
            self.assertRaises(s.Problem,s.Workspace(self.p,False,True).graph,"site","S02")
            self.c["graph"]["ler_politica"]=False
            self.write()
            self.assertRaises(s.Problem,s.Workspace(self.p,False,True).graph,"politica")
            token.assert_not_called()

    def test_graph_site_response(self):
        self.enable()
        w=s.Workspace(self.p,False,True)
        record={"webUrl":"https://exemplo.sharepoint.com/sites/Teste","id":"exemplo.sharepoint.com,1,2",
                "displayName":"sigiloso","createdDateTime":"2025-11-01T00:00:00Z"}
        with patch.object(graph,"token_for",return_value="teste"),patch.object(graph,"request_json",return_value=record) as get:
            r=w.graph("site","S01")
            self.assertNotIn("sigiloso",json.dumps(r))
            self.assertTrue(r["identidade_do_site_conferida"])
            self.assertIn("/v1.0/sites/exemplo.sharepoint.com:/sites/Teste",get.call_args.args[0])
            get.return_value={**record,"webUrl":"https://outro.sharepoint.com/sites/Teste"}
            self.assertRaises(s.Problem,w.graph,"site","S01")
            get.return_value={"sharingCapability":"disabled","isSiteCreationEnabled":False,"sharingAllowedDomainList":["privado"]}
            self.assertEqual(w.graph("politica")["sharingCapability"],"disabled")
            self.assertNotIn("privado",json.dumps(w.graph("politica")))

    def test_http(self):
        with patch.object(graph.http.client,"HTTPSConnection") as conn,patch.object(graph.time,"sleep") as sleep:
            obj=conn.return_value
            limited=MagicMock(status=429)
            limited.getheader.return_value="5"
            success=MagicMock(status=200)
            success.read.return_value=b'{"v":1}'
            obj.getresponse.side_effect=[limited,success]
            self.assertEqual(graph.request_json("/v1.0/admin/sharepoint/settings","teste"),{"v":1})
            sleep.assert_called_once_with(5)
            self.assertEqual(obj.request.call_args.args[0],"GET")
            for status in (302,401,403,404):
                obj.getresponse.side_effect=[MagicMock(status=status)]
                self.assertRaises(s.Problem,graph.request_json,"/v1.0/admin/sharepoint/settings","teste")

    def test_cli(self):
        args=[sys.executable,"-I","-B",str(BASE/"spo_v2.py")]
        cmd=subprocess.run(args+["demo"],capture_output=True,check=True)
        self.assertEqual(json.loads(cmd.stdout)["classificacao"],EXPECTED)
        self.assertNotEqual(subprocess.run(args+["invalido"],capture_output=True).returncode,0)

    def test_historico_anterior(self):
        w=s.Workspace(self.p,True)
        mode="compartilhamento"
        w.history(mode,True)
        with s.sqlite3.connect(self.p/"memoria.sqlite3") as db:
            row=json.loads(db.execute("SELECT payload FROM journal").fetchone()[0])
            row.pop("classificacao")
            row["extra"]={"formato":"formato_antigo"}
            db.execute("UPDATE journal SET payload=?",(json.dumps(row),))
        db.close()
        record=w.history(mode)["amostras"][0]["dados"]
        self.assertNotIn("extra",record)
        self.assertEqual(record["classificacao"],EXPECTED)


if __name__=="__main__":
    unittest.main(verbosity=2)
