"""Plugin nativo do Hermes Agent. Ferramentas de leitura, um comando e duas skills."""
from __future__ import annotations

import json
from pathlib import Path
from .skills.governanca.scripts import spo_v2 as core

ROOT = Path(__file__).resolve().parent / "skills" / "governanca"
TOPICS = ("acesso", "automacao", "conectores", "continuidade", "hermes",
          "identidade", "operacoes", "protecao", "servicos", "sharepoint", "triagem")
DOCS = {"principal": "SKILL.md", **{name: f"references/{name}.md" for name in TOPICS},
        **{name: f"assets/{name}.md" for name in ("avaliacao", "incidente", "mudanca", "site")},
        "migracao": "assets/migracao.csv"}

MODE = {"type": "string", "enum": list(core.MODES), "description": "Tipo de CSV do perfil."}
SITE = {"type": "string", "pattern": "^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$",
        "description": "Alias pseudônimo autorizado, como S01. Não use endereço ou caminho."}
TOPIC = {"type": "string", "enum": list(DOCS), "description": "Guia ou modelo do pacote."}
SPECS = {
    "status": ("Verifica a instalação do SharePoint Enterprise e as opções locais. "
               "Não usa a rede. Confira o perfil antes de analisar dados.", {}),
    "demo": ("Analisa cinco sites fictícios sem conexão. Nunca trate a demonstração como auditoria do tenant.", {}),
    "guia": ("Lê orientações e modelos de SharePoint Online e Microsoft 365 em português. "
             "Comece por principal para orientação geral.", {"tema": TOPIC}),
    "auditar": ("Resume o CSV autorizado de compartilhamento, uso ou licenças. "
                "Separa desvios de pendências, sem enumerar sites.", {"modo": MODE}),
    "plano": ("Propõe revisão de restrição de um site pelo alias do CSV. Nunca aplica a mudança.", {"site": SITE}),
    "historico": ("Lê até duas coletas agregadas já registradas pelo operador. Não cria coleta.", {"modo": MODE}),
    "site": ("Consulta Microsoft Graph sob solicitação autorizada. Confere a identidade e datas de "
             "um alias permitido. Não verifica o acesso efetivo.", {"site": SITE}),
    "politica": ("Consulta no Graph os controles gerais de SharePoint aprovados no perfil. "
                 "Use somente sob solicitação autorizada. Não mede permissões individuais.", {}),
}
HELP = """SharePoint Enterprise v2
/spo2 status   ·   /spo2 demo   ·   /spo2 guia principal
Skills • sharepoint-enterprise:administracao e sharepoint-enterprise:governanca
Com perfil local
/spo2 auditar compartilhamento   ·   /spo2 auditar uso   ·   /spo2 auditar licencas
/spo2 plano S01
Opcionais
/spo2 historico compartilhamento   ·   /spo2 site S01   ·   /spo2 politica
Use apenas aliases. Nunca informe credenciais, URLs ou caminhos no chat."""


def _documents(topic):
    core.need(topic in DOCS, "Tema inválido.")
    file = ROOT / DOCS[topic]
    core.need(file.is_file() and not file.is_symlink() and file.resolve().is_relative_to(ROOT)
              and file.stat().st_size <= 50000, "Guia indisponível. Verifique o pacote instalado.")
    return {"fonte": "sharepoint-enterprise:governanca", "tema": topic,
            "texto": file.read_text(encoding="utf-8")}


def _validate(action, args):
    fields = SPECS[action][1]
    core.need(isinstance(args, dict) and set(args) == set(fields), "Parâmetros inválidos. Consulte /spo2 ajuda.")
    for key, rule in fields.items():
        value = args[key]
        core.need(isinstance(value, str) and len(value) <= 64, "Valor inválido.")
        if "enum" in rule:
            core.need(value in rule["enum"], "Opção inválida. Consulte /spo2 ajuda.")
        if key == "site":
            core.need(core.KEY.fullmatch(value), "Use somente o alias do site.")


