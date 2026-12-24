"""Tests for opening the plugin's panels on a QGIS without Pillow (#20)."""

import subprocess
import sys
from unittest.mock import MagicMock

import PyQt6.QtGui
import pytest

from qgis_leafmap import qgis_leafmap as plugin_module
from qgis_leafmap.dialogs import export_dock


def test_dialogs_import_without_pillow():
    """Only the export needs Pillow, so the other panels must still load."""
    code = (
        "import sys; sys.modules['PIL'] = None\n"
        "import tests.conftest\n"
        "from qgis_leafmap.dialogs.settings_dock import SettingsDockWidget\n"
        "from qgis_leafmap.dialogs import ExportDockWidget\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr


def test_export_says_that_pillow_is_missing(monkeypatch):
    """The export stops with a message before it reads the form."""
    message_box = MagicMock()
    monkeypatch.setattr(export_dock, "Image", None)
    monkeypatch.setattr(export_dock, "gdal", MagicMock())
    monkeypatch.setattr(export_dock, "QMessageBox", message_box)
    dock = MagicMock()

    export_dock.ExportDockWidget._export_layer(dock)

    assert "Pillow" in message_box.critical.call_args.args[2]
    dock._get_selected_layer.assert_not_called()


@pytest.mark.parametrize("text", ["Settings", "About Leafmap"])
def test_menu_actions_stay_in_the_plugin_menu(monkeypatch, text):
    """Qt on macOS moves actions with such names to the application menu.

    "Settings" then opens the plugin's panel in place of the QGIS settings.
    """
    created = MagicMock()
    monkeypatch.setattr(plugin_module, "QIcon", MagicMock())
    action_class = MagicMock(return_value=created)
    action_class.MenuRole = PyQt6.QtGui.QAction.MenuRole
    monkeypatch.setattr(plugin_module, "QAction", action_class)

    plugin_module.QgisLeafmap.add_action(MagicMock(), "icon.svg", text, MagicMock())

    created.setMenuRole.assert_called_once_with(PyQt6.QtGui.QAction.MenuRole.NoRole)
