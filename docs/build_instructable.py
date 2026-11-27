"""The Instructable's text, as HTML per step, plus the images each step gets."""
import json

AMAZON = "https://link.amazon/B090PYsF2"
REPO = "https://github.com/KK4HFJ/shelly-panelworks"
PW = "https://github.com/KK4HFJ/panelworks"
RAW = "https://raw.githubusercontent.com/KK4HFJ/shelly-panelworks/main/images/"

TITLE = "Shelly Smart Plug Power Monitor and Remote Switch With PanelWorks (No Cloud)"

INTRO = f"""
<p>I wanted to watch what my refrigerator and other loads actually draw, and to switch them off from my desk, without a phone app or anybody's cloud. The <a href="{AMAZON}">Shelly Plug US Gen4</a> is a $20 UL-listed smart plug that measures watts, volts, amps and energy, and it answers plain HTTP requests on your own network. That makes it a perfect match for <a href="{PW}">PanelWorks</a>, my free Visual Basic-style panel builder for Python.</p>
<p>This panel shows:</p>
<ul>
<li>Live power on a big LED-style readout, with voltage and current gauges</li>
<li>Energy used (kWh), line frequency and the plug's internal temperature</li>
<li>A 10-minute power chart, so you can see a compressor start, run and stop</li>
<li>Turn ON / Turn OFF buttons, with a lamp that shows what the plug <b>reports</b>, not just what you clicked</li>
<li>An overload cut-off you set yourself, below the plug's 1800 W limit</li>
<li>A minute-by-minute log in a SQLite database, exported to CSV with one click</li>
</ul>
<p>No soldering, no microcontroller, no MQTT broker. The whole project, plus a pretend Shelly so you can try it before your plug arrives, is on GitHub: <a href="{REPO}">{REPO}</a></p>
<p>As an Amazon Associate I earn from qualifying purchases.</p>
"""

SUPPLIES = f"""
<ul>
<li><a href="{AMAZON}">Shelly Plug US Gen4</a> (15 A / 1800 W, Wi-Fi, power metering). Other Shelly Gen2+ plugs with metering work too, such as the Plus Plug US and Plus Plug S.</li>
<li>A Windows, macOS or Linux PC, or a Raspberry Pi 4/5 with a desktop, on the same network as the plug</li>
<li>Python 3.10 or newer, with Tkinter (the python.org installer includes it)</li>
<li><a href="{PW}">PanelWorks</a>, free and MIT-licensed (pip install panelworks)</li>
<li>The project files: <a href="{REPO}">{REPO}</a></li>
<li>Something to plug in and watch. A refrigerator, freezer, sump pump, space heater or battery charger all make interesting charts.</li>
</ul>
"""

