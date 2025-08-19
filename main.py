from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.clock import Clock
from datetime import datetime, timedelta
import requests

Window.size = (400, 800)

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
    "highlight": [1, 0.8, 0.2, 1],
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
                now_ts = int(datetime.now().timestamp())
                r = requests.post(cls.API_BASE, json={
                    "id": cls.RESOURCE_ID,
                    "power": "OFF",
                    "temperature": 24,
                    "fan": "Low",
                    "mode": "Cool",
                    "swing": "OFF",
                    "timer_on": now_ts,
                    "timer_off": now_ts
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

# 🟢 Power Control
class OnOffControl(Card):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.status = Label(text="AC is OFF", color=COLORS["text"], font_size=26, bold=True)
        self.add_widget(self.status)
        self.btn = Button(text="⏻ Turn ON", background_color=COLORS["on"], font_size=20, size_hint_y=None, height=60)
        self.btn.bind(on_press=self.toggle_power)
        self.add_widget(self.btn)

        # Fan
        self.fan_options = ["Low", "Medium", "High"]
        self.fan_index = 0
        self.label_fan = Label(text=f"Fan: {self.fan_options[self.fan_index]}", color=COLORS["text"], font_size=20)
        self.add_widget(self.label_fan)
        self.btn_fan = Button(text="Change Fan", background_color=COLORS["fan"], font_size=18, size_hint_y=None, height=50)
        self.btn_fan.bind(on_press=self.change_fan)
        self.add_widget(self.btn_fan)

        # Mode
        self.mode_options = ["Cool", "Heat", "Fan", "Dry"]
        self.mode_index = 0
        self.label_mode = Label(text=f"Mode: {self.mode_options[self.mode_index]}", color=COLORS["text"], font_size=20)
        self.add_widget(self.label_mode)
        self.btn_mode = Button(text="Change Mode", background_color=COLORS["mode"], font_size=18, size_hint_y=None, height=50)
        self.btn_mode.bind(on_press=self.change_mode)
        self.add_widget(self.btn_mode)

        # Swing
        self.swing_options = ["OFF", "Auto", "Vertical", "Horizontal", "4-Way", "Fixed 30°", "Fixed 45°", "Fixed 60°"]
        self.swing_index = 0
        self.label_swing = Label(text=f"Swing: {self.swing_options[self.swing_index]}", color=COLORS["text"], font_size=20)
        self.add_widget(self.label_swing)
        self.btn_swing = Button(text="Change Swing", background_color=COLORS["swing"], font_size=18, size_hint_y=None, height=50)
        self.btn_swing.bind(on_press=self.toggle_swing)
        self.add_widget(self.btn_swing)

        # Initialize state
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
        self.label_fan.text = f"Fan: {self.fan_options[self.fan_index]}"
        MockAPIService.update_state({"fan": self.fan_options[self.fan_index]})

    def change_mode(self, instance):
        self.mode_index = (self.mode_index + 1) % len(self.mode_options)
        self.label_mode.text = f"Mode: {self.mode_options[self.mode_index]}"
        MockAPIService.update_state({"mode": self.mode_options[self.mode_index]})

    def toggle_swing(self, instance):
        self.swing_index = (self.swing_index + 1) % len(self.swing_options)
        self.label_swing.text = f"Swing: {self.swing_options[self.swing_index]}"
        MockAPIService.update_state({"swing": self.swing_options[self.swing_index]})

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

# 🔄 Wheel Picker
class WheelPicker(ScrollView):
    def __init__(self, values, font_size=28, **kwargs):
        super().__init__(**kwargs)
        self.do_scroll_x = False
        self.do_scroll_y = True
        self.size_hint = (None, 1)
        self.width = 80
        self.values = values
        self.selected_index = 0
        self.item_height = 50

        self.layout = BoxLayout(orientation="vertical", size_hint_y=None)
        self.layout.bind(minimum_height=self.layout.setter('height'))

        self.labels = []
        self.layout.add_widget(Label(text="", size_hint_y=None, height=60))
        for v in values:
            lbl = Label(text=str(v), font_size=font_size, size_hint_y=None, height=self.item_height, color=COLORS["text"])
            self.labels.append(lbl)
            self.layout.add_widget(lbl)
        self.layout.add_widget(Label(text="", size_hint_y=None, height=60))

        self.add_widget(self.layout)

        self.bind(scroll_y=self.on_scroll_y)

    def on_scroll_y(self, instance, value):
        total_height = len(self.values) * self.item_height
        scroll_position = (1 - value) * total_height
        index = int(round(scroll_position / self.item_height))
        if 0 <= index < len(self.values):
            self.selected_index = index
            self.update_highlight()

    def update_highlight(self):
        for i, lbl in enumerate(self.labels):
            lbl.color = COLORS["highlight"] if i == self.selected_index else COLORS["text"]

    def get_value(self):
        return self.values[self.selected_index]

# ⏰ Timer Control
class TimerControl(Card):
    def __init__(self, ac_control, mode="OFF", **kwargs):
        super().__init__(**kwargs)
        self.ac_control = ac_control
        self.mode = mode

        self.title = Label(text=f"Timer {mode}", color=COLORS["title"], font_size=22, bold=True)
        self.add_widget(self.title)

        picker_box = BoxLayout(orientation="horizontal", spacing=10, size_hint=(1, None), height=150)

        self.hour_picker = WheelPicker(values=[f"{i:02d}" for i in range(1, 13)])
        self.minute_picker = WheelPicker(values=[f"{i:02d}" for i in range(60)])
        self.ampm_picker = WheelPicker(values=["AM", "PM"])

        picker_box.add_widget(self.hour_picker)
        picker_box.add_widget(Label(text=":", font_size=32, color=COLORS["text"], size_hint=(None, 1), width=20))
        picker_box.add_widget(self.minute_picker)
        picker_box.add_widget(self.ampm_picker)

        self.add_widget(picker_box)

        self.btn_set = Button(text=f"Set Timer {mode}", background_color=COLORS["timer"], font_size=18, height=50)
        self.btn_set.bind(on_press=self.set_timer)
        self.add_widget(self.btn_set)

        # Show current timer state from API
        self.state = MockAPIService.get_state()
        key = f"timer_{self.mode.lower()}"
        if key in self.state:
            try:
                t = datetime.fromtimestamp(int(self.state[key]))
                print(f"⏰ Loaded {self.mode} timer:", t.strftime("%I:%M %p"))
            except Exception:
                pass

    def set_timer(self, instance):
        hour = int(self.hour_picker.get_value())
        minute = int(self.minute_picker.get_value())
        ampm = self.ampm_picker.get_value()

        if ampm == "PM" and hour != 12:
            hour += 12
        elif ampm == "AM" and hour == 12:
            hour = 0

        now = datetime.now()
        target_datetime = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if target_datetime <= now:
            target_datetime += timedelta(days=1)

        wait_seconds = (target_datetime - now).total_seconds()
        key = f"timer_{self.mode.lower()}"

        ts = int(target_datetime.timestamp())
        MockAPIService.update_state({key: ts})

        Clock.schedule_once(lambda dt: self.execute_timer(), wait_seconds)
        print(f"Timer {self.mode} set for {target_datetime.strftime('%I:%M %p')} (Unix: {ts})")

    def execute_timer(self):
        if self.mode == "ON" and self.ac_control.status.text == "AC is OFF":
            self.ac_control.toggle_power()
        elif self.mode == "OFF" and self.ac_control.status.text == "AC is ON":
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
        timers.add_widget(TimerControl(self.ac_control, mode="OFF"))
        timers.add_widget(TimerControl(self.ac_control, mode="ON"))
        self.add_widget(timers)

# App
class ACControlApp(App):
    def build(self):
        Window.clearcolor = COLORS["background"]
        return ACControlUI()

if __name__ == "__main__":
    ACControlApp().run()
