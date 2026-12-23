"""SharePoint Enterprise v2. Ferramentas locais com perfil explícito por organização."""
import argparse
import csv
import importlib.util
import json
from pathlib import Path
import re
import sqlite3
import sys
from datetime import datetime, timezone
from types import SimpleNamespace
import uuid

HERE = Path(__file__).resolve().parent
if __package__:
    from . import triagem
else:
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import triagem
    sys.modules.setdefault("spo_v2", sys.modules[__name__])

VERSION = "2.1.0"
MODES = ("compartilhamento", "uso", "licencas")
DEMO = HERE.parent / "assets" / "demonstracao.csv"
MAX_CSV = 80 * 1024 * 1024
GUID = re.compile(r"[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}")
HOST = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,60}[a-z0-9])?\.sharepoint\.com")
ALIAS = re.compile(r"[a-z][a-z0-9_-]{1,39}")
KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")


class Problem(Exception):
    """Mensagem própria segura para apresentação ao operador."""


def need(condition, message):
    if not condition:
        raise Problem(message)


def unique_keys(pairs):
    obj = {}
    for k, v in pairs:
        need(k not in obj, "Chave duplicada na configuração.")
        obj[k] = v
    return obj


def regular(folder, name, limit):
    file = folder / name
    need(not file.is_symlink() and file.is_file() and file.resolve().parent == folder,
         "Arquivo ausente ou fora da pasta do perfil.")
    need(0 < file.stat().st_size <= limit, "Tamanho de arquivo fora do limite.")
    return file


def valid_guid(s):
    return isinstance(s, str) and GUID.fullmatch(s) and uuid.UUID(s).int > 0


def value_in(n, minimum, maximum):
    return type(n) is int and minimum <= n <= maximum


