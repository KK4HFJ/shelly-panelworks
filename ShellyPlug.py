# Event procedures for ShellyPlug: read a Shelly Plug US Gen4 and switch it, over its
# local HTTP API. No cloud account, no MQTT broker, no extra libraries.
#
# The webPlug WebRequest control (in the tray) asks the plug for its status every two
# seconds. Its Poll lines pick the numbers out of the reply, and its Fill lines put
# watts, volts and amps on the display, gauges and chart with no code. This file does
# the rest: the relay lamp, the ON/OFF buttons, the overload cut-off and the log.
#
# Your plug's address: set SHELLY_HOST before starting the panel, e.g.
#     Windows:        setx SHELLY_HOST 192.168.1.50      (then open a new Command Prompt)
#     Linux / macOS:  export SHELLY_HOST=192.168.1.50
# No plug yet? Run the pretend one:  python shelly_sim.py  (it is the default address)

import os
import threading
import time

HOST = os.environ.get("SHELLY_HOST", "127.0.0.1:8099")
BASE = f"http://{HOST}/rpc/"

relay_on = None          # what the plug last said; None until it has answered
last_logged = 0          # time of the last row in the database
tripped = False          # the overload cut-off has fired; cleared when the plug reports OFF


# ---- helpers ------------------------------------------------------------------------

def log(f, text):
    """Newest line on top, keep 100."""
    f.lstLog.AddItem(time.strftime("%H:%M:%S  ") + text, 0)
    if f.lstLog.ListCount > 100:
        f.lstLog.RemoveItem(100)


def rpc(f, method, done=None):
    """Call the plug on a background thread, so a slow or missing plug never freezes
    the window. done(f, reply) runs back on the window's thread."""
    def work():
        try:
            reply = f.webPlug.Fetch(BASE + method)
            if done:
                f.post(done, f, reply)
        except RuntimeError as e:
            f.post(log, f, f"failed: {str(e)[-60:]}")
    threading.Thread(target=work, daemon=True).start()


def switch(f, on, why):
    log(f, f"{'ON' if on else 'OFF'} sent ({why})")
    rpc(f, f"Switch.Set?id=0&on={'true' if on else 'false'}", after_switch)


def after_switch(f, reply):
    # The reply only says what it WAS. Ask again now, so the lamp shows what it IS.
    f.webPlug.PollNow()


def show_relay(f, on):
    global relay_on, tripped
    if not on:
        tripped = False
    if on != relay_on:
        f.shpRelay.FillColor = "lime green" if on else "gray"
        f.lblRelay.Caption = "Outlet is ON" if on else "Outlet is OFF"
        f.cmdOn.Enabled = not on
        f.cmdOff.Enabled = on
        if relay_on is not None:
            log(f, f"plug reports {'ON' if on else 'OFF'}")
        relay_on = on


def limit(f):
    t = f.txtLimit.Text.strip()
    return float(t) if t.replace(".", "", 1).isdigit() else None


# ---- the form -------------------------------------------------------------------------

def Form_Load(f):
    f.datLog.AddColumns("watts", "volts", "amps", "kwh", "relay")
    log(f, f"panel started, plug at {HOST}")
    rpc(f, "Shelly.GetDeviceInfo", show_device)


def show_device(f, info):
    name = info.get("name") or "Shelly"
    f.lblTitle.Caption = f"{name}  ({info.get('model', '?')})"
    log(f, f"found {info.get('app', '?')} firmware {info.get('ver', '?')}")


# ---- the plug's readings -------------------------------------------------------------

def webPlug_DataArrival(f, values):
    global last_logged, tripped
    show_relay(f, bool(values["relay"]))
    kwh = values["wh"] / 1000
    f.lblEnergy.Caption = f"Energy {kwh:,.3f} kWh   {values['hz']:.2f} Hz"
    f.lblTemp.Caption = f"Plug {values['tempC']:.1f} °C inside"

    # Overload cut-off: the panel's own limit, below the plug's built-in 1800 W one.
    lim = limit(f)
    if f.chkGuard.Value == 1 and relay_on and not tripped and lim and values["watts"] > lim:
        tripped = True                        # once, not on every reading until it's off
        switch(f, False, f"{values['watts']:.0f} W is over {lim:.0f} W")
        f.MsgBox(f"The load drew {values['watts']:.0f} W, over your {lim:.0f} W limit,\n"
                 "so the outlet was turned off.", "Overload cut-off")

    # One row a minute into the database (ShellyPlug.db beside the form).
    if time.time() - last_logged >= 60:
        last_logged = time.time()
        f.datLog.Log({"watts": values["watts"], "volts": values["volts"], "amps": values["amps"],
                      "kwh": round(kwh, 4), "relay": "ON" if values["relay"] else "OFF"})


def webPlug_Connected(f):
    f.shpLink.FillColor = "lime green"
    f.lblLink.Caption = f"Connected to {HOST}"
    log(f, "plug answering")


def webPlug_Disconnected(f):
    f.shpLink.FillColor = "red"
    f.lblLink.Caption = "No answer - plug unplugged or off Wi-Fi?"
    log(f, "plug stopped answering")


def webPlug_Error(f, message):
    f.shpLink.FillColor = "red"
    f.lblLink.Caption = message[-55:]


# ---- buttons ---------------------------------------------------------------------------

def cmdOn_Click(f):
    switch(f, True, "button")


def cmdOff_Click(f):
    switch(f, False, "button")


def txtLimit_Change(f):
    f.txtLimit.BackColor = "white" if limit(f) else "#ffd0d0"   # red while it isn't a number


def cmdExport_Click(f):
    path = f.datLog.ExportCSV()
    f.MsgBox(f"Saved {path}", "Export")
