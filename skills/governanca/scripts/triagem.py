"""Triagem local de exportações administrativas. Python 3.9+, sem rede ou dependências."""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

USO = ("Site Id", "Report Refresh Date", "Report Period", "Is Deleted",
       "Last Activity Date", "Storage Used (Byte)", "Storage Allocated (Byte)")
SKU = ("SkuId", "AppliesTo", "CapabilityStatus", "Enabled", "ConsumedUnits")
NIVEIS = ("Disabled", "ExistingExternalUserSharingOnly",
          "ExternalUserSharingOnly", "ExternalUserAndGuestSharing")
SPO = ("SiteKey", "Coleta", "SharingCapability", "LimiteAprovado")


def numero(valor):
    return int(valor) if re.fullmatch(r"[0-9]{1,20}", valor) else None


def data(valor):
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", valor):
        try:
            return date.fromisoformat(valor)
        except ValueError:
            pass
    return None


def uso(r, opt, meta):
    flags, dados = [], {}
    base = data(r["Report Refresh Date"])
    periodo = r["Report Period"].upper()
    if periodo.startswith("D"):
        periodo = periodo[1:]
    if not base or periodo not in ("7", "30", "90", "180"):
        raise ValueError("Data de atualização ou período inválido.")
    if meta and (meta["base"] != base.isoformat() or meta["periodo_dias"] != int(periodo)):
        raise ValueError("Datas ou períodos misturados. Separe as exportações.")
    meta.update(base=base.isoformat(), periodo_dias=int(periodo))
    excluido = r["Is Deleted"].casefold()
    if excluido in ("true", "1"):
        return ["excluido_fora_da_analise"], dados
    if excluido not in ("false", "0"):
        return ["estado_de_exclusao_desconhecido"], dados
    atividade = data(r["Last Activity Date"])
    if not r["Last Activity Date"]:
        flags.append("atividade_sem_data")
    elif not atividade or atividade > base:
        flags.append("atividade_data_invalida")
    else:
        dias = (base - atividade).days
        if dias >= opt.dias:
            flags.append("revisar_atividade")
            dados["dias_desde_atividade"] = dias
    usado, alocado = numero(r["Storage Used (Byte)"]), numero(r["Storage Allocated (Byte)"])
    if usado is None:
        flags.append("uso_indeterminado")
    if opt.cota_manual:
        if not alocado:
            flags.append("cota_indeterminada")
        elif usado is not None and usado * 100 >= alocado * opt.percentual:
            flags.append("revisar_cota")
            dados["percentual_usado"] = round(100 * usado / alocado, 2)
    return flags, dados


def licencas(r, opt, meta):
    alvo = r["AppliesTo"].casefold()
    if alvo == "company":
        return ["sku_organizacional_fora_da_analise"], {}
    if alvo != "user":
        return ["alvo_sku_indeterminado"], {}
    if r["CapabilityStatus"].casefold() != "enabled":
        return ["verificar_estado_sku"], {}
    qtd, usadas = numero(r["Enabled"]), numero(r["ConsumedUnits"])
    if qtd is None or usadas is None or qtd == 0:
        return ["unidades_a_conferir"], {}
    saldo = qtd - usadas
    if saldo <= opt.reserva:
        return ["revisar_saldo" if saldo >= 0 else "saldo_negativo"], {"saldo_indicativo": saldo}
    return [], {}


def partilha(r, opt, meta):
    if r["Coleta"] != "Identity":
        return ["recoletar_por_identidade"], {}
    atual, limite = r["SharingCapability"], r["LimiteAprovado"]
    if atual not in NIVEIS:
        return ["capacidade_desconhecida"], {}
    if limite not in NIVEIS:
        return ["limite_ausente_ou_desconhecido"], {}
    if NIVEIS.index(atual) > NIVEIS.index(limite):
        return ["configuracao_acima_do_limite"], {"configurado": atual, "limite": limite}
    return [], {}


def analisar(opt):
    chaves, avaliar = {"uso": (USO, uso), "licencas": (SKU, licencas),
                       "compartilhamento": (SPO, partilha)}[opt.modo]
    vistos, contagens, exemplos, meta = set(), Counter(), [], {}
    sinalizados = 0
    with opt.arquivo.open("r", encoding="utf-8-sig", newline="") as f:
        leitor = csv.reader(f, delimiter=opt.separador, strict=True)
        cab = [x.strip() for x in next(leitor, [])]
        if len(cab) != len(set(cab)) or "" in cab:
            raise ValueError("Cabeçalho vazio ou duplicado.")
        faltam = [x for x in chaves if x not in cab]
        if faltam:
            raise ValueError("Verifique o separador e as colunas obrigatórias " + ", ".join(faltam))
        pos = {x: cab.index(x) for x in chaves}
        for i, linha in enumerate(leitor, 1):
            if len(linha) != len(cab):
                raise ValueError(f"Quantidade de campos incorreta no registro {i}.")
            r = {x: linha[j].strip() for x, j in pos.items()}
            chave = r[chaves[0]].casefold()
            if not chave or chave in vistos:
                raise ValueError(f"Identificador ausente ou repetido no registro {i}.")
            vistos.add(chave)
            flags, dados = avaliar(r, opt, meta)
            if flags:
                sinalizados += 1
                contagens.update(flags)
                if len(exemplos) < opt.amostra:
                    exemplos.append(dict(registro=i, sinais=flags, **dados))
    if not vistos:
        raise ValueError("Arquivo sem registros.")
    return dict(modo=opt.modo, parametros={k: v for k, v in vars(opt).items()
                                         if k not in ("arquivo", "modo", "separador")},
                **meta, registros=len(vistos), com_sinal=sinalizados,
                sem_sinal_nos_testes=len(vistos) - sinalizados,
                contagens=dict(contagens), amostra=exemplos,
                amostra_truncada=sinalizados > len(exemplos))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="modo", required=True)
    for modo in ("uso", "licencas", "compartilhamento"):
        cmd = sub.add_parser(modo)
        cmd.add_argument("arquivo", type=Path)
        cmd.add_argument("--separador", default=",", choices=(",", ";"))
        cmd.add_argument("--amostra", type=int, default=20, help="máximo de registros sinalizados na saída")
        if modo == "uso":
            cmd.add_argument("--dias", type=int, required=True, help="limiar local para revisar a última atividade")
            cmd.add_argument("--cota-manual", action="store_true", help="avaliar uso contra cota fixa confirmada")
            cmd.add_argument("--percentual", type=int, help="limiar percentual de uso da cota manual")
        elif modo == "licencas":
            cmd.add_argument("--reserva", type=int, required=True, help="saldo mínimo a sinalizar, inclusive")
    opt = p.parse_args()
    if opt.amostra < 0:
        p.error("A amostra não pode ser negativa.")
    if opt.modo == "uso":
        if opt.dias < 1 or opt.cota_manual != (opt.percentual is not None):
            p.error("Use dias positivos e forneça --cota-manual e --percentual juntos.")
        if opt.cota_manual and not 1 <= opt.percentual <= 100:
            p.error("Use percentual entre 1 e 100.")
    if opt.modo == "licencas" and opt.reserva < 0:
        p.error("Use uma reserva não negativa.")
    try:
        resultado = analisar(opt)
    except (OSError, UnicodeError, csv.Error):
        p.error("Falha de leitura. Confira acesso, UTF-8 e formato CSV.")
    except ValueError as erro:
        p.error(str(erro))
    print(json.dumps(resultado, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