def config(root):
    p = regular(root, "perfil.json", 65536)
    c = json.loads(p.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
    need(isinstance(c,dict) and set(c)=={"organizacao","tenant_id","host","separador",
          "dias","reserva","cota_manual_percentual","graph"}, "Esquema de perfil inválido.")
    need(isinstance(c["organizacao"],str) and ALIAS.fullmatch(c["organizacao"]),
         "Informe um código de organização válido.")
    need(valid_guid(c["tenant_id"]), "Identificador de locatário inválido.")
    need(isinstance(c["host"],str) and HOST.fullmatch(c["host"]) and
         not c["host"].endswith(("-admin.sharepoint.com","-my.sharepoint.com")),
         "Use um host de sites da nuvem comercial.")
    need(c["separador"] in (",",";") and value_in(c["dias"],1,36500) and
         value_in(c["reserva"],0,10**9), "Revise separador, dias ou reserva.")
    perc = c["cota_manual_percentual"]
    need(perc is None or value_in(perc,1,100), "Revise o percentual de cota manual.")
    g = c["graph"]
    if g is not None:
        need(isinstance(g,dict) and set(g)=={"client_id","certificado","sites","ler_politica"}
             and valid_guid(g["client_id"]) and isinstance(g["certificado"],str)
             and Path(g["certificado"]).is_absolute() and type(g["ler_politica"]) is bool
             and isinstance(g["sites"],dict), "Configuração Graph inválida.")
        for k,v in g["sites"].items():
            need(KEY.fullmatch(k) and isinstance(v,str) and
                 re.fullmatch(r"/(?:sites|teams)/[A-Za-z0-9_-]{1,128}",v),
                 "Alias ou caminho de site fora do formato permitido.")
    return c


def inspect_install():
    return {"versao":VERSION,"python":sys.version.split()[0],

            "azure_identity_disponivel":bool(importlib.util.find_spec("azure") and
                                             importlib.util.find_spec("azure.identity")),
            "escrita_microsoft_365":False,"teste_de_rede":False}


def scan(file, mode, cfg):
    opt = SimpleNamespace(modo=mode,arquivo=file,separador=cfg["separador"],amostra=0,
                          dias=cfg["dias"],reserva=cfg["reserva"],
                          cota_manual=cfg["cota_manual_percentual"] is not None,
                          percentual=cfg["cota_manual_percentual"])
    try:
        data = triagem.analisar(opt)
    except (ValueError,csv.Error,UnicodeError) as exc:
        raise Problem("CSV recusado. Confira o esquema, os identificadores e o período.") from exc
    data.pop("parametros",None)
    data.pop("amostra",None)
    data.pop("amostra_truncada",None)
    if mode=="uso":
        data["criterios"]={"dias":cfg["dias"],"cota_manual_percentual":cfg["cota_manual_percentual"]}
    if mode=="licencas":
        data["criterios"]={"reserva":cfg["reserva"]}
    if mode=="compartilhamento":
        classify(data)
    return data


def classify(data):
    above=data["contagens"].get("configuracao_acima_do_limite",0)
    data["classificacao"]={"acima_do_limite":above,
                           "evidencia_insuficiente":data["com_sinal"]-above,
                           "dentro_do_limite":data["sem_sinal_nos_testes"]}


def read_sample(mode, raw):
    """Reconstruir a visão atual sem propagar extensões antigas do histórico."""
    data=json.loads(raw,object_pairs_hook=unique_keys)
    need(isinstance(data,dict) and data.get("modo")==mode, "Histórico incompatível.")
    result={"modo":mode}
    for key in ("registros","com_sinal","sem_sinal_nos_testes"):
        need(value_in(data.get(key),0,MAX_CSV), "Contagem histórica inválida.")
        result[key]=data[key]
    need(result["com_sinal"]+result["sem_sinal_nos_testes"]==result["registros"],
         "Totais inconsistentes no histórico.")
    counts=data.get("contagens")
    need(isinstance(counts,dict) and all(re.fullmatch(r"[a-z_]{1,64}",k)
         and value_in(v,0,result["com_sinal"]) for k,v in counts.items()),
         "Contagens históricas inválidas.")
    result["contagens"]=counts
    if mode=="compartilhamento":
        classify(result)
    else:
        rules=data.get("criterios",{})
        need(isinstance(rules,dict), "Critérios incompatíveis.")
        keys=("dias","cota_manual_percentual") if mode=="uso" else ("reserva",)
        result["criterios"]={k:rules[k] for k in keys if k in rules
                             and (rules[k] is None or type(rules[k]) is int)}
        if mode=="uso":
            need(data.get("periodo_dias") in (7,30,90,180) and isinstance(data.get("base"),str)
                 and triagem.data(data["base"]), "Período histórico inválido.")
            result.update(base=data["base"],periodo_dias=data["periodo_dias"])
    return result


def demo():
    cfg={"separador":",","dias":90,"reserva":5,"cota_manual_percentual":None}
    return {"fonte":"demonstracao_ficticia",**scan(DEMO,MODES[0],cfg)}


class Workspace:
    """Uma instância corresponde a um único perfil fixo durante todo o processo."""
    def __init__(self, directory=None, memory=False, allow_graph=False):
        self.root=Path(directory).resolve(strict=True) if directory else None
        self.memory=memory
        self.allow_graph=allow_graph
        self.cfg=config(self.root) if self.root else None
        need(self.cfg is not None or not (memory or allow_graph),"Informe a pasta do perfil.")
        if self.cfg:
            c=self.cfg
            self.binding=json.dumps([c["organizacao"],c["tenant_id"].lower(),c["host"]])
            self.alias=c["organizacao"]

    def verify(self):
        need(self.cfg is not None,"Sem perfil. Somente diagnóstico local e demonstração.")
        need(config(self.root)==self.cfg,"O perfil mudou. Reinicie a sessão isolada.")

    def source(self,mode):
        self.verify()
        need(mode in MODES,"Modalidade inválida.")
        return regular(self.root,mode+".csv",MAX_CSV)

    def audit(self,mode):
        p=self.source(mode)
        stamp=p.stat()
        data=scan(p,mode,self.cfg)
        latest=p.stat()
        need((stamp.st_size,stamp.st_mtime_ns,stamp.st_ino)==
             (latest.st_size,latest.st_mtime_ns,latest.st_ino),
             "CSV alterado durante a leitura. Repita a análise.")
        return {"organizacao":self.alias,"fonte":"csv_local_declarado",**data}

    def plan(self,site_key):
        need(isinstance(site_key,str) and KEY.fullmatch(site_key),"Use um alias de site válido.")
        file=self.source(MODES[0])
        before=file.stat()
        scan(file,MODES[0],self.cfg)
        target=None
        with file.open(encoding="utf-8-sig",newline="") as handle:
            rows=csv.reader(handle,delimiter=self.cfg["separador"],strict=True)
            names=[v.strip() for v in next(rows)]
            for row in rows:
                r=dict(zip(names,[v.strip() for v in row]))
                if r["SiteKey"]==site_key:
                    target=r
                    break
        after=file.stat()
        need((before.st_mtime_ns,before.st_ino,before.st_size)==
             (after.st_mtime_ns,after.st_ino,after.st_size),"CSV mudou. Refaça a coleta.")
        need(target is not None,"Alias não localizado neste perfil.")
        signals,details=triagem.partilha(target,None,None)
        result={"organizacao":self.alias,"site":site_key,"executado":False,
                "fonte":"csv_local_declarado","sinais":signals}
        if not signals:
            return {**result,"decisao":"manter_sem_ampliar"}
        if not details:
            return {**result,"decisao":"coletar_evidencia"}
        return {**result,"decisao":"revisao_humana","antes":details["configurado"],
                "proposto":details["limite"],
                "precondicoes":["Confirmar alvo, política e exceções","Reler por Identity",
                "Verificar grupos, canal, rótulo, links, parceiros e teto da organização"],
                "aceite":["Testar usuário autorizado","Testar acesso que deve ser negado"],
                "contingencia":"Interromper expansão e reavaliar links antes de restaurar o valor anterior."}

    def history(self,mode,save=False):
        self.verify()
        need(self.memory and mode in MODES,"Memória desativada ou modalidade inválida.")
        path=self.root/"memoria.sqlite3"
        need(not path.is_symlink(),"Arquivo de memória inválido.")
        if not save and not path.exists():
            return {"organizacao":self.alias,"modo":mode,"amostras":[]}
        report=self.audit(mode) if save else None
        if report:
            report={k:v for k,v in report.items() if k not in ("organizacao","fonte")}
        conn=(sqlite3.connect(path,timeout=4) if save else
              sqlite3.connect(path.as_uri()+"?mode=ro",uri=True,timeout=4))
        try:
            with conn:
                conn.execute("BEGIN IMMEDIATE" if save else "BEGIN")
                if save:
                    conn.execute("CREATE TABLE IF NOT EXISTS binding (k INTEGER PRIMARY KEY, v TEXT NOT NULL)")
                    conn.execute("INSERT OR IGNORE INTO binding VALUES (1, ?)",(self.binding,))
                    conn.execute("CREATE TABLE IF NOT EXISTS journal (seq INTEGER PRIMARY KEY, mode TEXT, utc TEXT, payload TEXT)")
                record=conn.execute("SELECT v FROM binding WHERE k=1").fetchone()
                need(record and record[0]==self.binding,"Memória de outro perfil. Isole a organização.")
                if save:
                    payload=json.dumps(report,sort_keys=True,ensure_ascii=True)
                    now=datetime.now(timezone.utc).isoformat(timespec="seconds")
                    conn.execute("INSERT INTO journal(mode,utc,payload) VALUES(?,?,?)",(mode,now,payload))
                    conn.execute("DELETE FROM journal WHERE mode=? AND seq NOT IN (SELECT seq FROM journal WHERE mode=? ORDER BY seq DESC LIMIT 90)",(mode,mode))
                rows=conn.execute("SELECT utc,payload FROM journal WHERE mode=? ORDER BY seq DESC LIMIT 2",(mode,)).fetchall()
        finally:
            conn.close()
        out={"organizacao":self.alias,"modo":mode,"gravado":save,
             "amostras":[{"coleta_utc":t,"dados":read_sample(mode,raw)} for t,raw in rows]}
        if len(rows)==2:
            a,b=[v["dados"] for v in out["amostras"]]
            if all(a.get(k)==b.get(k) for k in ("criterios","periodo_dias","registros")):
                out["delta_registros_com_sinal"]=a["com_sinal"]-b["com_sinal"]
                out["ressalva"]="Confirme que a população e as políticas são comparáveis."
            else:
                out["ressalva"]="Contagem, período ou critérios diferentes. Não comparar automaticamente."
        return out

    def graph(self,kind,site=None):
        self.verify()
        need(self.allow_graph and self.cfg["graph"],"Graph desativado ou sem configuração.")
        if __package__:
            from .graph_leitura import read_graph
        else:
            from graph_leitura import read_graph
        return read_graph(self.cfg,kind,site)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--perfil",type=Path)
    p.add_argument("--memoria",action="store_true")
    p.add_argument("--permitir-graph",action="store_true")
    sub=p.add_subparsers(dest="action",required=True)
    for action in ("demo","diagnostico","politica"):
        sub.add_parser(action)
    for action in ("auditar","registrar","historico"):
        sub.add_parser(action).add_argument("modo",choices=MODES)
    for action in ("plano","site"):
        sub.add_parser(action).add_argument("alias")
    a=p.parse_args()
    try:
        w=Workspace(a.perfil,a.memoria,a.permitir_graph)
        if a.action=="demo": result=demo()
        elif a.action=="diagnostico": result=inspect_install()
        elif a.action=="auditar": result=w.audit(a.modo)
        elif a.action=="plano": result=w.plan(a.alias)
        elif a.action in ("registrar","historico"): result=w.history(a.modo,a.action=="registrar")
        else: result=w.graph(a.action,getattr(a,"alias",None))
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except Problem as e:
        p.error(str(e))
    except Exception:
        p.error("Falha de leitura ou configuração. Confira perfil, dados, permissões e dependências.")


if __name__=="__main__":
    main()
