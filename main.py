from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.clock import Clock
from datetime import datetime, timedelta
import requests

Window.size = (400, 800)  # taller for swing

# 🎨 Colors
COLORS = {
    "background": [0.1, 0.1, 0.1, 1],
    "card": [0.18, 0.18, 0.18, 1],
    "on": [0.0, 0.7, 0.0, 1],
    "off": [0.9, 0.0, 0.0, 1],
    "temperature": [0.1, 0.5, 0.9, 1],
    "timer": [1.0, 0.65, 0.0, 1],
    "fan": [0.9, 0.6, 0.2, 1],
    "mode": [0.4, 0.8, 0.9, 1],
    "swing": [0.8, 0.4, 0.8, 1],
    "text": [1, 1, 1, 1],
    "title": [0.9, 0.9, 0.9, 1],
}

# 🌍 MockAPI Service
class MockAPIService:
    API_BASE = "https://68947b91be3700414e135ca5.mockapi.io/tele"
    RESOURCE_ID = 1

    @classmethod
    def ensure_resource(cls):
        try:
            r = requests.get(f"{cls.API_BASE}/{cls.RESOURCE_ID}", timeout=5)
            if r.status_code == 404:
                r = requests.post(cls.API_BASE, json={
                    "id": cls.RESOURCE_ID, 
                    "power":"OFF", 
                    "temperature":24,
                    "fan":"Low",
                    "mode":"Cool",
                    "swing":"OFF"
                })
                print("✅ Created new resource:", r.json())
        except Exception as e:
            print("⚠️ Error ensuring resource:", e)

    @classmethod
    def update_state(cls, data):
        cls.ensure_resource()
        try:
            r = requests.put(f"{cls.API_BASE}/{cls.RESOURCE_ID}", json=data, timeout=5)
            r.raise_for_status()
            print("✅ API updated:", r.json())
        except Exception as e:
            print("⚠️ API update failed:", e)

    @classmethod
    def get_state(cls):
        try:
            r = requests.get(f"{cls.API_BASE}/{cls.RESOURCE_ID}", timeout=5)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            print("⚠️ API fetch failed:", e)
        return {}

