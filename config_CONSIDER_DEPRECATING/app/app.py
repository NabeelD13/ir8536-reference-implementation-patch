import streamlit as st
import yaml

st.set_page_config(page_title="RI Dashboard (Config Prototype)", layout="wide")

st.title("RI Dashboard: Ecosystem View from Config")

def load_config():
    with open('config/ri_config.yaml') as f:
        return yaml.safe_load(f)

config = load_config()

st.header("Ecosystem Interfaces")
for eco in config['ecosystems']:
    ui_url = f"http://localhost:{eco['ui_port']}"
    st.markdown(f"- **{eco['name']}**: [{ui_url}]({ui_url}) — {eco['description']}")

st.header("IAM Configuration")
st.write(f"Provider URL: {config['iam']['provider_url']}")
st.write(f"Realm: {config['iam']['realm']}")