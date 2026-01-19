import psutil

class SystemMonitor:
    def __init__(self):
        self.battery_percent = 100
        self.power_plugged = True
        self.cpu_usage = 0

    def update(self):
        """Updates system stats from psutil."""
        battery = psutil.sensors_battery()
        if battery:
            self.battery_percent = battery.percent
            self.power_plugged = battery.power_plugged
        else:
            # Fallback for desktops or if sensor fails - assume full power
            self.battery_percent = 100 
            self.power_plugged = True
            
        self.cpu_usage = psutil.cpu_percent(interval=None)

    def get_status(self):
        return {
            "battery_percent": self.battery_percent,
            "power_plugged": self.power_plugged,
            "cpu_usage": self.cpu_usage
        }
