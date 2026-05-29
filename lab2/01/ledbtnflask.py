from flask import Flask, render_template_string
from gpiozero import LED, Button

leds = [None, None]
ledStates = [0, 0]

leds[0] = LED(18)
leds[1] = LED(23)

button = Button(24)

app = Flask(__name__)


def update_leds():
    for num, value in enumerate(ledStates):
        if value:
            leds[num].on()
        else:
            leds[num].off()


control_page = """
<script>
function changed(id) {
    window.location.href = '/' + id;
}
</script>

<h1>GPIO Control</h1>

<h2>Button
{% if btnState %}
= Down
{% else %}
= Up
{% endif %}
</h2>

<h2>LED</h2>

<input type="button" onClick="changed({{ led0 }})" value="LED {{ led0 }}"/>
<input type="button" onClick="changed({{ led1 }})" value="LED {{ led1 }}"/>
"""


@app.route('/')
@app.route('/<led>')
def index(led="n"):
    if led != "n" and led != "favicon.ico":
        num = int(led)
        ledStates[num] = not ledStates[num]
        update_leds()

    state = button.is_pressed

    return render_template_string(
        control_page,
        btnState=state,
        led0=0,
        led1=1
    )


if __name__ == '__main__':
    app.run(host='localhost', port=8080)