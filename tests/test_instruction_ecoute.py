"""Transcription approximative : « la pelle » -> « l'appel », synonymes de raccrocher (28/11)."""
from motionzero.instruction_base import SYSTEM, fix_mishearing


def test_la_pelle_devient_l_appel():
    assert fix_mishearing("raccrocher la pelle") == "raccrocher l'appel"
    assert fix_mishearing("mettre fin à la pelle") == "mettre fin à l'appel"
    assert fix_mishearing("Quitte la pèle") == "Quitte l'appel"


def test_phrase_sans_erreur_intacte():
    assert fix_mishearing("ouvre Discord") == "ouvre Discord"
    assert fix_mishearing("raccrocher l'appel") == "raccrocher l'appel"
    assert fix_mishearing("") == ""


def test_prompt_bon_sens_et_synonymes():
    assert "mettre fin à l'appel" in SYSTEM and "discord_raccroche" in SYSTEM
    assert "sens le plus probable" in SYSTEM


class _Fav:
    def names(self):
        return ["binge bang", "mes mails"]

    def get(self, name):
        return "https://example.com"


def _plan(phrase, outil, arg):
    from motionzero.instruction_base2 import check_plan_raw
    return check_plan_raw({"etapes": [{"outil": outil, "arg": arg}], "refus": ""}, None,
                          {"favoris": _Fav(), "phrase": phrase})


def test_favori_sans_rapport_refuse():
    """27/11 : « Déconnecte Wacondex de la pelle » -> « Ouvrir binge bang »."""
    import pytest
    from motionzero.instruction_base import PlanError
    with pytest.raises(PlanError, match="compris"):
        _plan("Déconnecte Wacondex de la pelle", "site", "binge bang")
    with pytest.raises(PlanError, match="compris"):
        _plan("Je crois que je l'appelle sur Discord", "discord_salon", "binge bang")


def test_favori_demande_accepte():
    assert _plan("ouvre binge bang", "site", "binge bang")
    assert _plan("va dans le salon bingebang", "discord_salon", "binge bang")
    assert _plan("ouvre youtube", "site", "youtube.com")     # pas un favori : non vérifié


def test_routine_contenant_un_salon_acceptee():
    """Le salon est dans la routine, pas dans la phrase : pas un refus."""
    from motionzero.instruction_base2 import check_plan_raw

    class _R:
        def get(self, name):
            return [{"outil": "discord_salon", "arg": "binge bang"}] if name == "soiree" else None

    plan, _ = check_plan_raw({"etapes": [{"outil": "routine", "arg": "soiree"}], "refus": ""}, None,
                             {"favoris": _Fav(), "routines": _R(), "phrase": "lance la routine soirée"})
    assert plan[0][0] == "discord_salon"
