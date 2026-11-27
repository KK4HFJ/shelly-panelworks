# Shelly Plug + PanelWorks: a power monitor and remote switch

A desktop control panel for the **Shelly Plug US Gen4** smart plug, built with
[PanelWorks](https://github.com/KK4HFJ/panelworks), the Visual Basic-style form builder for Python.

It reads live **watts, volts, amps, energy (kWh), line frequency and plug temperature**, plots power on a
10-minute chart, switches the outlet **ON / OFF**, cuts the load off above a limit you set, and logs a
row a minute to a SQLite database you can export to CSV.

Everything talks to the plug over its **local HTTP API**: no Shelly cloud account, no MQTT broker, no
extra Python libraries.

![The panel running](images/panel-running.png)

Full step-by-step tutorial on Instructables: **[Shelly Smart Plug Power Monitor and Remote Switch With PanelWorks](https://www.instructables.com/Shelly-Smart-Plug-Power-Monitor-and-Remote-Switch-/)** · Get the plug:
[Shelly Plug US Gen4 on Amazon](https://link.amazon/B090PYsF2) (affiliate link)

## What's here

| File | What it is |
|---|---|
| `ShellyPlug.json` | The form: controls and their properties (open it in the PanelWorks designer) |
| `ShellyPlug.py` | The event procedures: relay lamp, ON/OFF, overload cut-off, logging |
| `shelly_sim.py` | A pretend Shelly Plug (same RPC calls), so you can try it without the plug |
| `images/` | Screenshots and the connection diagram |

## Quick start

You need Python 3.10+ with Tkinter (the python.org installer has it; on Linux `sudo apt install python3-tk`).

```bash
python -m venv pw
pw/bin/python -m pip install "panelworks[all]"      # Windows: pw\Scripts\python -m pip ...
git clone https://github.com/KK4HFJ/shelly-panelworks.git
cd shelly-panelworks
```

**With the plug**, set its IP address, then run the panel:

```bash
export SHELLY_HOST=192.168.1.50                      # Windows: setx SHELLY_HOST 192.168.1.50 (new window after)
../pw/bin/python -m panelworks ShellyPlug.json --mcp none
```

**Without the plug**, start the simulator in one window and the panel in another (no `SHELLY_HOST` needed):

```bash
python shelly_sim.py
../pw/bin/python -m panelworks ShellyPlug.json --mcp none
```

To change the panel, open it in the designer: `python -m panelworks.designer ShellyPlug.json`.

## How it works

![How it connects](images/how-it-connects.png)

The **WebRequest** control (`webPlug`, in the tray) asks the plug for its status every 2 seconds:

```
URL           http://${SHELLY_HOST:-127.0.0.1:8099}/rpc/Switch.GetStatus?id=0
Poll          watts = apower          Fill   watts -> segWatts.Value
              volts = voltage                volts -> gauVolts.Value
              amps  = current                amps  -> gauAmps.Value
              hz    = freq                   watts -> chtPower.Value
              wh    = aenergy.total
              relay = output
              tempC = temperature.tC
```

`Poll` picks values out of the plug's JSON reply; `Fill` puts them on the display, gauges and chart
**with no code**. `webPlug_DataArrival` in `ShellyPlug.py` does the rest.

Switching is one URL. The code calls it on a background thread so a missing plug never freezes the window,
then asks for the status again so the lamp shows what the plug **reports**, not what was sent:

```
http://<plug>/rpc/Switch.Set?id=0&on=true
http://<plug>/rpc/Switch.Set?id=0&on=false
```

These are the standard Shelly Gen2/Gen3/Gen4 RPC calls, so the panel also works with the Shelly Plus Plug
US, Plug S, and other single-relay Shelly devices with power metering.

## Notes

- **Plug setup:** join it to your 2.4 GHz Wi-Fi with the Shelly app or its own access point
  (`ShellyPlugUSG4-...`, then browse to 192.168.33.1). Give it a DHCP reservation so the IP doesn't change.
- **Password:** if you turn on the plug's authentication, its RPC calls need digest auth, which this
  panel doesn't do. Leave it off on a trusted LAN, or put the plug on an IoT VLAN.
- **Safety:** the plug's own 1800 W / 15 A protection always applies. The panel's cut-off is an extra,
  lower limit, and it only works while the panel is running. Don't rely on it for life-safety loads.
- **Phone view:** `python -m panelworks ShellyPlug.json --web --pin 4321` serves the same panel to your phone.
- **Claude:** run without `--mcp none` and Claude can read the plug and switch it through the panel (PanelWorks manual, chapter 11).

## License

MIT, see [LICENSE](LICENSE). By Steve Spence (KK4HFJ), [kk4hfj.com](https://kk4hfj.com).
Shelly is a trademark of Shelly Group; this project isn't affiliated with them.
