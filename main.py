import json
from pathlib import Path

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput


class ExpenseTrackerApp(App):
    def build(self):
        self.data_file = Path(self.user_data_dir) / "expenses.json"
        self.expenses = self.load_expenses()

        root = BoxLayout(orientation="vertical", padding=12, spacing=8)

        self.title_input = TextInput(
            hint_text="Description (e.g., Lunch, Boda)",
            multiline=False,
            size_hint_y=None,
            height=44,
        )
        root.add_widget(self.title_input)

        row = BoxLayout(size_hint_y=None, height=44, spacing=8)
        self.category_spinner = Spinner(
            text="Food",
            values=("Food", "Transport", "Bills", "Shopping", "Health", "General"),
        )
        self.amount_input = TextInput(
            hint_text="Amount",
            input_filter="float",
            multiline=False,
        )
        row.add_widget(self.category_spinner)
        row.add_widget(self.amount_input)
        root.add_widget(row)

        add_btn = Button(text="Add Expense", size_hint_y=None, height=46)
        add_btn.bind(on_press=self.add_expense)
        root.add_widget(add_btn)

        self.total_label = Label(
            text="Total Spent: 0.00",
            size_hint_y=None,
            height=36,
            bold=True,
        )
        root.add_widget(self.total_label)

        self.list_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=6)
        self.list_box.bind(minimum_height=self.list_box.setter("height"))

        scroll = ScrollView()
        scroll.add_widget(self.list_box)
        root.add_widget(scroll)

        self.refresh_ui()
        return root

    def load_expenses(self):
        if not self.data_file.exists():
            return []
        try:
            data = json.loads(self.data_file.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def save_expenses(self):
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        self.data_file.write_text(json.dumps(self.expenses, indent=2), encoding="utf-8")

    def add_expense(self, _instance):
        title = self.title_input.text.strip()
        category = self.category_spinner.text.strip() or "General"
        raw_amount = self.amount_input.text.strip()

        if not title or not raw_amount:
            return

        try:
            amount = float(raw_amount)
            if amount <= 0:
                return
        except ValueError:
            return

        self.expenses.append({"title": title, "category": category, "amount": amount})
        self.save_expenses()
        self.title_input.text = ""
        self.amount_input.text = ""
        self.refresh_ui()

    def delete_expense(self, index):
        if 0 <= index < len(self.expenses):
            self.expenses.pop(index)
            self.save_expenses()
            self.refresh_ui()

    def refresh_ui(self):
        self.list_box.clear_widgets()
        total = 0.0

        for idx, item in enumerate(self.expenses):
            amount = float(item.get("amount", 0.0))
            total += amount

            entry_row = BoxLayout(size_hint_y=None, height=40, spacing=6)
            entry_row.add_widget(
                Label(
                    text=f"{item.get('title', '')} [{item.get('category', 'General')}] - {amount:.2f}",
                    halign="left",
                    valign="middle",
                )
            )
            del_btn = Button(text="Delete", size_hint_x=None, width=80)
            del_btn.bind(on_press=lambda _btn, i=idx: self.delete_expense(i))
            entry_row.add_widget(del_btn)
            self.list_box.add_widget(entry_row)

        self.total_label.text = f"Total Spent: {total:.2f}"


if __name__ == "__main__":
    ExpenseTrackerApp().run()