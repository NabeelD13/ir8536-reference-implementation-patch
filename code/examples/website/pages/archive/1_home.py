# -*- coding: utf-8 -*-
"""
This is the web app for monitoring the blockchain
"""
import asyncio
import logging

import streamlit as st

from python_frontend import ecosystems


async def run():
    st.set_page_config(page_title="NIST Traceability Demo", layout="wide")

    st.header("NIST Traceability Demo")

    st.subheader("Ecosystems")
    await ecosystems.handle_default_page()

# def launch_home():
    # asyncio.run_coroutine_threadsafe(run(), asyncio.get_event_loop())
    # run_async_task(run)
    # if asyncio.get_event_loop().is_running():
    #     asyncio.get_event_loop().create_task(run())
    #     # asyncio.get_event_loop().run_until_complete(run())
    # else:
    #     asyncio.get_event_loop().run_until_complete(run())

if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG)
    asyncio.run(run())
#
# try:
#     loop = asyncio.get_event_loop()
# except RuntimeError:
#     loop = None
# if loop and loop.is_running():
#     # loop.create_task(run())
#     loop.call_soon_threadsafe(run())
# else:
#     loop = asyncio.new_event_loop()
#     loop.run_until_complete(run())

# else:
#     asyncio.
#     launch_home()
#     # asyncio.get_event_loop().run_until_complete(run())