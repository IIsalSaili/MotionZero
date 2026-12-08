"""Alerte bruit : seuil, horaires, réglage, et les cas où rien ne doit s'afficher."""
from types import SimpleNamespace

import pytest

from motionzero import app_ecoute, bruit, reglages
from motionzero.parametres import Param

FORT, CALME = 1000.0, 100.0          # niveaux 60 et 40


def test_horaires():
    assert all(bruit.night(h) for h in (20, 23, 0, 7))
    assert not any(bruit.night(h) for h in (8, 12, 19))


def test_calme_et_silence_total_jamais():
    assert not any(bruit.too_loud(r) for r in (0.0, CALME, 315.0))


def test_pic_bref_signale():
    assert bruit.too_loud(317.0) and bruit.too_loud(FORT)     # un seul morceau suffit


def _engine(listener, on=True):
    shown = []
    d = SimpleNamespace(listener=listener, noise=on, noise_requests=None,
                        bridge=SimpleNamespace(noise_alert=SimpleNamespace(emit=lambda: shown.append(1))))
    e = app_ecoute.EcouteMixin()
    e.d = d
    return e, shown


@pytest.mark.parametrize("hour,on,noise_t,expected", [
    (21, True, 99.9, 1), (12, True, 99.9, 0), (21, False, 99.9, 0), (21, True, 50.0, 0)])
def test_boucle(monkeypatch, hour, on, noise_t, expected):
    monkeypatch.setattr(app_ecoute, "_hour", lambda: hour)
    e, shown = _engine(SimpleNamespace(noise_t=noise_t), on)
    e._noise(100.0)
    assert len(shown) == expected


def test_boucle_sans_micro():
    e, shown = _engine(None)
    e._noise(100.0)
    assert shown == []


def test_case_decochee_puis_recochee(monkeypatch, tmp_path):
    import queue
    f = Param("bruit", str(tmp_path / "p.json"))
    monkeypatch.setattr(reglages, "BRUIT_FILE", f)
    states = []
    e, _ = _engine(None)
    e.d.noise_requests = queue.Queue()
    e.d.bridge.noise = SimpleNamespace(emit=states.append)
    for _ in range(2):
        e.d.noise_requests.put(1)
        e._noise(0.0)
    assert states == [False, True] and reglages.read_flag(f, True)


def test_logo_apparait_puis_disparait():
    from motionzero.ui import QApplication
    from motionzero.ui_bruit import SHOW_TICKS, NoiseAlert
    QApplication.instance() or QApplication([])
    w = NoiseAlert()
    w.flash()
    assert w.isVisible()
    w.grab()
    for _ in range(SHOW_TICKS):
        w.step()
    assert not w.isVisible() and not w.timer.isActive()
