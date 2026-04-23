import sys
import json
import os

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QListWidget, QLineEdit, QComboBox
)
from PySide6.QtCore import Qt

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

DATA_FILE = "data.json"


# 📊 CHART WIDGET
class PieChartCanvas(FigureCanvas):
    def __init__(self):
        self.fig = Figure(figsize=(4, 4))
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)

    def update_chart(self, transactions):
        self.ax.clear()

        data = {}
        for t in transactions:
            cat = t["category"]
            val = abs(t["amount"])
            data[cat] = data.get(cat, 0) + val

        if not data:
            self.ax.text(0.5, 0.5, "No data", ha="center", va="center")
        else:
            self.ax.pie(data.values(), labels=data.keys(), autopct="%1.1f%%")

        self.draw()


# 🏦 MAIN APP
class BudgetApp(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Fintech Dashboard")
        self.setGeometry(100, 100, 900, 550)

        self.transactions = []
        self.load_data()

        # MAIN LAYOUT
        main = QHBoxLayout()

        # ================= LEFT SIDEBAR =================
        sidebar = QVBoxLayout()

        title = QLabel("💳 Finance")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        sidebar.addWidget(title)

        self.input_amount = QLineEdit()
        self.input_amount.setPlaceholderText("Amount (+ / -)")
        sidebar.addWidget(self.input_amount)

        self.category = QComboBox()
        self.category.addItems(["Food", "Rent", "Transport", "Other"])
        sidebar.addWidget(self.category)

        add_btn = QPushButton("Add Transaction")
        add_btn.clicked.connect(self.add_transaction)
        sidebar.addWidget(add_btn)

        sidebar.addStretch()

        # ================= RIGHT DASHBOARD =================
        dashboard = QVBoxLayout()

        # 💰 BALANCE CARD
        self.balance_card = QLabel()
        self.balance_card.setAlignment(Qt.AlignCenter)
        self.balance_card.setFixedHeight(100)
        self.balance_card.setStyleSheet("""
            background-color: #1C1C1C;
            border-radius: 15px;
            font-size: 32px;
            font-weight: bold;
        """)
        dashboard.addWidget(self.balance_card)

        # CONTENT AREA
        content = QHBoxLayout()

        # 📜 TRANSACTION LIST
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            background-color: #141414;
            border-radius: 10px;
        """)
        content.addWidget(self.list_widget, 50)

        # 📊 CHART
        self.chart = PieChartCanvas()
        content.addWidget(self.chart, 50)

        dashboard.addLayout(content)

        main.addLayout(sidebar, 25)
        main.addLayout(dashboard, 75)

        self.setLayout(main)

        self.apply_styles()
        self.refresh_ui()

    # 🎨 STYLE (FINTECH LOOK)
    def apply_styles(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #0B0B0B;
                color: white;
                font-family: Arial;
            }

            QLineEdit, QComboBox {
                background-color: #1C1C1C;
                border: 1px solid #333;
                padding: 10px;
                border-radius: 8px;
            }

            QPushButton {
                background-color: #00D4A3;
                color: black;
                padding: 10px;
                border-radius: 8px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #00F5BC;
            }
        """)

    # ➕ ADD
    def add_transaction(self):
        try:
            amount = float(self.input_amount.text())
            cat = self.category.currentText()

            self.transactions.append({
                "amount": amount,
                "category": cat
            })

            self.save_data()
            self.input_amount.clear()
            self.refresh_ui()

        except:
            pass

    # 💰 BALANCE
    def get_balance(self):
        return sum(t["amount"] for t in self.transactions)

    # 🔄 UI UPDATE
    def refresh_ui(self):
        self.list_widget.clear()

        for t in reversed(self.transactions):
            amt = t["amount"]
            sign = "+" if amt >= 0 else ""
            self.list_widget.addItem(f"{t['category']}   {sign}{amt} €")

        balance = self.get_balance()

        color = "#00D4A3" if balance >= 0 else "#FF4C4C"
        self.balance_card.setText(f"Balance: € {balance}")
        self.balance_card.setStyleSheet(f"""
            background-color: #1C1C1C;
            border-radius: 15px;
            font-size: 32px;
            font-weight: bold;
            color: {color};
        """)

        self.chart.update_chart(self.transactions)

    # 💾 SAVE
    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.transactions, f)

    # 📂 LOAD
    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    self.transactions = json.load(f)
            except:
                self.transactions = []
        else:
            self.transactions = []


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BudgetApp()
    window.show()
    sys.exit(app.exec())