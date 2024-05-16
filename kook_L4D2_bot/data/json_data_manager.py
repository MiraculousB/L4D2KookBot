import os
import asyncio
from .steam_name_requestor import SteamNameRequestor
from ..common import singleton
from ..common import JsonReader
from .source_server_scanner import SourceServerScanner

class ConfigType:
    #channel_private
    PLAYER_TAG_INFO = "PLAYER_INFO"
    LAST_PLAYER_INFO_MSG_ID = "PLAYER_INFO_MSG"
    CHANNEL_ID = "CHANNEL_ID"

    #public
    IP_TAG = "IP_TAG"
    IP = "IP"
    PLAYER_NAME_INFO = "PLAYER_NAME_INFO"
    GUILD = "GUILD"
    BOT_ID = "BOT_ID"

    #config
    BOT_TOKEN = "BOT_TOKEN"
    STEAM_API_KEY = "STEAM_API_KEY"
    SERVER_BASE_URL = "SERVER_BASE_URL"

class JsonFieldConstants:
    #channel_private
    class PlayerInfo:
        STEAM_ID = "steamId"
        CURRENT_NAME = "currentName"
        TAG = "tag"
    playerInfo = "playerInfo"
    playerInfoMsgId = "playerInfoMsgId"
    channelId = "channelId"

    #public
    ipList = "ip"
    ipTagList = "ipTag"
    guildList = "guild"
    playerNameList = "playerInfo"
    botId = "bot_id"

    #config
    botToken = "bot_token"
    steamKey = "steam_api_key"
    serverBaseUrl = "server_base_url"

class JsonConstants:
    PUBLIC_DATA = "public_data"

notFoundIpDict = {}

