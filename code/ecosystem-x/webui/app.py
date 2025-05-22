from flask import Flask, render_template
import yaml

app = Flask(__name__)
CONFIG_PATH = "/app/config/ri_config.yaml"

@app.route('/')
def index():
    with open(CONFIG_PATH) as f:
        config = yaml.safe_load(f)
    ecosystem = config['ecosystems'][0]
    return f"<h1>{ecosystem['name']}</h1><p>{ecosystem['description']}</p>"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)