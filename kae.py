import sys
import os
import threading
from pynput import keyboard
from pynput.keyboard import Controller, Key
from PyQt6.QtWidgets import QApplication, QMainWindow, QSystemTrayIcon, QMenu, QStyle, QVBoxLayout, QHBoxLayout, QLabel , QLineEdit, QTextEdit, QPushButton, QWidget, QListWidget, QMessageBox
from PyQt6.QtGui import QAction, QIcon
from modules.manager import TriggerManager

ctrl = Controller()

def run_listener():
    tm_listener = TriggerManager()
    current_word = ""
    last_modified = (
        os.path.getmtime(tm_listener.trigger_file)
    )

    def sync_triggers():
        nonlocal last_modified
        if os.path.exists(tm_listener.trigger_file):
            current_mtime = os.path.getmtime(tm_listener.trigger_file)
            if current_mtime != last_modified:
                tm_listener.reload_trigs()
                last_modified = current_mtime

    def expand_text(trigger, expansion, end_key):
        for _ in range(len(trigger) + 1):
            ctrl.press(Key.backspace)
            ctrl.release(Key.backspace)
        ctrl.type(expansion)
        ctrl.press(end_key)
        ctrl.release(end_key)

    def on_press(key):
        nonlocal current_word
        try:
            if key in (Key.space, Key.enter):
                sync_triggers()
                if tm_listener.check_trig(current_word):
                    expansion = tm_listener.get_trig(current_word)
                    expand_text(current_word, expansion, key)
                current_word = ""
                
            elif key == Key.backspace:
                current_word = current_word[:-1]

            elif key in (
                Key.esc,
                Key.tab,
                Key.up,
                Key.down,
                Key.left,
                Key.right,
            ):
                current_word = ""

            elif hasattr(key, "char") and key.char is not None:
                current_word += key.char

        except Exception as exc:
            print(f"[Error] {exc}")

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()

class KaeGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.tm = TriggerManager()

        self.setWindowTitle("Kae Dashboard")
        self.resize(650, 400)
        self.setWindowIcon(QIcon("assets/filledLogo.png"))

        self.init_ui()
        self.apply_styles()
        self.init_tray()
        self.load_trigger_list()

        self.listener_thread = threading.Thread(target=run_listener)
        self.listener_thread.start()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        left_layout = QVBoxLayout()

        left_title = QLabel("Your Active Triggers:")
        left_title.setObjectName("sectionLabel")

        left_layout.addWidget(left_title)        
        self.list_widget = QListWidget()
        left_layout.addWidget(self.list_widget)

        self.delete_btn = QPushButton("Delete Selected Trigger")
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.clicked.connect(self.delete_trigger)
        left_layout.addWidget(self.delete_btn)
                          
        main_layout.addLayout(left_layout, 1)

        right_layout = QVBoxLayout()

        right_title = QLabel("Add New Triggers")
        right_title.setObjectName("sectionLabel")
        right_layout.addWidget(right_title)

        right_layout.addWidget(QLabel("Trigger Word:"))
        self.trigger_input = QLineEdit()
        self.trigger_input.setPlaceholderText("e.g. btw")
        right_layout.addWidget(self.trigger_input)

        right_layout.addWidget(QLabel("Expansion Text:"))
        self.expansion_input = QTextEdit()
        self.expansion_input.setPlaceholderText("e.g. by the way")
        right_layout.addWidget(self.expansion_input)


        self.add_btn = QPushButton("Save Trigger")
        self.add_btn.setObjectName("saveBtn")
        self.add_btn.clicked.connect(self.add_trigger)
        right_layout.addWidget(self.add_btn)

        right_layout.addStretch()
        main_layout.addLayout(right_layout, 1)

    def apply_styles(self):
        self.setStyleSheet("""
            @import url('https://fonts.googleapis.com/css2?family=Jost:ital,wght@0,100..900;1,100..900&family=Sora:wght@100..800&display=swap');
        
            QMainWindow, QWidget {
                background-color: #0d0d0d;
                color: #f2f2f2;
                font-family: "Sora", sans-serif;
                font-size: 13px;
            }

            QLabel#sectionLabel {
                color: #ffd80d;
                font-size: 14px;
                font-weight: bold;
            }

            QLineEdit, QTextEdit, QListWidget {
                background-color: #171717;
                color: #f2f2f2;
                border: 1px solid #2e2e2e;
                border-radius: 6px;
                padding: 8px;
            }

            QLineEdit:focus, QTextEdit:focus, QListWidget:focus {
                border: 1px solid #ffd80d;  
            }

            QListWidget {
                outline: none;
            }

            QListWidget::item {
                padding: 5px 8px;
                border-radius : 4px;
            }

            QListWidget::item:selected {
                background-color: #2b2508;
                color: #ffd90d;
                border: 1px solid #ffd80d;
                font-weight:bold;
            }

            QPushButton {
                border-radius: 6px;
                padding: 7px 12px;
                font-weight: bold;
            }

            QPushButton#saveBtn {
                background-color: #ffd80d;
                color: #0d0d0d;
                border: none;
            }

            QPushButton#saveBtn:hover {
                background-color: #ffe347;
            }
            
            QPushButton#deleteBtn {
                background-color: #1c1012;
                color: #ff5c5c;
                border: 1px solid #ff5c5c;
            }

            QPushButton#deleteBtn:hover {
                background-color: #ff5c5c;
                color: #0d0d0d;
            }

""")

    def init_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon("assets/filledLogo.png"))

        tray_menu = QMenu()

        show_action = QAction("Open Dashboard", self)
        show_action.triggered.connect(self.showNormal)
        tray_menu.addAction(show_action)

        quit_action = QAction("Quit App", self)
        quit_action.triggered.connect(QApplication.quit)
        tray_menu.addAction(quit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def load_trigger_list(self):
        self.list_widget.clear()
        self.tm.reload_trigs()
        for trig, expansion in self.tm.triggers.items():
            self.list_widget.addItem(f"{trig} -> {expansion}")

    def add_trigger(self):
        trigger = self.trigger_input.text().strip()
        expansion = self.expansion_input.toPlainText().strip()

        if not trigger or not expansion:
            QMessageBox.warning(self, "Warning", "Both trigger and expansion field must be filled!")
            return

        self.tm.add_trig(trigger, expansion)

        self.trigger_input.clear()
        self.expansion_input.clear()
        self.load_trigger_list()

        QMessageBox.information(self, "success", f"Trigger '{trigger}' added successfully!")

    def delete_trigger(self):
        selected_item = self.list_widget.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "Warning", "Please select a trigger from the list to delete.")
            return
        text = selected_item.text()
        trigger = text.split(" -> ")[0]

        confirm = QMessageBox.question(
            self, "Confirm Deletion",
            f"Are you sure you want to delete '{trigger}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:
            self.tm.remove_trig(trigger)
            self.load_trigger_list()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.tray_icon.showMessage(
            "Kae Dashboard",
            "Dashboard minimized to tray. App is still runnin!",
            QSystemTrayIcon.MessageIcon.Information,
            2000
        )

if __name__ == "__main__":
    app = QApplication(sys.argv)

    app.setQuitOnLastWindowClosed(False)

    window = KaeGUI()
    window.show()
    sys.exit(app.exec())