class Service:
    """Mantém um único perfil por registro. Nunca seleciona diretórios por argumento do modelo."""
    def __init__(self, ctx):
        self.work = core.Workspace()
        self.issue = ""
        self.has_skill = callable(getattr(ctx, "register_skill", None))
        getter = getattr(ctx, "get_config", None)
        if not callable(getter):
            self.issue = "Esta versão não expõe get_config. Somente guias, status e demo."
            return
        try:
            folder = getter("perfil", default="")
            memory = getter("memoria", default=False)
            graph = getter("graph", default=False)
            core.need(type(folder) is str and type(memory) is bool and type(graph) is bool,
                      "Tipos inválidos nas configurações do plugin.")
            if folder:
                path = Path(folder)
                core.need(path.is_absolute() and path.is_dir() and not path.is_symlink(),
                          "Use um diretório absoluto protegido e sem link simbólico.")
                core.need(not path.resolve().is_relative_to(ROOT.parents[1]),
                          "Mantenha dados fora da pasta do plugin.")
            self.work = core.Workspace(folder or None, memory, graph)
        except core.Problem as exc:
            self.issue = str(exc)
        except Exception:
            self.issue = "Perfil inacessível ou inválido. Revise as configurações e reinicie."

    def status(self):
        w = self.work
        problem = self.issue
        if w.cfg:
            try:
                w.verify()
            except Exception:
                problem = "Perfil alterado ou indisponível. Confira e reinicie."
        active = bool(w.cfg and not problem)
        graph = (w.cfg.get("graph") or {}) if active and w.allow_graph else {}
        result = {**core.inspect_install(), "perfil": w.alias if active else None,
                  "skills_registradas": ["administracao", "governanca"] if self.has_skill else [], "memoria_leitura": active and w.memory,
                  "graph_sites_configurados": bool(graph.get("sites")),
                  "graph_politica_configurada": bool(graph.get("ler_politica")),
                  "ferramentas": len(SPECS)}
        if problem:
            result["aviso"] = problem
        return result

    def run(self, action, args):
        _validate(action, args)
        if action == "status":
            return self.status()
        if action == "demo":
            return core.demo()
        if action == "guia":
            return _documents(args["tema"])
        core.need(not self.issue, self.issue)
        w = self.work
        core.need(w.cfg is not None, "Sem perfil. Use /spo2 demo, status ou guia. O operador configura o perfil.")
        if action == "auditar":
            return w.audit(args["modo"])
        if action == "plano":
            return w.plan(args["site"])
        if action == "historico":
            return w.history(args["modo"], save=False)
        if action == "site":
            return w.graph("site", args["site"])
        if action == "politica":
            return w.graph("politica")
        raise core.Problem("Operação indisponível.")

    def handler(self, action):
        def execute(args: dict, **kwargs) -> str:
            try:
                return json.dumps(self.run(action, args), ensure_ascii=False, allow_nan=False)
            except core.Problem as exc:
                return json.dumps({"error": str(exc)}, ensure_ascii=False)
            except Exception:
                return json.dumps({"error": "Operação interrompida. Verifique o perfil, os arquivos e as dependências."},
                                  ensure_ascii=False)
        execute.__name__ = "spo2_" + action
        return execute

    def command(self, raw_args: str = "", **kwargs) -> str:
        if not isinstance(raw_args, str) or len(raw_args) > 120:
            return HELP
        parts = raw_args.split()
        if not parts:
            return HELP
        action = parts[0].lower()
        if action not in SPECS or len(parts) != 1 + len(SPECS[action][1]):
            return HELP
        params = dict(zip(SPECS[action][1], parts[1:]))
        out = json.loads(self.handler(action)(params))
        if "error" in out:
            return out["error"]
        if action == "demo":
            n = out["classificacao"]
            return (f"Demonstração fictícia • {out['registros']} sites\n"
                    f"{n['acima_do_limite']} acima do limite aprovado\n"
                    f"{n['evidencia_insuficiente']} com evidência insuficiente\n"
                    f"{out['sem_sinal_nos_testes']} dentro do limite\n"
                    "Nenhuma consulta à Microsoft ou alteração no tenant.")
        if action == "guia":
            return out["texto"]
        return json.dumps(out, ensure_ascii=False, indent=2)


def register(ctx):
    service = Service(ctx)
    if not service.has_skill:
        raise RuntimeError("Atualize o Hermes Agent para uma edição com suporte a register_skill.")
    for name in ("administracao", "governanca"):
        ctx.register_skill(name, ROOT.parent / name / "SKILL.md")
    for action, (description, fields) in SPECS.items():
        name = "spo2_" + action
        schema = {"name": name, "description": description, "parameters": {
            "type": "object", "properties": {k: dict(v) for k, v in fields.items()},
            "required": list(fields), "additionalProperties": False}}
        ctx.register_tool(name=name, toolset="sharepoint-enterprise", schema=schema,
                          handler=service.handler(action))
    ctx.register_command("spo2", handler=service.command,
                         description="SharePoint Enterprise v2. Experimente /spo2 demo ou /spo2 ajuda.")
