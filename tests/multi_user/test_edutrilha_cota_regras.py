"""Núcleo da cota: regras puras, medição e configuração. Regra de ouro: na dúvida, livre."""

from __future__ import annotations

from datetime import datetime
import json
from zoneinfo import ZoneInfo

from deeptutor.edutrilha.cota import config as cfgmod
from deeptutor.edutrilha.cota.config import Config, interpretar
from deeptutor.edutrilha.cota.medicao import uu_da_chamada, uu_total
from deeptutor.edutrilha.cota.regras import (
    estado,
    fim_da_semana,
    inicio_da_semana,
    inicio_de_contagem_janela,
    inicio_de_contagem_semana,
)

TZ = ZoneInfo("America/Maceio")
PESOS = {"entrada": 1.0, "cache": 0.1, "saida": 4.0}


def _t(dia: int, hora: int = 12, minuto: int = 0) -> float:
    return datetime(2026, 12, dia, hora, minuto, tzinfo=TZ).timestamp()  # 10/12/2026 é quinta


def _cfg(**kw) -> Config:
    base = {"ativa": True, "perfis": {"padrao": {"janela_uu": 1000, "semana_uu": 5000}}}
    base.update(kw)
    return interpretar(base)


# --- medição ---------------------------------------------------------------
def test_uu_pesa_entrada_cache_e_saida():
    c = {"prompt_tokens": 1000, "cache_read_input_tokens": 600, "completion_tokens": 100}
    assert uu_da_chamada(c, PESOS) == 400 * 1 + 600 * 0.1 + 100 * 4


def test_chamada_sem_token_usa_estimativa_e_sem_nada_nao_conta():
    assert uu_da_chamada({}, PESOS, caracteres=4000) == 1000
    assert uu_da_chamada({"total_tokens": 50}, PESOS) == 50
    assert uu_da_chamada({}, PESOS) == 0  # medir a menos é melhor que barrar por engano


def test_lixo_no_registro_nao_quebra():
    assert uu_da_chamada({"prompt_tokens": "x", "completion_tokens": float("nan")}, PESOS) == 0
    assert uu_da_chamada({"prompt_tokens": 10, "cache_read_input_tokens": 99}, PESOS) == 1.0  # cache limitado


def test_soma_respeita_o_intervalo():
    regs = [(10.0, {"prompt_tokens": 100}), (20.0, {"prompt_tokens": 100}), (30.0, {"prompt_tokens": 100})]
    assert uu_total(regs, PESOS, a_partir_de=20.0) == 200
    assert uu_total(regs, PESOS, a_partir_de=10.0, ate=30.0) == 200


# --- configuração ----------------------------------------------------------
def test_sem_arquivo_ou_quebrado_a_cota_fica_ligada_com_o_padrao(tmp_path):
    assert carregar_(tmp_path / "nao-existe.json").ativa is True
    ruim = tmp_path / "cota.json"
    ruim.write_text("{quebrado", "utf-8")
    cfg = carregar_(ruim)
    assert cfg.ativa is True and cfg.perfis["padrao"]["janela_uu"] == 400_000.0


def carregar_(caminho):
    cfgmod._cache.clear()
    return cfgmod.carregar(caminho, agora=1.0)


def test_valores_invalidos_caem_no_padrao():
    cfg = interpretar({"ativa": True, "janela_horas": -3, "pesos": {"saida": "x"}, "perfis": {"padrao": {"janela_uu": "a"}}})
    assert cfg.janela_horas == 5.0 and cfg.pesos["saida"] == 4.0
    assert cfg.perfis["padrao"]["janela_uu"] == 400_000.0
    assert interpretar("lixo").ativa is True


def test_a_cota_nao_tem_interruptor():
    """Decisão de 13/12/2026: sempre ligada; o arquivo só ajusta números."""
    assert interpretar({"ativa": False}).ativa is True
    assert interpretar({"ativa": "false"}).ativa is True
    assert interpretar({}).ativa is True


def test_le_o_arquivo_e_guarda_30_segundos(tmp_path):
    p = tmp_path / "cota.json"
    p.write_text(json.dumps({"janela_horas": 2}), "utf-8")
    cfgmod._cache.clear()
    assert cfgmod.carregar(p, agora=100.0).janela_horas == 2.0
    p.write_text(json.dumps({"janela_horas": 3}), "utf-8")
    assert cfgmod.carregar(p, agora=110.0).janela_horas == 2.0  # ainda no cache
    assert cfgmod.carregar(p, agora=140.0).janela_horas == 3.0


# --- regras ----------------------------------------------------------------
def test_admin_e_livre_e_o_docente_barra_no_limite():
    assert not estado(_t(10), 9e9, 9e9, {}, Config(), "DOCENTE").livre
    assert estado(_t(10), 9e9, 9e9, {}, _cfg(), "DOCENTE", admin=True).livre


