from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, RoundedRectangle
from kivy.clock import Clock
import requests

# Define colors
COLORS = {
    "card": [0.18, 0.18, 0.18, 1],
    "swing": [0.8, 0.4, 0.8, 1],
    "text": [1, 1, 1, 1],
    "title": [0.9, 0.9, 0.9, 1],
}

# Simple MockAPIService for Swing
class MockAPIService:
    API_BASE = "https://68947b91be3700414e135ca5.mockapi.io/tele"
    RESOURCE_ID = 1

    @classmethod
    def get_state(cls):
        try:
            r = requests.get(f"{cls.API_BASE}/{cls.RESOURCE_ID}", timeout=5)
            r.raise_for_status()
            return r.json()
        except:
            return {}

    @classmethod
    def update_state(cls, data):
        try:
            r = requests.put(f"{cls.API_BASE}/{cls.RESOURCE_ID}", json=data, timeout=5)
            r.raise_for_status()
        except:
            pass

# Swing control card
class SwingControl(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = 10
        self.spacing = 10

        # Card background
        with self.canvas.before:
            Color(rgba=COLORS["card"])
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[20])
        self.bind(pos=self.update_rect, size=self.update_rect)

        # Title
        self.title = Label(text="Swing Control", color=COLORS["title"], font_size=22, bold=True)
        self.add_widget(self.title)

        # Swing options
        self.swing_options = ["OFF", "Vertical", "Horizontal", "Auto"]
        self.swing_index = 0

        # Current swing label
        self.label_swing = Label(text=f"Swing: {self.swing_options[self.swing_index]}", color=COLORS["text"], font_size=20)
        self.add_widget(self.label_swing)

        # Button to cycle swing modes
        self.btn_swing = Button(
            text="Change Swing",
            background_color=COLORS["swing"],
            font_size=18,
            size_hint_y=None,
            height=50
        )
        self.btn_swing.bind(on_press=self.change_swing)
        self.add_widget(self.btn_swing)

        # Load initial state from API
        state = MockAPIService.get_state()
        if "swing" in state and state["swing"] in self.swing_options:
            self.swing_index = self.swing_options.index(state["swing"])
            self.label_swing.text = f"Swing: {state['swing']}"

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def change_swing(self, instance):
        self.swing_index = (self.swing_index + 1) % len(self.swing_options)
        swing_value = self.swing_options[self.swing_index]
        self.label_swing.text = f"Swing: {swing_value}"
        MockAPIService.update_state({"swing": swing_value})
        