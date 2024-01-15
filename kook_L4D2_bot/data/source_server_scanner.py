import asyncio
import requests


class ServerInfo:
    def __init__(self, ip, steamId, name, playerNum, maxPlayer, map) -> None:
        self.ip = ip
        self.steamId = steamId
        self.name = name
        self.playerNum = playerNum
        self.maxPlayer = maxPlayer
        self.map = map


async def get_l4d2_servers_list(nameList: list[str]):
    serverList = []
    futures = []
    loop = asyncio.get_event_loop()

    for name in nameList:
        futures.append(loop.run_in_executor(None, get_l4d2_server, name))
    await asyncio.gather(*futures)

    for i in futures:
        if len(i.result()) != 0:
            serverList.extend(i.result())

    return serverList


def get_l4d2_server(name: str):
    serverList = []
    steam_api_url = 'https://api.steampowered.com/IGameServersService/GetServerList/v1/'
    params = {
        'filter': f"\\appid\\550\\name_match\\*{name}*",
        'limit': 100,
        'key': '5FF1B0DF4F3F2D99A68DF33BA8DE0152'
    }
    maxRetry = 3
    for i in range(0, maxRetry):
        try:
            response = requests.get(steam_api_url, params=params, timeout=5)
            if response.status_code == 200:
                data = response.json()
                if 'servers' in data['response']:
                    for i in data['response']['servers']:
                        ip = i['addr']
                        serverSteamId = i['steamid']
                        serverName = i['name']
                        serverPlayerNum = i['players']
                        serverMaxPlayerNum = i['max_players']
                        map = i['map']

                        serverInfo = ServerInfo(
                            ip, serverSteamId, serverName, serverPlayerNum, serverMaxPlayerNum, map)
                        serverList.append(vars(serverInfo))

                        print(vars(serverInfo))
                print(f"查询{name}成功")
                break
        except Exception as e:
            if (i < 3):
                print(f"查询{name}出现异常{e},重试第{i+1}次")
            else:
                print(f"查询{name}3次失败")

    return serverList


if __name__ == "__main__":
    asyncio.run(get_l4d2_servers_list([
        "FK",
        "大米",
        "Sky",
        "专业对抗",
        "萌新对抗"
    ]))
