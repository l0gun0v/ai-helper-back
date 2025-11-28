import app.tools.pools as pools_tools
import app.tools.network as network_tools
import app.tools.dex as dex_tools
import app.tools.info as info_tools
import app.tools.stake as stake_tools
import app.tools.embedding as embedding_tools

import json


def make_call(call, user):
    print(call)
    if call["name"] == "get_embedding":
        return embedding_tools.do(**json.loads(call['arguments']))
    else:
        return "Unsupported command"
