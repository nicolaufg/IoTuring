from __future__ import annotations
import psutil
from IoTuring.Entity.Entity import Entity
from IoTuring.Entity.EntityData import EntitySensor
from IoTuring.Entity.ValueFormat import ValueFormatter, ValueFormatterOptions
from IoTuring.MyApp.SystemConsts import OperatingSystemDetection as OsD

KEY_PERCENTAGE = 'percentage'
KEY_CHARGING_STATUS = 'charging'
KEY_POWER = 'power'

class Battery(Entity):
    NAME = "Battery"
    supports_charge = False

    def Initialize(self):

        # This should raise error if no battery:
        batteryInfo = self.GetBatteryInformation()

        self.RegisterEntitySensor(EntitySensor(
            self, KEY_PERCENTAGE, valueFormatterOptions=ValueFormatterOptions(ValueFormatterOptions.TYPE_PERCENTAGE)))

        # Check if charging state working:
        if isinstance(batteryInfo['charging'], bool):
            self.supports_charge = True
            self.RegisterEntitySensor(EntitySensor(self, KEY_CHARGING_STATUS))
        
        self.RegisterEntitySensor(EntitySensor(
            self, KEY_POWER, valueFormatterOptions=ValueFormatterOptions(ValueFormatterOptions.TYPE_POWER)))

    def Update(self):
        batteryInfo = self.GetBatteryInformation()

        self.SetEntitySensorValue(
            KEY_PERCENTAGE, int(batteryInfo['level']))

        if self.supports_charge:
            self.SetEntitySensorValue(
                KEY_CHARGING_STATUS, str(batteryInfo['charging']))
        
        self.SetEntitySensorValue(
            KEY_POWER, float(batteryInfo['power_now']))

    def GetBatteryInformation(self) -> dict:
        battery = psutil.sensors_battery()
        if not battery:
            raise Exception("No battery sensor for this host")

        if OsD.IsLinux():
            # On Linux, power_now is in microwatts
            power_now = float(self.RunCommand("cat /sys/class/power_supply/BAT0/power_now").stdout) / 1000000
            if battery.power_plugged:
                power_now = -power_now  # Negative when charging
        else:
            power_now = 0.0

        return {'level': battery.percent, 'charging': battery.power_plugged, 'power_now': power_now }