# 🔲 Card layout
class Card(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = 20
        self.spacing = 12
        with self.canvas.before:
            Color(rgba=COLORS["card"])
            self.rect = RoundedRectangle(radius=[20], pos=self.pos, size=self.size)
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

# 🟢 Power Control with Fan, Mode & Swing
class OnOffControl(Card):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # --- Power ---
        self.status = Label(text="AC is OFF", color=COLORS["text"], font_size=26, bold=True)
        self.add_widget(self.status)
        self.btn = Button(
            text="⏻ Turn ON",
            background_color=COLORS["on"],
            font_size=20,
            size_hint_y=None,
            height=60,
            border=(20, 20, 20, 20)
        )
        self.btn.bind(on_press=self.toggle_power)
        self.add_widget(self.btn)

        # --- Fan ---
        self.fan_options = ["Low","Medium","High"]
        self.fan_index = 0
        self.label_fan = Label(text=f"Fan: {self.fan_options[self.fan_index]}", color=COLORS["text"], font_size=20)
        self.add_widget(self.label_fan)
        self.btn_fan = Button(
            text="Change Fan",
            background_color=COLORS["fan"],
            font_size=18,
            size_hint_y=None,
            height=50
        )
        self.btn_fan.bind(on_press=self.change_fan)
        self.add_widget(self.btn_fan)

        # --- Mode ---
        self.mode_options = ["Cool","Heat","Fan","Dry"]
        self.mode_index = 0
        self.label_mode = Label(text=f"Mode: {self.mode_options[self.mode_index]}", color=COLORS["text"], font_size=20)
        self.add_widget(self.label_mode)
        self.btn_mode = Button(
            text="Change Mode",
            background_color=COLORS["mode"],
            font_size=18,
            size_hint_y=None,
            height=50
        )
        self.btn_mode.bind(on_press=self.change_mode)
        self.add_widget(self.btn_mode)

        # --- Swing ---
        self.swing_options = [
            "OFF","Auto","Vertical","Horizontal","4-Way",
            "Fixed 30°","Fixed 45°","Fixed 60°"
        ]
        self.swing_index = 0
        self.label_swing = Label(
            text=f"Swing: {self.swing_options[self.swing_index]}",
            color=COLORS["text"], font_size=20
        )
        self.add_widget(self.label_swing)
        self.btn_swing = Button(
            text="Change Swing",
            background_color=COLORS["swing"],
            font_size=18,
            size_hint_y=None,
            height=50
        )
        self.btn_swing.bind(on_press=self.toggle_swing)
        self.add_widget(self.btn_swing)

        # --- Initialize state from API ---
        state = MockAPIService.get_state()
        if state.get("power") == "ON":
            self.status.text = "AC is ON"
            self.btn.text = "⏻ Turn OFF"
            self.btn.background_color = COLORS["off"]
        if "fan" in state and state["fan"] in self.fan_options:
            self.fan_index = self.fan_options.index(state["fan"])
            self.label_fan.text = f"Fan: {state['fan']}"
        if "mode" in state and state["mode"] in self.mode_options:
            self.mode_index = self.mode_options.index(state["mode"])
            self.label_mode.text = f"Mode: {state['mode']}"
        if "swing" in state and state["swing"] in self.swing_options:
            self.swing_index = self.swing_options.index(state["swing"])
            self.label_swing.text = f"Swing: {state['swing']}"

    def toggle_power(self, instance=None):
        if "ON" in self.btn.text:
            self.btn.text = "⏻ Turn OFF"
            self.btn.background_color = COLORS["off"]
            self.status.text = "AC is ON"
            MockAPIService.update_state({"power": "ON"})
        else:
            self.btn.text = "⏻ Turn ON"
            self.btn.background_color = COLORS["on"]
            self.status.text = "AC is OFF"
            MockAPIService.update_state({"power": "OFF"})

    def change_fan(self, instance):
        self.fan_index = (self.fan_index + 1) % len(self.fan_options)
        fan_value = self.fan_options[self.fan_index]
        self.label_fan.text = f"Fan: {fan_value}"
        MockAPIService.update_state({"fan": fan_value})

    def change_mode(self, instance):
        self.mode_index = (self.mode_index + 1) % len(self.mode_options)
        mode_value = self.mode_options[self.mode_index]
        self.label_mode.text = f"Mode: {mode_value}"
        MockAPIService.update_state({"mode": mode_value})

    def toggle_swing(self, instance):
        self.swing_index = (self.swing_index + 1) % len(self.swing_options)
        swing_value = self.swing_options[self.swing_index]
        self.label_swing.text = f"Swing: {swing_value}"
        MockAPIService.update_state({"swing": swing_value})

# 🌡 Temperature Control
class TemperatureControl(Card):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        state = MockAPIService.get_state()
        self.temp = state.get("temperature", 24)
        if self.temp < 16 or self.temp > 30:
            self.temp = 24

        self.label = Label(text=f"{self.temp}°C", color=COLORS["text"], font_size=60, bold=True)
        self.add_widget(self.label)

        btn_box = BoxLayout(spacing=5, size_hint_y=None, height=30)
        self.btn_minus = Button(text="-", background_color=COLORS["temperature"], font_size=24)
        self.btn_minus.bind(on_press=self.decrease_temperature)
        btn_box.add_widget(self.btn_minus)

        self.btn_plus = Button(text="+", background_color=COLORS["temperature"], font_size=24)
        self.btn_plus.bind(on_press=self.increase_temperature)
        btn_box.add_widget(self.btn_plus)

        self.add_widget(btn_box)

    def increase_temperature(self, instance):
        if self.temp < 30:
            self.temp += 1
            self.label.text = f"{self.temp}°C"
            MockAPIService.update_state({"temperature": self.temp})

    def decrease_temperature(self, instance):
        if self.temp > 16:
            self.temp -= 1
            self.label.text = f"{self.temp}°C"
            MockAPIService.update_state({"temperature": self.temp})

# Timer OFF
class TimerOffControl(Card):
    def __init__(self, ac_control, **kwargs):
        super().__init__(**kwargs)
        self.ac_control = ac_control
        self.title = Label(text="Timer OFF", color=COLORS["title"], font_size=22, bold=True)
        self.add_widget(self.title)

        now = datetime.now()
        default_time = (now + timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M")
        self.timer_input = TextInput(text=default_time, multiline=False, font_size=18, halign="center",
            foreground_color=COLORS["text"], background_color=[0.25,0.25,0.25,1],
            size_hint_y=None, height=50)
        self.add_widget(self.timer_input)

        self.btn = Button(text=" Set OFF Time", background_color=COLORS["timer"], font_size=18, height=55)
        self.btn.bind(on_press=self.set_timer_off)
        self.add_widget(self.btn)

    def set_timer_off(self, instance):
        try:
            target_datetime = datetime.strptime(self.timer_input.text, "%Y-%m-%d %H:%M")
            wait_seconds = (target_datetime - datetime.now()).total_seconds()
            if wait_seconds <= 0:
                print(" Time is in the past!")
                return
            MockAPIService.update_state({"timer_off": target_datetime.isoformat()})
            Clock.schedule_once(lambda dt: self.turn_off_ac(), wait_seconds)
        except ValueError:
            print("⚠️ Invalid format! Use YYYY-MM-DD HH:MM")

    def turn_off_ac(self):
        if self.ac_control.status.text == "AC is ON":
            self.ac_control.toggle_power()

# Timer ON
class TimerOnControl(Card):
    def __init__(self, ac_control, **kwargs):
        super().__init__(**kwargs)
        self.ac_control = ac_control
        self.title = Label(text="Timer ON", color=COLORS["title"], font_size=22, bold=True)
        self.add_widget(self.title)

        now = datetime.now()
        default_time = (now + timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M")
        self.datetime_input = TextInput(text=default_time, multiline=False, font_size=18, halign="center",
            foreground_color=COLORS["text"], background_color=[0.25,0.25,0.25,1],
            size_hint_y=None, height=50)
        self.add_widget(self.datetime_input)

        self.btn = Button(text=" Set ON Time", background_color=COLORS["timer"], font_size=18, height=55)
        self.btn.bind(on_press=self.set_datetime_on)
        self.add_widget(self.btn)

    def set_datetime_on(self, instance):
        try:
            target_datetime = datetime.strptime(self.datetime_input.text, "%Y-%m-%d %H:%M")
            wait_seconds = (target_datetime - datetime.now()).total_seconds()
            if wait_seconds <= 0:
                print(" Time is in the past!")
                return
            MockAPIService.update_state({"timer_on": target_datetime.isoformat()})
            Clock.schedule_once(lambda dt: self.turn_on_ac(), wait_seconds)
        except ValueError:
            print(" Invalid format! Use YYYY-MM-DD HH:MM")

    def turn_on_ac(self):
        if self.ac_control.status.text == "AC is OFF":
            self.ac_control.toggle_power()

# Main UI
class ACControlUI(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.spacing = 15
        self.padding = 20

        self.ac_control = OnOffControl()
        self.add_widget(self.ac_control)

        self.add_widget(TemperatureControl())

        timers = BoxLayout(spacing=15)
        timers.add_widget(TimerOffControl(self.ac_control))
        timers.add_widget(TimerOnControl(self.ac_control))
        self.add_widget(timers)

# App
class ACControlApp(App):
    def build(self):
        Window.clearcolor = COLORS["background"]
        return ACControlUI()

if __name__ == "__main__":
    ACControlApp().run()
