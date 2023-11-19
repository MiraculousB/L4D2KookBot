import socket
from time import sleep
import asyncio
import configManager
from configManager import ConfigType
from configManager import JsonConstants
import decorator
from collections import defaultdict

class ServerInfoConstants:
    serverPlayerList = "serverPlayerList"
    sbList = "sbList"
    mapName = "mapName"
    serverName = "serverName"
    playerNum = "playerNum"
    maxPlayerNum = "maxPlayerNum"

class SourceServerConstants:
    player_info_request = "FF FF FF FF 55 FF FF FF FF"
    player_info_request2 = "FF FF FF FF 55"
    server_info_request = "FF FF FF FF 54 53 6F 75 72 63 65 20 45 6E 67 69 6E 65 20 51 75 65 72 79 00"

class QueryType:
    PLAYER_INFO = "PLAYER_INFO"
    SERVER_INFO = "SERVER_INFO"

cacheServerInfo = defaultdict(dict)

async def query(isQueryByAutoRun, queryType: QueryType):
    _init()
    res = defaultdict(dict)
    await configManager.updateAllCurrentName()

    async def challengeCallback(responeData: bytes, targetAddress: str, queryType: QueryType):
        challenge = responeData[5:9]
        if queryType == QueryType.PLAYER_INFO:
            header = bytes.fromhex(SourceServerConstants.player_info_request2)
            await send_with_retry(header + challenge, targetAddress, queryType, serverDataCallback)
        elif queryType == QueryType.SERVER_INFO:
            header = bytes.fromhex(SourceServerConstants.server_info_request)
            await send_with_retry(header + challenge, targetAddress, queryType, serverDataCallback)

    async def serverDataCallback(responeData: bytes, targetAddress: str, queryType: QueryType):
        if queryType == QueryType.PLAYER_INFO:
            sbList,serverPlayerList = prasePlayerInfo(responeData)
            if len(serverPlayerList) != 0:
                res[targetAddress][ServerInfoConstants.serverPlayerList] = serverPlayerList
            if len(sbList) != 0:
                tagList = []
                for i in sbList:
                    tagList.append(configManager.getTagByCurrentName(i))
                res[targetAddress][ServerInfoConstants.sbList] = tagList
        elif queryType == QueryType.SERVER_INFO:
            serverName,mapName = praseServerInfo(responeData)
            cacheServerInfo[targetAddress][ServerInfoConstants.mapName] = mapName
            cacheServerInfo[targetAddress][ServerInfoConstants.serverName] = serverName
        


    if queryType == QueryType.SERVER_INFO:
        hex_string = SourceServerConstants.server_info_request
    elif queryType == QueryType.PLAYER_INFO:
        hex_string = SourceServerConstants.player_info_request
    
    request_data = bytes.fromhex(hex_string)

    task_list = []

    for ip in ipList:
        if isQueryByAutoRun:
            sleep(0.1)
        if queryType==QueryType.SERVER_INFO and ip not in cacheServerInfo:
            print("正在搜索：", ip)
            # 添加任务到任务列表
            task_list.append(
                send_with_retry(request_data, ip, queryType, callback=challengeCallback)
            )
        elif queryType==QueryType.PLAYER_INFO:
            print("正在搜索：", ip)
            # 添加任务到任务列表
            task_list.append(
                send_with_retry(request_data, ip, queryType, callback=challengeCallback)
            )

    # 等待任务列表中的所有任务完成
    await asyncio.gather(*task_list)
    if queryType==QueryType.SERVER_INFO:
        return cacheServerInfo
    elif queryType==QueryType.PLAYER_INFO:
        return res


async def send_with_retry(
    message: bytes, targetAddress: str, queryType: QueryType, callback=None, max_retries=3, 
):
    for retry in range(max_retries):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # UDP
            ip = targetAddress.split(":")[0]
            port = int(targetAddress.split(":")[1])

            sock.sendto(message, (ip, port))
            sock.settimeout(0.5)

            loop = asyncio.get_event_loop()
            data, sender_address = await loop.run_in_executor(None, sock.recvfrom, 4096)

            #print(f"Received response: {data.hex()} from {sender_address}")

            if callback is not None:
                await callback(data, targetAddress, queryType)
            break
        except socket.timeout:
            if retry == 2:
                print(targetAddress, "查询失败")

    sock.close()


def prasePlayerInfo(data: bytes):
    serverPlayerList = []
    resultList = []
    playerNum = data[5:6]
    i = 6
    while i < len(data):
        strStart = i
        strEnd = data[i + 1 :].find(b"\x00") + i + 1
        i = strEnd + 9
        utf8_string = data[strStart + 1 : strEnd].decode("utf-8", errors="replace")
        serverPlayerList.append(utf8_string)
    for i in playerNameList:
        if i in serverPlayerList:
            resultList.append(i)
    #print("玩家人数：", playerNum.hex())
    #print("追杀者：",playerNameList)
    #print("服务器人员：",serverPlayerList)
    return resultList,serverPlayerList

def praseServerInfo(data: bytes):
    serverNameStart = data.find(b"\x49") + 2 
    serverNameEnd = data.find(b"\x00")
    serverName = data[serverNameStart: serverNameEnd].decode("utf-8", errors="replace")

    mapNameStart = serverNameEnd + 1
    mapNameEnd = data[mapNameStart:].find(b"\x00") + mapNameStart
    mapName = data[mapNameStart: mapNameEnd].decode("utf-8", errors="replace")

    return serverName,mapName

def _init():
    global playerNameList
    global ipList

    playerNameList = []
    ipList = []
    ipList.extend(configManager.query(ConfigType.IP)) 
    for dict in configManager.query(ConfigType.PLAYER_INFO):
        playerNameList.append(dict[JsonConstants.PlayerInfo.CURRENT_NAME]) 

if __name__ == "__main__":
    asyncio.run(query(False, QueryType.SERVER_INFO)) 