def test_semana_comeca_na_segunda_em_maceio():
    assert inicio_da_semana(_t(10), "America/Maceio") == _t(7, 0)  # quinta 10 → segunda 7
    assert inicio_da_semana(_t(7, 0, 0), "America/Maceio") == _t(7, 0)
    assert inicio_da_semana(_t(13, 0, 0) - 1, "America/Maceio") == _t(7, 0)  # domingo 23:59:59
    assert fim_da_semana(_t(10), "America/Maceio") == _t(14, 0)


def test_sem_janela_a_proxima_mensagem_abre_e_nao_ha_bloqueio():
    e = estado(_t(10), 5000, 0, {}, _cfg(), "DOCENTE")
    assert not e.janela_aberta and not e.bloqueado and e.janela_pct == 0


def test_janela_vence_depois_das_horas():
    conta = {"janela_inicio": _t(10, 8)}
    assert estado(_t(10, 12), 500, 500, conta, _cfg(), "DOCENTE").janela_aberta
    e = estado(_t(10, 13, 1), 999999, 500, conta, _cfg(), "DOCENTE")  # passou de 5h: uso antigo não vale
    assert not e.janela_aberta and not e.bloqueado


def test_bloqueio_pela_janela_com_hora_de_renovacao():
    conta = {"janela_inicio": _t(10, 10)}
    e = estado(_t(10, 12), 1000, 1000, conta, _cfg(), "DOCENTE")
    assert e.bloqueado and e.motivo == "janela" and e.renova_em == _t(10, 15)


def test_bloqueio_pela_semana_e_dois_limites_volta_so_no_ultimo():
    conta = {"janela_inicio": _t(10, 10)}
    so_semana = estado(_t(10, 12), 10, 5000, conta, _cfg(), "DOCENTE")
    assert so_semana.bloqueado and so_semana.motivo == "semana" and so_semana.renova_em == _t(14, 0)
    ambos = estado(_t(10, 12), 1000, 5000, conta, _cfg(), "DOCENTE")
    assert ambos.motivo == "semana" and ambos.renova_em == _t(14, 0)  # o que libera mais tarde


def test_extra_com_prazo_amplia_e_depois_some():
    conta = {"janela_inicio": _t(10, 10), "extra": {"ate": _t(10, 20), "janela_uu": 500, "semana_uu": 0}}
    assert not estado(_t(10, 12), 1200, 1200, conta, _cfg(), "DOCENTE").bloqueado
    assert estado(_t(10, 21), 1200, 1200, {**conta, "janela_inicio": _t(10, 17)}, _cfg(), "DOCENTE").bloqueado


def test_zerar_so_conta_depois_da_marca():
    conta = {"janela_inicio": _t(10, 10), "zerado_janela_em": _t(10, 11), "zerado_semana_em": _t(10, 11)}
    cfg = _cfg()
    assert inicio_de_contagem_janela(conta, _t(10, 12), cfg) == _t(10, 11)
    assert inicio_de_contagem_semana(conta, _t(10, 12), cfg) == _t(10, 11)
    assert inicio_de_contagem_janela({}, _t(10, 12), cfg) is None
    assert inicio_de_contagem_semana({}, _t(10, 12), cfg) == _t(7, 0)


def test_aviso_em_80_por_cento_e_perguntas_estimadas():
    conta = {"janela_inicio": _t(10, 10)}
    e = estado(_t(10, 12), 800, 0, conta, _cfg(media_inicial_uu=100), "DOCENTE")
    assert e.aviso and not e.bloqueado and e.perguntas_janela == 2
    assert not estado(_t(10, 12), 100, 0, conta, _cfg(), "DOCENTE").aviso


def test_estado_corrompido_nao_derruba():
    e = estado(_t(10), 0, 0, {"janela_inicio": "x", "extra": {"ate": "y"}}, _cfg(), "DOCENTE")
    assert not e.bloqueado


# --- estado por conta ------------------------------------------------------
def test_estado_ausente_ou_quebrado_vira_vazio(tmp_path):
    from deeptutor.edutrilha.cota import estado as est

    assert est.ler("u1", raiz=tmp_path) == {"versao": 1}
    (tmp_path / "edutrilha").mkdir()
    (tmp_path / "edutrilha" / "cota.json").write_text("{quebrado", "utf-8")
    assert est.ler("u1", raiz=tmp_path) == {"versao": 1}


