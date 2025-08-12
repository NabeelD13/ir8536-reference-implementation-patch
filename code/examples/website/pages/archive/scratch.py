import asyncio
import random

import streamlit as st


@st.cache_data
def load_data(a: str) -> str:
    return f"Loaded for {a}: {random.randrange(0, 10, 3)}"

async def page():
    val = st.text_input(label="Enter a value")
    st.code(load_data(val))

asyncio.run(page())