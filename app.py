from flask import Flask, request, render_template
from standings_data import standings

app = Flask(__name__, template_folder='templates')




@app.route('/')
def index():
    return render_template('index.html', standings = standings)

@app.route('/submit_match')
def result_submit():
    return render_template('result_input.html')

@app.route('/play')
def play():
    return render_template('play.html')

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/greet/<name>')
def greet(name):
    return f"Hello {name}"

@app.route('/handle_url_params')
def handle_params():
    greeting = request.args.get("greeting")
    name = request.args.get("name")
    return f"{greeting} {name}"

if __name__ == '__main__':
    app.run(host='0.0.0.0',port=5555, debug=True)