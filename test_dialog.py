import os
import sys
import unittest

from PyQt5.QtCore import Qt
from PyQt5.QtTest import QTest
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


if __name__ == "__main__":
    unittest.main()
