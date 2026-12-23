"""Cliente opcional Microsoft Graph v1.0. Somente GET para dois recursos fixos."""
import http.client
import json
import time
from pathlib import Path
if __package__:
    from .spo_v2 import Problem, need, KEY
else:
    from spo_v2 import Problem, need, KEY

GRAPH_HOST="graph.microsoft.com"


def token_for(c):
    try:
        from azure.identity import CertificateCredential
    except ImportError:
        raise Problem("Instale o extra azure-identity no ambiente do conector.") from None
    cert=Path(c["graph"]["certificado"])
    need(cert.is_file() and not cert.is_symlink(),"Certificado de serviço indisponível.")
    try:
        with CertificateCredential(tenant_id=c["tenant_id"], client_id=c["graph"]["client_id"],
                                   certificate_path=str(cert),authority="login.microsoftonline.com",
                                   logging_enable=False) as credential:
            return credential.get_token("https://graph.microsoft.com/.default").token
    except Exception:
        raise Problem("Autenticação não concluída. Revise a identidade e o certificado no servidor.") from None


def request_json(path,token):
    for i in range(3):
        conn=http.client.HTTPSConnection(GRAPH_HOST,timeout=12)
        try:
            conn.request("GET",path,headers={"Accept":"application/json","Authorization":"Bearer "+token})
            res=conn.getresponse()
            if res.status==200:
                data=res.read(1048577)
                need(len(data)<=1048576,"Resposta acima de 1 MiB.")
                response=json.loads(data)
                need(isinstance(response,dict),"Esquema de resposta inesperado.")
                return response
            if res.status in (429,503) and i<2:
                value=res.getheader("Retry-After")
                if value is None:
                    delay=2**i
                elif value.isascii() and value.isdigit() and len(value)<5 and int(value)<=15:
                    delay=int(value)
                else:
                    raise Problem("Limitação de chamadas. Aguarde a janela do serviço antes de repetir.")
            else:
                raise Problem("Graph HTTP %d. Não amplie permissões automaticamente."%res.status)
        except Problem:
            raise
        except Exception:
            raise Problem("Falha de rede, TLS ou formato de resposta do Graph.") from None
        finally:
            conn.close()
        time.sleep(delay)


def read_graph(cfg,kind,alias=None):
    g=cfg["graph"]
    out={"organizacao":cfg["organizacao"],"fonte":"graph_v1.0","operacao":kind}
    if kind=="site":
        need(isinstance(alias,str) and KEY.fullmatch(alias) and alias in g["sites"],
             "Site fora da lista permitida.")
        rel=g["sites"][alias]
        path="/v1.0/sites/"+cfg["host"]+":"+rel+"?$select=id,webUrl,createdDateTime,lastModifiedDateTime"
        data=request_json(path,token_for(cfg))
        expected="https://"+cfg["host"]+rel
        need(isinstance(data.get("webUrl"),str) and data["webUrl"].lower().rstrip("/")==expected.lower()
             and isinstance(data.get("id"),str) and data["id"].split(",")[0].lower()==cfg["host"],
             "Resposta divergente do site esperado.")
        import datetime
        for key in ("createdDateTime","lastModifiedDateTime"):
            if data.get(key):
                try:
                    out[key]=datetime.datetime.fromisoformat(data[key].replace("Z","+00:00")).isoformat()
                except (ValueError,TypeError,AttributeError):
                    raise Problem("O Graph devolveu uma data inesperada.") from None
        return {**out,"site":alias,"identidade_do_site_conferida":True}
    need(kind=="politica" and g["ler_politica"],"Consulta organizacional não habilitada.")
    data=request_json("/v1.0/admin/sharepoint/settings",token_for(cfg))
    caps=("disabled","existingExternalUserSharingOnly","externalUserSharingOnly","externalUserAndGuestSharing")
    need(data.get("sharingCapability") in caps,"Política de compartilhamento desconhecida.")
    out["sharingCapability"]=data["sharingCapability"]
    for key in ("isSitesStorageLimitAutomatic","isSiteCreationEnabled","isResharingByExternalUsersEnabled"):
        if type(data.get(key)) is bool:
            out[key]=data[key]
    return out
