# -*- coding: utf-8 -*-
"""
This is the web app for monitoring the blockchain
"""
import asyncio

import aiostream
import streamlit as st
from google.protobuf import message
from google.protobuf.message import Message
from tendermint.abci.types_pb2 import Event

import nistblockchain
from mitreblockchain.client.httpclient import RecordLocation
from mitreblockchain.client.wsclient import TendermintWebsocketClient
from mitreblockchain.types_mitre_pb2 import Account
from nistblockchain.types_nist_pb2 import TraceabilityRecordJsonWrapper
from webfastapi import data


async def run():
    st.set_page_config(page_title="Live Stream of Blockchain")

    # rest_client = TendermintHttpClient()
    # ws_client = TendermintWebsocketClient()
    st.header("Live Stream of Blockchain")

    count = 0
    while True:
        try:
            # async with ws_client:
            max_count = 0

            # if max_count > 0:
            #     print(f"Will abort after {max_count} new objects to illustrate how to do that.")
            # else:
            #     print(f"Running continuously....")
            async def _gen_acct():
                _ws_client = TendermintWebsocketClient()
                _ws_client.add_protobuf_module(nistblockchain.types_nist_pb2)
                print(f"Subscribing to Account events...")
                async with _ws_client:
                    async for resp in _ws_client.subscribe_AddAccount_iter():
                        print(f"AddAccount {resp}")
                        yield resp

            async def _gen_obj():
                _ws_client = TendermintWebsocketClient()
                _ws_client.add_protobuf_module(nistblockchain.types_nist_pb2)
                print(f"Subscribing to AddObject events...")
                async with _ws_client:
                    async for resp in _ws_client.subscribe_AddObject_iter():
                        print(f"AddObject: {resp}")
                        yield resp

            combine = aiostream.stream.merge(_gen_acct(), _gen_obj())
            async with combine.stream() as streamer:
                async for resp in streamer:
                    print(f"RESP: {resp}")
                    count += 1

                    # Interesting note - the websocket gets word of the transaction before the
                    # transaction is completed, or something, meaning that if you try to immediately
                    # fetch the transaction, it will fail. You have to delay a "moment" and then
                    # fetch the transaction (if you want it).
                    # immediate_resp = await self.http_client.get_object(resp.tx_hash_str)
                    # print(f"Immediate fetch success: {immediate_resp.success}")
                    # if not immediate_resp.success:
                    #     await asyncio.sleep(0.1)
                    #     delayed_resp = await self.http_client.get_object(resp.tx_hash_str)
                    #     print(f"Delayed fetch success: {delayed_resp.success}")

                    record_location: RecordLocation = resp.data
                    added_obj = record_location.record
                    with st.expander(f"Transaction type: {record_location.transaction.dataType}"):

                        if isinstance(added_obj, TraceabilityRecordJsonWrapper):
                            rec = data.TraceabilityRecord.model_validate_json(added_obj.json)
                            st.json(rec)

                        # elif isinstance(added_obj, FileRecord):
                        #     rec: FileRecord = added_obj
                        #     with st.expander(f"{added_obj.__class__.__name__}: {rec.fileName}"):
                        #         st.write(added_obj)
                        #
                        # elif isinstance(added_obj, Publish):
                        #     rec: Publish = added_obj
                        #     with st.expander(f"{added_obj.__class__.__name__}: {rec.pocOrganization}: {rec.fileName}"):
                        #         st.write(added_obj)
                        #
                        # elif isinstance(added_obj, Retrieve):
                        #     rec: Retrieve = added_obj
                        #     with st.expander(f"{added_obj.__class__.__name__}: {rec.pocName}"):
                        #         st.write(added_obj)
                        #
                        # elif isinstance(added_obj, DataDerivation):
                        #     rec: DataDerivation = added_obj
                        #     with st.expander(f"{added_obj.__class__.__name__}: {rec.activity}"):
                        #         st.write(added_obj)

                        elif isinstance(added_obj, Account):
                            rec: Account = added_obj
                            with st.expander(f"Account Added: {rec.userId}"):
                                st.write(f"User ID: {rec.userId}")
                                st.write(f"Public Key: {rec.pubkey.hex().upper()}")

                        else:
                            # with st.expander(f"{added_obj.__class__.__name__}"):
                            st.write(added_obj)

            # If we had some mechanism to break out of the for loop, we would want to unsubscribe afterward
            # await ws_client.unsubscribe_AddObject_iter()
        except Exception as ex:
            st.write(f"Exception: {ex}")
            raise ex
            await asyncio.sleep(3)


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


from asyncio import FIRST_COMPLETED, Task, create_task, wait
from typing import AsyncIterable, AsyncIterator, Collection, TypeVar

_T = TypeVar("_T")


async def _await_next(iterator: AsyncIterator[_T]) -> _T:
    return await iterator.__anext__()


def _as_task(iterator: AsyncIterator[_T]) -> Task[_T]:
    return create_task(_await_next(iterator))


async def merge_iterators(iterators: Collection[AsyncIterator[_T]]) -> AsyncIterable[_T]:
    next_tasks = {iterator: _as_task(iterator) for iterator in iterators}
    while next_tasks:
        done, _ = await wait(next_tasks.values(), return_when=FIRST_COMPLETED)
        for task in done:
            iterator = next(it for it, t in next_tasks.items() if t == task)
            try:
                yield task.result()
            except StopAsyncIteration:
                del next_tasks[iterator]
            except Exception:
                pass
            else:
                next_tasks[iterator] = _as_task(iterator)


if __name__ == "__main__":
    asyncio.run(run())