STEPS = [
    ("How It Works", ["how-it-connects.png", "plug-status-reply.png"], """
<p>Every Shelly Gen2 or newer device has a small web server built in, with an RPC API. The panel asks the plug one question every two seconds:</p>
<pre>http://&lt;plug-ip&gt;/rpc/Switch.GetStatus?id=0</pre>
<p>The plug answers with JSON:</p>
<pre>{"id":0, "output":true, "apower":118.2, "voltage":120.4,
 "freq":60.0, "current":0.98,
 "aenergy":{"total":1873.4}, "temperature":{"tC":33.5}}</pre>
<p><b>apower</b> is watts, <b>aenergy.total</b> is watt-hours since the plug was installed, and <b>output</b> is whether the relay is on. Switching it is one more URL:</p>
<pre>http://&lt;plug-ip&gt;/rpc/Switch.Set?id=0&amp;on=false</pre>
<p>All of this stays on your LAN. The plug never needs to reach the internet, and neither does the panel.</p>
"""),
    ("Set Up the Plug and Find Its IP Address", [], """
<ol>
<li>Plug the Shelly into the wall. Its LED blinks while it waits to be set up.</li>
<li>Join it to your <b>2.4 GHz</b> Wi-Fi. Either use the Shelly Smart Control app, or connect your phone to the plug's own Wi-Fi network (named ShellyPlugUSG4-xxxxxxxx), browse to <b>http://192.168.33.1</b>, and enter your Wi-Fi name and password under Settings → Wi-Fi.</li>
<li>Find the address your router gave it: look in the router's DHCP client list, or in the app under the device's settings. Then set a <b>DHCP reservation</b> for it in the router, so the address never changes.</li>
<li>Test it from a browser on your PC:<br><b>http://192.168.1.50/rpc/Switch.GetStatus?id=0</b> (use your plug's address)<br>You should see the JSON from the previous step. If you do, the panel will work.</li>
</ol>
<p><b>Leave authentication off</b> on the plug, or the RPC calls need digest login, which this panel doesn't do. If that worries you, put your IoT devices on their own VLAN or guest network.</p>
"""),
    ("Install PanelWorks", [], f"""
<p>PanelWorks needs Python 3.10 or newer with Tkinter. On Windows, install Python from python.org and tick <b>Add python.exe to PATH</b>. On Raspberry Pi OS or Ubuntu, run <b>sudo apt install python3 python3-venv python3-tk git</b>.</p>
<p>Then make a private Python environment and install PanelWorks into it. On Windows:</p>
<pre>mkdir C:\\dev
cd C:\\dev
python -m venv pw
pw\\Scripts\\python -m pip install "panelworks[all]"</pre>
<p>On Linux, macOS or a Pi:</p>
<pre>mkdir -p ~/dev &amp;&amp; cd ~/dev
python3 -m venv pw
pw/bin/python -m pip install "panelworks[all]"</pre>
<p>The full installation chapter, with screenshots, is in the PanelWorks manual: <a href="{PW}">{PW}</a></p>
"""),
    ("Download the Project and Try It Without the Plug", ["panel-running.png"], f"""
<p>Get the project from GitHub, with git or the green <b>Code → Download ZIP</b> button:</p>
<pre>cd C:\\dev
git clone {REPO}.git
cd shelly-panelworks</pre>
<p>No plug yet? The project includes <b>shelly_sim.py</b>, a pretend Shelly Plug that answers the same RPC calls. Its "load" is a refrigerator, with a start-up surge and a compressor that cycles on and off. Start it in one Command Prompt:</p>
<pre>python shelly_sim.py</pre>
<p>and the panel in another:</p>
<pre>..\\pw\\Scripts\\python -m panelworks ShellyPlug.json --mcp none</pre>
<p>(On Linux and macOS: <b>../pw/bin/python -m panelworks ShellyPlug.json --mcp none</b>.) The lamp at the top turns green, the readout shows the watts, and the chart starts to draw. Click <b>Turn OFF</b> and watch the power drop to zero and the outlet lamp go grey.</p>
"""),
    ("Point It at Your Real Plug", ["panel-off.png"], """
<p>The panel finds the plug through one environment variable, <b>SHELLY_HOST</b>. Set it once to your plug's address.</p>
<p>Windows (then close the Command Prompt and open a new one, because setx only affects new windows):</p>
<pre>setx SHELLY_HOST 192.168.1.50</pre>
<p>Linux, macOS or Pi (add it to ~/.bashrc to keep it):</p>
<pre>export SHELLY_HOST=192.168.1.50</pre>
<p>Run the panel again, without the simulator. The title changes to your plug's name and model, read from <b>Shelly.GetDeviceInfo</b>, and the log lists its firmware version.</p>
<p>If the link lamp goes red, the message beside it says why: usually a wrong address, or the PC and plug on different networks. Open the status URL from the previous step in a browser to check.</p>
"""),
    ("The No-Code Part: WebRequest, Poll and Fill", ["designer-webrequest.png", "designer-fill.png"], """
<p>Open the panel in the designer to see how it's built:</p>
<pre>..\\pw\\Scripts\\python -m panelworks.designer ShellyPlug.json</pre>
<p>Under the form, in the tray, is a <b>WebRequest</b> control named <b>webPlug</b>. It's PanelWorks' version of VB's Inet control: it reads a web API on a timer. Click it and look at its properties:</p>
<ul>
<li><b>URL</b>: http://${SHELLY_HOST:-127.0.0.1:8099}/rpc/Switch.GetStatus?id=0. ${...} fills in the environment variable, with the simulator's address as the default.</li>
<li><b>PollInterval</b>: 2000 ms</li>
<li><b>Poll</b>: one line per value, a name and a path into the JSON: watts = apower, volts = voltage, wh = aenergy.total, relay = output, and so on.</li>
<li><b>Fill</b>: where values go, with no code: watts -&gt; segWatts.Value, volts -&gt; gauVolts.Value, amps -&gt; gauAmps.Value, watts -&gt; chtPower.Value</li>
</ul>
<p>Those four Fill lines drive the LED readout, both gauges and the chart. If all you want is a power meter, you're done: draw a form, add a WebRequest, type the Poll and Fill lines, and press Start.</p>
"""),
    ("The Code: Switching the Plug", ["code-window.png"], """
<p>Press F7 for the Code window. Event procedures are Python functions named Object_Event, each receiving the form as <b>f</b>, just like VB's Me. A few highlights from <b>ShellyPlug.py</b>:</p>
<p><b>Every reading</b> fires webPlug_DataArrival with a dictionary of the Poll values. It sets the relay lamp and the energy label, checks the overload limit, and logs one row a minute.</p>
<p><b>Switching</b> calls the plug on a background thread, so a missing plug can never freeze the window. f.post() hands the result back to the window's thread:</p>
<pre>def rpc(f, method, done=None):
    def work():
        try:
            reply = f.webPlug.Fetch(BASE + method)
            if done:
                f.post(done, f, reply)
        except RuntimeError as e:
            f.post(log, f, f"failed: {e}")
    threading.Thread(target=work, daemon=True).start()

def switch(f, on, why):
    log(f, f"{'ON' if on else 'OFF'} sent ({why})")
    rpc(f, f"Switch.Set?id=0&amp;on={'true' if on else 'false'}", after_switch)

def after_switch(f, reply):
    f.webPlug.PollNow()     # ask again, so the lamp shows what IS</pre>
<p>Notice the lamp is never set by the button. Switch.Set only replies with what the relay <i>was</i>, so the code asks for a fresh status and the lamp follows the plug's own report. On a panel that controls real equipment, show what really happened, not what you hoped happened.</p>
"""),
    ("Overload Cut-off and Logging", ["panel-overload.png"], """
<p>The Shelly has its own 1800 W / 15 A protection, which always applies. The panel adds a <b>lower limit you choose</b>: tick "Turn the outlet off above" and enter watts. If a reading goes over it, the panel switches the plug off and says why. A latch makes sure it fires once, not on every reading while the message box is open.</p>
<p>In the screenshot I set the limit to 250 W to show it working: the simulated compressor's start-up surge hit 494 W and tripped it. For a real fridge, set the limit well above the start-up surge, or you'll trip it every cycle. The chart shows you how big that surge is.</p>
<p>Once a minute, a row goes into <b>ShellyPlug.db</b>, a SQLite file beside the form: time, watts, volts, amps, kWh and relay state. <b>Export log to CSV</b> writes it out for Excel or LibreOffice Calc.</p>
<p><b>Be careful what you switch.</b> The cut-off only works while the panel is running. Don't use it for medical equipment, sump pumps that must not stop, or anything where an unexpected OFF is dangerous.</p>
"""),
    ("Going Further", [], f"""
<ul>
<li><b>On your phone:</b> python -m panelworks ShellyPlug.json --web --pin 4321 serves the same panel to any phone on your Wi-Fi, PIN-protected. Add Tailscale to check it from anywhere.</li>
<li><b>With Claude:</b> run the panel without --mcp none and it's also an MCP server. Claude can read the watts and press the buttons ("what's the fridge drawing, and turn it off if it's over 300 W").</li>
<li><b>More plugs:</b> copy the WebRequest control, give it another URL, and you have a multi-outlet energy dashboard.</li>
<li><b>MQTT instead:</b> Shelly Gen4 plugs can also publish to an MQTT broker. PanelWorks can subscribe to those topics with no code (manual chapter 8), which suits a whole-house setup with Node-RED or Home Assistant.</li>
<li><b>Make it a program:</b> File → Make EXE packages the panel as one file that runs without Python installed.</li>
</ul>
<p>All the code, the simulator and these screenshots are MIT-licensed on GitHub: <a href="{REPO}">{REPO}</a>. Questions and improvements are welcome in the comments, or as issues on GitHub.</p>
<p>73, Steve KK4HFJ</p>
"""),
]

import re


def one_line(html):
    """Instructables turns every newline in a step body into <br>, so a newline between
    <li> tags shows as an empty bullet. Keep newlines only inside <pre>, as explicit <br>."""
    parts = re.split(r"(<pre>.*?</pre>)", html.strip(), flags=re.S)
    out = []
    for part in parts:
        if part.startswith("<pre>"):
            out.append(part.replace("\n", "<br>"))
        else:
            out.append(re.sub(r">\s+<", "><", part).replace("\n", " "))
    return "".join(out)


if __name__ == "__main__":
    data = {"title": TITLE, "intro": one_line(INTRO), "supplies": one_line(SUPPLIES),
            "steps": [{"title": t, "images": [RAW + i for i in imgs], "html": one_line(h)} for t, imgs, h in STEPS],
            "cover": RAW + "panel-running.png", "intro_images": [RAW + "panel-running.png"]}
    json.dump(data, open("instructable.json", "w"), indent=1)
    print(len(TITLE), "chars in title;", len(data["steps"]), "steps")
