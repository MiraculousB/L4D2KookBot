import socket
from time import sleep
import asyncio
from collections import defaultdict
from .json_data_manager import *
import time

cacheServerInfo = defaultdict(dict)
recentlyActiveSteamId = defaultdict(dict)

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

class SourceServerScraper:
    def init(self):
        self.playerNameList = []
        self.ipList = []
        self.ipList.extend(ConfigManager().query(ConfigType.IP)) 
        for dict in ConfigManager().query(ConfigType.PLAYER_NAME_INFO):
            self.playerNameList.append(dict[JsonFieldConstants.PlayerInfo.CURRENT_NAME]) 

    async def query(self, queryType: QueryType):
        res = defaultdict(dict)
        self.init()

        async def challengeCallback(responeData: bytes, targetAddress: str, queryType: QueryType):
            challenge = responeData[5:9]
            if queryType == QueryType.PLAYER_INFO:
                header = bytes.fromhex(SourceServerConstants.player_info_request2)
                await self.send_with_retry(header + challenge, targetAddress, queryType, serverDataCallback)
            elif queryType == QueryType.SERVER_INFO:
                header = bytes.fromhex(SourceServerConstants.server_info_request)
                await self.send_with_retry(header + challenge, targetAddress, queryType, serverDataCallback)

        async def serverDataCallback(responeData: bytes, targetAddress: str, queryType: QueryType):
            if queryType == QueryType.PLAYER_INFO:
                if responeData is not None:
                    res[targetAddress] = {}
                sbList,serverPlayerList = self.prasePlayerInfo(responeData)
                if len(serverPlayerList) != 0:
                    if ServerInfoConstants.serverName in cacheServerInfo[targetAddress]:
                        logServerName = cacheServerInfo[targetAddress][ServerInfoConstants.serverName]
                    else:
                        logServerName = "UNKNOWN"
                    print(f"服务器IP：{targetAddress}，服务器名称：{logServerName}\n存在玩家：{serverPlayerList}\n")
                    res[targetAddress][ServerInfoConstants.serverPlayerList] = serverPlayerList
                if len(sbList) != 0:
                    foundNameList = []
                    for i in sbList:
                        foundNameList.append(i)
                        steamId = ConfigManager().getSteamIdByCurrentName(i)
                        if steamId is not None:
                            recentlyActiveSteamId[steamId] = time.time()
                    res[targetAddress][ServerInfoConstants.sbList] = foundNameList
            elif queryType == QueryType.SERVER_INFO:
                serverName,mapName = self.praseServerInfo(responeData)
                cacheServerInfo[targetAddress][ServerInfoConstants.mapName] = mapName
                cacheServerInfo[targetAddress][ServerInfoConstants.serverName] = serverName
            


        if queryType == QueryType.SERVER_INFO:
            hex_string = SourceServerConstants.server_info_request
        elif queryType == QueryType.PLAYER_INFO:
            await self.updateRecentlyActivePlayerNames()
            hex_string = SourceServerConstants.player_info_request
        
        request_data = bytes.fromhex(hex_string)

        task_list = []

        for ip in self.ipList:
            if queryType==QueryType.SERVER_INFO and ip not in cacheServerInfo:
                await asyncio.sleep(0.2)
                print("正在搜索：", ip)
                task_list.append(
                    self.send_with_retry(request_data, ip, queryType, callback=challengeCallback)
                )
            elif queryType==QueryType.PLAYER_INFO:
                await asyncio.sleep(0.2)
                print("正在搜索：", ip)
                task_list.append(
                    self.send_with_retry(request_data, ip, queryType, callback=challengeCallback)
                )

        # 等待任务列表中的所有任务完成
        await asyncio.gather(*task_list)
        if queryType==QueryType.SERVER_INFO:
            return cacheServerInfo
        elif queryType==QueryType.PLAYER_INFO:
            return res


    async def send_with_retry(
        self, message: bytes, targetAddress: str, queryType: QueryType, callback=None, max_retries=3, 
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

    def prasePlayerInfo(self, data: bytes):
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
        for i in self.playerNameList:
            if i in serverPlayerList:
                resultList.append(i)
            if "(S)"+i in serverPlayerList:
                resultList.append(i)
        #print("玩家人数：", playerNum.hex())
        #print("追杀者：",playerNameList)
        #print("服务器人员：",serverPlayerList)
        return resultList,serverPlayerList

    def praseServerInfo(self, data: bytes):
        serverNameStart = data.find(b"\x49") + 2 
        serverNameEnd = data.find(b"\x00")
        serverName = data[serverNameStart: serverNameEnd].decode("utf-8", errors="replace")

        mapNameStart = serverNameEnd + 1
        mapNameEnd = data[mapNameStart:].find(b"\x00") + mapNameStart
        mapName = data[mapNameStart: mapNameEnd].decode("utf-8", errors="replace")

        return serverName,mapName
    
    async def updateRecentlyActivePlayerNames(self):
        one_hour_ago = time.time() - 3600
        activeSteamIds = {steam_id for steam_id, timestamp in recentlyActiveSteamId.items() if timestamp >= one_hour_ago}
        print("最近活跃steamId：",str(activeSteamIds))
        await ConfigManager().updateCurrentName(activeSteamIds)

if __name__ == "__main__":
    pass
    #asyncio.run(query(False, QueryType.SERVER_INFO)) 