def test_zerar_grava_so_a_marca_e_nao_apaga_o_registro_de_uso(tmp_path):
    from deeptutor.edutrilha.cota import estado as est

    registro = tmp_path / "usage.sqlite3"
    registro.write_bytes(b"registro-de-uso")
    est.abrir_janela("u1", 100.0, raiz=tmp_path)
    novo = est.zerar("u1", "janela", 150.0, "admin", raiz=tmp_path)
    assert novo["janela_inicio"] == 100.0 and novo["zerado_janela_em"] == 150.0
    assert "zerado_semana_em" not in novo
    assert est.zerar("u1", "ambas", 160.0, "admin", raiz=tmp_path)["zerado_semana_em"] == 160.0
    assert registro.read_bytes() == b"registro-de-uso"  # intacto


def test_gravar_com_disco_quebrado_nao_levanta(tmp_path):
    from deeptutor.edutrilha.cota import estado as est

    arquivo = tmp_path / "ocupado"
    arquivo.write_text("x")
    assert est.gravar("u1", {"janela_inicio": 1.0}, raiz=arquivo) is False  # raiz é arquivo
    import pytest

    with pytest.raises(ValueError):
        est.zerar("u1", "tudo", 1.0, "admin", raiz=tmp_path)


def test_o_cota_json_de_exemplo_da_spec_e_valido_e_largo():
    """O arquivo que vai para o volume na semana de medição: liga a cota com limites largos (~80 perguntas por janela)."""
    from pathlib import Path

    bruto = json.loads(Path("specs/20261210-1130-cota-de-uso/cota.exemplo.json").read_text("utf-8"))
    cfg = interpretar(bruto)
    assert cfg.ativa is True and cfg.janela_horas == 5
    perfil = cfg.perfil_da_funcao("DOCENTE")
    assert perfil == {"janela_uu": 1_000_000.0, "semana_uu": 8_000_000.0}
    assert perfil["janela_uu"] / cfg.media_inicial_uu > 50  # largo: ninguém esbarra na semana de medição


def test_a_configuracao_vem_da_pasta_do_sistema_e_nao_da_do_professor(tmp_path, monkeypatch):
    """Bug de 10/12/2026: o professor lia a própria pasta de configurações e nunca achava o cota.json do admin."""
    from deeptutor.multi_user import paths

    admin = tmp_path / "admin"
    (admin / "settings").mkdir(parents=True)
    (admin / "settings" / "cota.json").write_text(json.dumps({"ativa": True}), "utf-8")

    class _Servico:
        def get_settings_dir(self):
            return admin / "settings"

    monkeypatch.setattr(paths, "get_admin_path_service", lambda: _Servico())
    monkeypatch.setattr(
        "deeptutor.services.path_service.get_path_service",
        lambda: (_ for _ in ()).throw(AssertionError("não pode usar a pasta do usuário")),
    )
    cfgmod._cache.clear()
    assert cfgmod.carregar().ativa is True


# --- spec 20261224-1643-custo-por-pergunta: cota do gestor (2× o professor) e conversa longa ---


def test_gestor_sem_cota_json_tem_o_dobro_do_professor():
    cfg = interpretar({})
    assert cfg.perfil_da_funcao("DOCENTE") == {"janela_uu": 400_000.0, "semana_uu": 3_000_000.0}
    for funcao in ("GESTOR_REDE", "GESTOR_ESCOLAR"):
        assert cfg.perfil_da_funcao(funcao) == {"janela_uu": 800_000.0, "semana_uu": 6_000_000.0}
    assert interpretar(None).perfil_da_funcao("GESTOR_REDE")["janela_uu"] == 800_000.0  # arquivo quebrado


def test_cota_json_ajusta_o_gestor_mas_nunca_abaixo_do_professor():
    cfg = interpretar({"perfis": {"gestor": {"janela_uu": 1_000_000, "semana_uu": 100}}})
    assert cfg.perfil_da_funcao("GESTOR_REDE") == {"janela_uu": 1_000_000.0, "semana_uu": 3_000_000.0}
    # professor maior que o gestor no arquivo: o gestor acompanha o professor
    cfg = interpretar({"perfis": {"padrao": {"janela_uu": 900_000, "semana_uu": 9_000_000}}})
    assert cfg.perfil_da_funcao("GESTOR_REDE") == {"janela_uu": 900_000.0, "semana_uu": 9_000_000.0}


def test_cota_json_mantem_o_de_para_do_gestor_ao_acrescentar_outro():
    cfg = interpretar({"perfil_por_funcao": {"DOCENTE": "padrao"}})
    assert cfg.perfil_da_funcao("GESTOR_REDE")["janela_uu"] == 800_000.0


def test_limite_de_conversa_longa_padrao_e_ajustavel():
    assert interpretar({}).conversa_longa_tokens == 20_000.0
    assert interpretar({"conversa_longa_tokens": 30000}).conversa_longa_tokens == 30_000.0
    assert interpretar({"conversa_longa_tokens": "x"}).conversa_longa_tokens == 20_000.0
