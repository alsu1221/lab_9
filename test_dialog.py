import os
import sys
import unittest
from unittest import mock

from PyQt5.QtCore import Qt
from PyQt5.QtTest import QSignalSpy, QTest
from PyQt5.QtWidgets import QApplication, QLineEdit, QListWidget, QPushButton

# форма главного окна берётся из проекта графического приложения
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "primelist_gui"))
from dialog import Dialog

app = QApplication.instance() or QApplication(sys.argv)


class GuiTestCase(unittest.TestCase):
    def setUp(self):
        self.dialog = Dialog()
        self.lineEditA = self.dialog.findChild(QLineEdit, "lineEditA")
        self.lineEditB = self.dialog.findChild(QLineEdit, "lineEditB")
        self.pushButton = self.dialog.findChild(QPushButton, "pushButton")
        self.listWidget = self.dialog.findChild(QListWidget, "listWidget")
        self.dialog.show()
        QTest.qWaitForWindowActive(self.dialog)

    def tearDown(self):
        self.dialog.close()


class TestForm(GuiTestCase):
    def test_form_is_visible(self):
        self.assertTrue(self.dialog.isVisible())
        self.assertIsNotNone(self.lineEditA)
        self.assertIsNotNone(self.lineEditB)
        self.assertIsNotNone(self.pushButton)
        self.assertIsNotNone(self.listWidget)


class TestComponents(GuiTestCase):
    def test_enter_value_a(self):
        QTest.mouseClick(self.lineEditA, Qt.LeftButton)
        QTest.keyClicks(self.lineEditA, "123")
        self.assertEqual(self.lineEditA.text(), "123")
        self.lineEditA.clear()

    def test_enter_value_b(self):
        QTest.mouseClick(self.lineEditB, Qt.LeftButton)
        QTest.keyClicks(self.lineEditB, "456")
        self.assertEqual(self.lineEditB.text(), "456")
        self.lineEditB.clear()

    def test_button_emits_clicked(self):
        # подменяем обработчик, чтобы нажатие не запускало вычисления
        with mock.patch.object(Dialog, "calculate"):
            dialog = Dialog()
            button = dialog.findChild(QPushButton, "pushButton")
            spy = QSignalSpy(button.clicked)
            QTest.mouseClick(button, Qt.LeftButton)
            self.assertEqual(len(spy), 1)
            dialog.close()

    def test_button_calls_handler(self):
        with mock.patch.object(Dialog, "calculate") as handler:
            dialog = Dialog()
            button = dialog.findChild(QPushButton, "pushButton")
            QTest.mouseClick(button, Qt.LeftButton)
            handler.assert_called_once()
            dialog.close()

    def test_tab_order(self):
        QTest.mouseClick(self.lineEditA, Qt.LeftButton)
        self.assertTrue(self.lineEditA.hasFocus())
        QTest.keyClick(self.dialog.focusWidget(), Qt.Key_Tab)
        self.assertTrue(self.lineEditB.hasFocus())
        QTest.keyClick(self.dialog.focusWidget(), Qt.Key_Tab)
        self.assertTrue(self.pushButton.hasFocus())
        QTest.keyClick(self.dialog.focusWidget(), Qt.Key_Tab)
        self.assertTrue(self.listWidget.hasFocus())
        QTest.keyClick(self.dialog.focusWidget(), Qt.Key_Tab)
        self.assertTrue(self.lineEditA.hasFocus())


if __name__ == "__main__":
    unittest.main()
