"""06/12 : en plein écran Chrome, la barre des tâches (explorer.exe) passait pour l'appli devant."""
from motionzero.config import Config
from motionzero.core import Core
from motionzero.vscode import front_exe_of


def test_barre_des_taches_ignoree():
    assert front_exe_of("explorer.exe", "Shell_TrayWnd") == ""
    assert front_exe_of("explorer.exe", "Shell_SecondaryTrayWnd") == ""


def test_bureau_et_explorateur_comptent():
    assert front_exe_of("explorer.exe", "Progman") == "explorer.exe"
    assert front_exe_of("explorer.exe", "CabinetWClass") == "explorer.exe"


def test_autres_applis_inchangees():
    assert front_exe_of("chrome.exe", "Chrome_WidgetWin_1") == "chrome.exe"
    assert front_exe_of("", "") == ""
    assert front_exe_of(None, "Shell_TrayWnd") == ""


def test_mode_chrome_garde_si_barre_des_taches_devant():
    core = Core(Config())
    core.front_app("chrome.exe", 0.0)
    core.front_app(front_exe_of("explorer.exe", "Shell_TrayWnd"), 1.0)
    assert core.mode == "CHROME"
    assert core.front_exe == "chrome.exe"
