# -*- coding: utf-8 -*-
"""
This is the web app for monitoring the blockchain
"""
import asyncio
import json
from typing import List, Dict

import pandas as pd
import streamlit as st
from google.protobuf import message
from google.protobuf.message import Message
from tendermint.abci.types_pb2 import Event

from mitreblockchain.client.httpclient import RecordLocation, TendermintHttpClient
from mitreblockchain.client.wsclient import TendermintWebsocketClient
from mitreblockchain.key_utils import KeyUtility, AccountKeys
from mitreblockchain.types_mitre_pb2 import Account

ACCOUNTS_FILE = "accounts.json"


async def run():
    st.set_page_config(page_title="Accounts")

    st.header("Accounts")
    st.caption("This demo stores the private keys for you so that you can create records. "
               "This is not how private keys should be stored in production!")
    known_accounts = await load_user_accounts()
    accounts_df = pd.DataFrame(columns=["userId", "pubkey", "privkey"])
    for acct_keys in known_accounts.values():
        accounts_df.loc[len(accounts_df)] = {
            "userId": acct_keys.user_id,
            "pubkey": acct_keys.public_signing_key_bytes.hex().upper(),
            "privkey": f"{acct_keys.private_signing_key_bytes.hex().upper()[:8]}..." \
                if acct_keys.private_signing_key_bytes else None,
        }
    st.dataframe(accounts_df)

    # Show a popup list of users - example that we'll use elsewhere
    selected_user_id = st.selectbox("Select a User", known_accounts.keys())
    st.write("You selected:", selected_user_id)
    if selected_user_id in known_accounts:
        st.code(json.dumps(known_accounts.get(selected_user_id).to_json(), indent=2))

    # Form for creating a new account
    st.header("Create a New Account")
    with st.form("my_form"):
        userame_val = st.text_input("UserID", placeholder="Enter a new User ID here")

        # Every form must have a submit button.
        submitted = st.form_submit_button("Submit")
        if submitted:
            acct_keys = await create_user_account(userame_val)
            st.write("Account added:")
            st.write(f"User ID: {acct_keys.user_id}")
            st.write(f"Public Key: {acct_keys.public_signing_key_bytes.hex().upper()}")
            st.write(f"Private Key: {acct_keys.private_signing_key_bytes.hex().upper()}")
            st.code(json.dumps(acct_keys.to_json(), indent=2))



async def load_user_accounts() -> Dict[str, AccountKeys]:
    confirmed_accounts: Dict[str, AccountKeys] = {}
    try:
        cached_accounts = KeyUtility.load_multiple_account_keys(ACCOUNTS_FILE)
        print(cached_accounts)
    except Exception as ex:
        print(f"Error reading accounts file {ACCOUNTS_FILE}: {ex}")
        cached_accounts = {}
    rest_client = TendermintHttpClient()

    async for resp in rest_client.iterate_Account_transactions():
        if resp.success:
            acct_msg: Account = resp.data.record
            acct_keys = AccountKeys(user_id=acct_msg.userId, public_signing_key=acct_msg.pubkey)
            if acct_keys.user_id in cached_accounts and \
                    cached_accounts[acct_keys.user_id].private_signing_key_bytes:
                # We also have the private key in the cache file, so save that
                confirmed_accounts[acct_keys.user_id] = cached_accounts[acct_keys.user_id]
            else:
                confirmed_accounts[acct_keys.user_id] = acct_keys
        else:
            print(f"ERROR: {resp.error}")
    KeyUtility.save_multiple_account_keys(confirmed_accounts.values(), ACCOUNTS_FILE)

    return confirmed_accounts

async def create_user_account(user_id: str) -> AccountKeys:
    # Create new account
    acct_keys = KeyUtility.generate_new_account_keys(user_id)
    print(f"Adding Account for userId={acct_keys.user_id} to blockchain...")
    client = TendermintHttpClient()
    resp = await client.add_account(user_id=acct_keys.user_id,
                                    pub_key=acct_keys.public_signing_key_bytes,
                                    priv_key=acct_keys.private_signing_key_bytes,
                                    await_confirmation=True)
    if resp.success:
        KeyUtility.add_account_keys(keys=acct_keys, filename=ACCOUNTS_FILE)

    if not resp.success:
        print(f"Error adding account: {resp.error}")

    return acct_keys


def repr_message(msg: Message) -> str:
    _repr = f"{msg.DESCRIPTOR.name}("
    pairs = {}

    for f in msg.DESCRIPTOR.fields:
        key = f.name
        value = msg.__getattribute__(f.name)
        if isinstance(value, message.Message):
            value = repr_message(value)
        pairs[key] = __format(value)

    _repr += ", ".join(f"{k}={v}" for k, v in pairs.items())
    _repr += ")"
    return _repr


def repr_event(event: Event, indent_char: str = None, start_indent: int = None) -> str:
    """


    Events have a type and then attributes, but unlike a proper dictionary,
    the attributes can be duplicated, so in the simple case you have something like:
    tx.hash = FFEAC6B5DA9...
    where the Event type is "tx", the attribute key is "hash" and the value is the hash.
    You could also conceivably have your own custom events in a Node subclass that
    might generate output below like so:
    Flag...
        .Colors=Red
        .Colors=White
        .Colors=Blue
    Flag...
        .Elements=Stars
        .Elements=Stripes
    In which case the Event type is "Flag" and there are three "Color" attributes
    with three different values. It's a little different than what you might expect
    where you might expect a dictionary of events to look like this:
    { "Flag": {
          "Colors": ["Red", "White", "Blue"],
          "Elements": ["Stars", "Stripes"]
          }
    }
    """
    indent_char = indent_char or "\t"
    start_indent = start_indent or 0
    evt_type = event.type

    if len(event.attributes) == 0:
        return f"{indent_char * start_indent}{evt_type} has no attributes associated with it."

    elif len(event.attributes) == 1:
        # In the simplest case there is a single attribute so we'll print it simple: tx.hash=ABCD...
        attr = event.attributes[0]
        return f"{indent_char * start_indent}{event.type}.{__format(attr.key)}={__format(attr.value)}"

    elif len(event.attributes) > 1:
        # If we have multiple attributes, then we'll use multiple lines like so:
        # Flag...
        #     .Colors=Red
        #     .Colors=White
        #
        # and so forth,
        repr_str = f"{indent_char * start_indent}{event.type}..."
        for attr in event.attributes:
            repr_str += f"\n{indent_char * (start_indent + 1)}.{__format(attr.key)}={__format(attr.value)}"
        return repr_str


def __format(value, max_length: int = None) -> str:
    max_length = max(3, max_length if max_length is not None else 50)

    # if isinstance(value, bytes):
    #     try:
    #         # Can we turn it into simple text?
    #         pre_val = value
    #         value = value.decode('utf-8')
    #         if len(value) < len(pre_val):
    #             value = pre_val
    #     except (UnicodeDecodeError, AttributeError):
    #         # Nope, leave as bytes
    #         ...

    if isinstance(value, str):
        value = value.replace("\n", "\\n")

    value = str(value)

    if len(value) > max_length:
        value = f"{value[:max_length - 3]}..."

    return value


if __name__ == "__main__":
    asyncio.run(run())
