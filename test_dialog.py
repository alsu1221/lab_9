import os
import sys
import unittest
from unittest import mock

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtTest import QSignalSpy, QTest
from PyQt5.QtWidgets import (
    QApplication,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPushButton,
)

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


class TestIntegration(GuiTestCase):
    def list_items(self):
        return [self.listWidget.item(i).text() for i in range(self.listWidget.count())]

    def test_new_result_replaces_previous(self):
        self.lineEditA.setText("10")
        self.lineEditB.setText("20")
        self.pushButton.click()
        self.assertEqual(self.listWidget.count(), 4)
        self.pushButton.click()
        self.assertEqual(self.listWidget.count(), 4)

    def test_full_interaction_cycle(self):
        QTest.mouseClick(self.lineEditA, Qt.LeftButton)
        QTest.keyClicks(self.dialog.focusWidget(), "10")
        QTest.keyClick(self.dialog.focusWidget(), Qt.Key_Tab)
        QTest.keyClicks(self.dialog.focusWidget(), "20")
        QTest.mouseClick(self.pushButton, Qt.LeftButton)
        self.assertEqual(self.list_items(), ["11", "13", "17", "19"])


class TestErrorMessages(GuiTestCase):
    def setUp(self):
        super().setUp()
        self.seen_message = False
        self.message_text = ""

    def close_messagebox(self):
        box = QApplication.activeModalWidget()
        if isinstance(box, QMessageBox):
            self.seen_message = True
            self.message_text = box.text()
            box.close()

    def click_and_get_message(self, a, b):
        self.lineEditA.setText(a)
        self.lineEditB.setText(b)
        self.seen_message = False
        # через 100 мс закрываем окно с сообщением и запоминаем его текст
        QTimer.singleShot(100, self.close_messagebox)
        self.pushButton.click()
        if not self.seen_message:
            self.fail("no messagebox")
        return self.message_text

    def test_a_is_empty(self):
        self.assertEqual(self.click_and_get_message("", "20"), "A должно быть числом")

    def test_a_is_not_number(self):
        self.assertEqual(
            self.click_and_get_message("abc", "20"), "A должно быть числом"
        )

    def test_b_is_empty(self):
        self.assertEqual(self.click_and_get_message("10", ""), "B должно быть числом")

    def test_b_is_not_number(self):
        self.assertEqual(self.click_and_get_message("10", "x"), "B должно быть числом")

    def test_a_is_zero(self):
        self.assertEqual(
            self.click_and_get_message("0", "20"), "A must be a natural number"
        )

    def test_a_is_negative(self):
        self.assertEqual(
            self.click_and_get_message("-5", "20"), "A must be a natural number"
        )

    def test_b_is_zero(self):
        self.assertEqual(
            self.click_and_get_message("10", "0"), "B must be a natural number"
        )

    def test_b_less_than_a(self):
        self.assertEqual(
            self.click_and_get_message("20", "10"), "B must not be less than A"
        )

    def test_no_error_message_for_valid_values(self):
        self.lineEditA.setText("10")
        self.lineEditB.setText("20")
        self.seen_message = False
        QTimer.singleShot(100, self.close_messagebox)
        self.pushButton.click()
        QTest.qWait(200)
        self.assertFalse(self.seen_message)


if __name__ == "__main__":
    unittest.main()