class ConfigManager:
    def __init__(self, configName = JsonConstants.PUBLIC_DATA):
        self.configName = configName

    def updateOrAdd(self, ttype: ConfigType, *args):
        """
        TYPE为ip时，提供ip
        TYPE为playerInfo时，提供steamId,tag
        """
        with JsonReader(self.configName, isLock=True) as privateData:
            if ttype == ConfigType.IP: #true
                ipAddress = args[0]
                if ipAddress not in privateData[JsonFieldConstants.ipList]:
                    privateData[JsonFieldConstants.ipList].append(ipAddress)

            elif ttype == ConfigType.PLAYER_TAG_INFO: 
                steamId = args[0]
                tag = args[1]
                currentName = SteamNameRequestor(steamId).getNameBySteamId()

                isPlayerExsit = self.isContainSteamId(privateData[JsonFieldConstants.playerInfo], steamId)
                if isPlayerExsit:
                    self._updateTagBySteamId(privateData,steamId, tag)
                else:
                    self._addTagBySteamId(privateData,steamId, tag)

                with JsonReader(JsonConstants.PUBLIC_DATA, isLock=True) as publicData:
                    isPlayerExsit = self.isContainSteamId(publicData[JsonFieldConstants.playerInfo], steamId)
                    if isPlayerExsit:
                        self._updateCurrentNameBySteamId(publicData, steamId, currentName)
                    else:
                        self._addCurrentNameBySteamId(publicData, steamId, currentName)

                
            elif ttype == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                privateData[JsonFieldConstants.playerInfoMsgId]=args[0]
            elif ttype == ConfigType.BOT_ID:
                privateData[JsonFieldConstants.botId]=args[0]
            elif ttype == ConfigType.CHANNEL_ID:
                privateData[JsonFieldConstants.channelId]=args[0]
            elif ttype == ConfigType.GUILD:
                if args[0] not in privateData[JsonFieldConstants.guildList]:
                    privateData[JsonFieldConstants.guildList].append(args[0])

    def delete(self, ttype: ConfigType, *args):
        with JsonReader(self.configName, isLock=True) as data:
            if ttype == ConfigType.PLAYER_TAG_INFO:
                steamId = args[0]
                isExsit = self.isContainSteamId(data[JsonFieldConstants.playerInfo], steamId)
                if isExsit:
                    self._delPlayerInfoBySteamId(data[JsonFieldConstants.playerInfo], steamId)

                # check if other guild exist steamId
                guild_id_list = ConfigManager().query(ConfigType.GUILD)
                for id in guild_id_list:
                    with JsonReader(id) as data:
                        if self.isContainSteamId(data[JsonFieldConstants.playerInfo], steamId):
                            return

                # delete steamId at pubData if not found steamId
                with JsonReader(JsonConstants.PUBLIC_DATA, isLock=True) as pubData:
                    self._delPlayerInfoBySteamId(pubData[JsonFieldConstants.playerInfo], steamId)

            if ttype == ConfigType.GUILD:
                if args[0] in data[JsonFieldConstants.guildList]:
                    data[JsonFieldConstants.guildList].remove(args[0])

    def query(self, ttype: ConfigType):
        with JsonReader(self.configName) as data:
            if ttype == ConfigType.IP:
                return data[JsonFieldConstants.ipList]
            elif ttype == ConfigType.IP_TAG:
                return data[JsonFieldConstants.ipTagList]
            elif ttype == ConfigType.GUILD:
                return data[JsonFieldConstants.guildList]
            elif ttype == ConfigType.PLAYER_NAME_INFO:
                return data[JsonFieldConstants.playerInfo]
            elif ttype == ConfigType.BOT_ID:
                return data[JsonFieldConstants.botId]
            elif ttype == ConfigType.BOT_TOKEN:
                return data[JsonFieldConstants.botToken]
            elif ttype == ConfigType.STEAM_API_KEY:
                return data[JsonFieldConstants.steamKey]
            
            elif ttype == ConfigType.PLAYER_TAG_INFO:
                return data[JsonFieldConstants.playerInfo]
            elif ttype == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                return data[JsonFieldConstants.playerInfoMsgId]
            elif ttype == ConfigType.CHANNEL_ID:
                return data[JsonFieldConstants.channelId]
            elif ttype == ConfigType.SERVER_BASE_URL:
                return data[JsonFieldConstants.serverBaseUrl]

    def queryGetString(self, ttype: ConfigType):
        res = ""
        if ttype == ConfigType.IP:
            with JsonReader(JsonConstants.PUBLIC_DATA) as data:
                for i in data[JsonFieldConstants.ipList]:
                    res += i + "\n"
                return res
        elif ttype == ConfigType.PLAYER_TAG_INFO:
            with JsonReader(self.configName) as data:
                for ddict in data[JsonFieldConstants.playerInfo]:
                    steamId = ddict[JsonFieldConstants.PlayerInfo.STEAM_ID]
                    tag = ddict[JsonFieldConstants.PlayerInfo.TAG]
                    currnetName = self.getCurrentNameBySteamId(steamId)
                    res += tag + " 当前名字：" + currnetName + " steamID：" + steamId + "\n"
                return res

    def getCurrentNameBySteamId(self, steamId: str):
        with JsonReader(JsonConstants.PUBLIC_DATA) as data:
            for ddict in data[JsonFieldConstants.playerInfo]:
                if ddict[JsonFieldConstants.PlayerInfo.STEAM_ID] == steamId:
                    return ddict[JsonFieldConstants.PlayerInfo.CURRENT_NAME]

    def getTagByCurrentName(self, currentName: str):
        steamId = self.getSteamIdByCurrentName(currentName)
        return self.getTagBySteamId(steamId)

    def getSteamIdByCurrentName(self, currentName: str):
        with JsonReader(JsonConstants.PUBLIC_DATA) as data:
            for ddict in data[JsonFieldConstants.playerInfo]:
                if ddict[JsonFieldConstants.PlayerInfo.CURRENT_NAME] == currentName:
                    return ddict[JsonFieldConstants.PlayerInfo.STEAM_ID]

    def getTagBySteamId(self, steamId: str):
        with JsonReader(self.configName) as data:
            for ddict in data[JsonFieldConstants.playerInfo]:
                if ddict[JsonFieldConstants.PlayerInfo.STEAM_ID] == steamId:
                    return ddict[JsonFieldConstants.PlayerInfo.TAG]

    async def updateAllCurrentName(self):
        steamIds = []
        with JsonReader(JsonConstants.PUBLIC_DATA) as data:
            for player_info in data[JsonFieldConstants.playerInfo]:
                steam_id = player_info[JsonFieldConstants.PlayerInfo.STEAM_ID]
                steamIds.append(steam_id)
            
        await self.updateCurrentName(steamIds)

    async def updateCurrentName(self, steamIds: list):
        loop = asyncio.get_running_loop()   
        tasks = [loop.create_task(SteamNameRequestor(steamId).getNameBySteamIdAsync(loop)) for steamId in steamIds]
        tupleList = await asyncio.gather(*tasks)

        for i in tupleList:
            steamId = i[0]
            currentName = i[1]
            print(f"steamId={steamId},currentName={currentName}")
            if currentName != "":
                with JsonReader(JsonConstants.PUBLIC_DATA, isLock=True) as data:
                    self._updateCurrentNameBySteamId(data, steamId, currentName)

    async def updateIpList(self):
        tagList = self.query(ConfigType.IP_TAG)
        serverList = await SourceServerScanner(ConfigManager().query(ConfigType.STEAM_API_KEY)).get_l4d2_servers_list(tagList)

        if len(serverList) == 0:
            print("找不到服务器IP，可能是代理出错")
            return

        remoteIpList = []
        
        for i in serverList:
            remoteIpList.append(i[JsonFieldConstants.ipList])

        with JsonReader(JsonConstants.PUBLIC_DATA, isLock=True) as data:
            repoIpList = data[JsonFieldConstants.ipList]

            for ip in remoteIpList:
                if ip not in repoIpList:
                    data[JsonFieldConstants.ipList].append(ip)

            for ip in repoIpList:
                if ip not in remoteIpList:
                    if ip not in notFoundIpDict:
                        notFoundIpDict[ip] = 1
                    else:
                        notFoundIpDict[ip] += 1
                    print(f"查询到{ip}没有在本地库中，已记录{notFoundIpDict[ip]}次")
                    
                    if notFoundIpDict[ip] >=5:
                        data['ip'].remove(ip)
                        print(f"记录到{ip}未找到超过5次，从本地数据中删除")
                else:
                    notFoundIpDict[ip] = 0

    def isContainSteamId(self, playerInfoList: list, steamId: str):
        flag = 0
        for my_dict in playerInfoList:
            if my_dict[JsonFieldConstants.PlayerInfo.STEAM_ID] == steamId:
                flag = 1
        return flag

    def _delPlayerInfoBySteamId(self, playerInfoList: list, steamId: str):
        for playerInfoDict in playerInfoList:
            if playerInfoDict[JsonFieldConstants.PlayerInfo.STEAM_ID] == steamId:
                playerInfoList.remove(playerInfoDict)

    def _updateTagBySteamId(self, data, steamId: str, tag: str):
        for playerInfoDict in data[JsonFieldConstants.playerInfo]:
            if playerInfoDict[JsonFieldConstants.PlayerInfo.STEAM_ID] == steamId:
                    playerInfoDict[JsonFieldConstants.PlayerInfo.TAG] = tag

    def _addTagBySteamId(self, data, steamId: str, tag: str):
        new_dict = {
            JsonFieldConstants.PlayerInfo.STEAM_ID: steamId,
            JsonFieldConstants.PlayerInfo.TAG: tag
        }
        data[JsonFieldConstants.playerInfo].append(new_dict)
    
    def _updateCurrentNameBySteamId(self, data, steamId: str, currentName: str):
        for playerInfoDict in data[JsonFieldConstants.playerInfo]:
            if playerInfoDict[JsonFieldConstants.PlayerInfo.STEAM_ID] == steamId:
                    playerInfoDict[JsonFieldConstants.PlayerInfo.CURRENT_NAME] = currentName
    
    def _addCurrentNameBySteamId(self, data, steamId: str, currentName: str):
        new_dict = {
            JsonFieldConstants.PlayerInfo.STEAM_ID: steamId,
            JsonFieldConstants.PlayerInfo.CURRENT_NAME: currentName
        }
        data[JsonFieldConstants.playerInfo].append(new_dict)
