import asyncio
from .steam_name_requestor import SteamNameRequestor
from ..common import singleton
from ..common import JsonReader
from .source_server_scanner import get_l4d2_servers_list

class ConfigType:
    IP_TAG = "IP_TAG"
    IP = "IP"
    PLAYER_INFO = "PLAYER_INFO"
    CHANNEL_ID = "CHANNEL_ID"
    LAST_PLAYER_INFO_MSG_ID = "PLAYER_INFO_MSG"

class JsonConstants:
    class PlayerInfo:
        STEAM_ID = "steamId"
        CURRENT_NAME = "currentName"
        TAG = "tag"

    playerInfo = "playerInfo"
    ip = "ip"
    playerInfoMsgId = "playerInfoMsgId"
    ipTag = "ipTag"

notFoundIpDict = {}

@singleton
class ConfigManager:
    def __init__(self, channelId):
        self.channelId = channelId

    @property
    def configName(self) -> str:
        return f"{self.channelId}.json"

    def updateOrAdd(self, ttype: ConfigType, *args):
        """
        TYPE为ip时，提供ip
        TYPE为playerInfo时，提供steamId,tag
        """
        with JsonReader(self.configName) as data:
            if ttype == ConfigType.IP: #list
                ipAddress = args[0]
                if not self._isListContainStr(data[JsonConstants.ip], ipAddress):
                    data[JsonConstants.ip].append(ipAddress)

            elif ttype == ConfigType.PLAYER_INFO:
                steamId = args[0]
                tag = args[1]
                currentName = SteamNameRequestor(steamId).getNameBySteamId()

                isPlayerExsit = self._isContainSteamId(data[JsonConstants.playerInfo], steamId)

                if isPlayerExsit:
                    self._updateInfoBySteamId(data, steamId, tag, currentName)
                else:
                    new_dict = {
                        JsonConstants.PlayerInfo.STEAM_ID: steamId,
                        JsonConstants.PlayerInfo.CURRENT_NAME: currentName,
                        JsonConstants.PlayerInfo.TAG: tag,
                    }
                    data[JsonConstants.playerInfo].append(new_dict)
            elif ttype == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                data[JsonConstants.playerInfoMsgId]=args[0]

    def delete(self, ttype: ConfigType, *args):
        with JsonReader(self.configName) as data:
            if ttype == ConfigType.IP:
                ipAddress = args[0]
                if self._isListContainStr(data[JsonConstants.ip], ipAddress):
                    data[JsonConstants.ip].remove(ipAddress)

            elif ttype == ConfigType.PLAYER_INFO:
                steamId = args[0]

                isExsit = self._isContainSteamId(data[JsonConstants.playerInfo], steamId)

                if isExsit:
                    self._delBySteamId(data[JsonConstants.playerInfo], steamId)
            elif ttype == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                data[JsonConstants.playerInfoMsgId]=""

    def query(self, ttype: ConfigType):
        with JsonReader(self.configName) as data:
            if ttype == ConfigType.IP:
                return data[JsonConstants.ip]
            elif ttype == ConfigType.PLAYER_INFO:
                return data[JsonConstants.playerInfo]
            elif ttype == ConfigType.CHANNEL_ID:
                return self.channelId
            elif ttype == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                return data[JsonConstants.playerInfoMsgId]
            elif ttype == ConfigType.IP_TAG:
                return data[JsonConstants.ipTag]

    def queryGetString(self, ttype: ConfigType):
        with JsonReader(self.configName) as data:
            res = ""
            if ttype == ConfigType.IP:
                for i in data[JsonConstants.ip]:
                    res += i + "\n"
                return res
            elif ttype == ConfigType.PLAYER_INFO:
                for ddict in data[JsonConstants.playerInfo]:
                    steamId = ddict[JsonConstants.PlayerInfo.STEAM_ID]
                    currnetName = ddict[JsonConstants.PlayerInfo.CURRENT_NAME]
                    tag = ddict[JsonConstants.PlayerInfo.TAG]
                    res += tag + " 当前名字：" + currnetName + " steamID：" + steamId + "\n"
                return res

    def getTagByCurrentName(self, currentName: str):
        with JsonReader(self.configName) as data:
            for ddict in data[JsonConstants.playerInfo]:
                if ddict[JsonConstants.PlayerInfo.CURRENT_NAME] == currentName:
                    return ddict[JsonConstants.PlayerInfo.TAG]

    def getSteamIdByCurrentName(self, currentName: str):
        with JsonReader(self.configName) as data:
            for ddict in data[JsonConstants.playerInfo]:
                if ddict[JsonConstants.PlayerInfo.CURRENT_NAME] == currentName:
                    return ddict[JsonConstants.PlayerInfo.STEAM_ID]

    async def updateAllCurrentName(self):
        steamIds = []
        with JsonReader(self.configName) as data:
            for player_info in data[JsonConstants.playerInfo]:
                steam_id = player_info[JsonConstants.PlayerInfo.STEAM_ID]
                steamIds.append(steam_id)

        loop = asyncio.get_running_loop()

        tasks = [loop.create_task(SteamNameRequestor(steamId).getNameBySteamIdAsync(loop)) for steamId in steamIds]

        tupleList = await asyncio.gather(*tasks)

        for i in tupleList:
            steamId = i[0]
            currentName = i[1]
            print(f"steamId={steamId},currentName={currentName}")
            if i[1] != "":
                self._updateInfoBySteamId(data, steamId=steamId, currentName=currentName)

    async def updateCurrentName(self, steamIds: list):
        with JsonReader(self.configName) as data:
            loop = asyncio.get_running_loop()   
            tasks = [loop.create_task(SteamNameRequestor(steamId).getNameBySteamIdAsync(loop)) for steamId in steamIds]
            tupleList = await asyncio.gather(*tasks)

            for i in tupleList:
                steamId = i[0]
                currentName = i[1]
                print(f"steamId={steamId},currentName={currentName}")
                if i[1] != "":
                    self._updateInfoBySteamId(data, steamId=steamId, currentName=currentName)

    async def updateIpList(self):
        tagList = self.query(ConfigType.IP_TAG)
        serverList = await get_l4d2_servers_list(tagList)

        if len(serverList) == 0:
            print("找不到服务器IP，可能是代理出错")
            return

        remoteIpList = []
        
        for i in serverList:
            remoteIpList.append(i[JsonConstants.ip])

        with JsonReader(self.configName) as data:
            repoIpList = data[JsonConstants.ip]

            for ip in remoteIpList:
                if ip not in repoIpList:
                    data[JsonConstants.ip].append(ip)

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

    def _isContainSteamId(self, data: list, steamId: str):
        flag = 0
        for my_dict in data:
            if my_dict[JsonConstants.PlayerInfo.STEAM_ID] == steamId:
                flag = 1
        return flag

    def _delBySteamId(self, data: list, steamId: str):
        for my_dict in data:
            if my_dict[JsonConstants.PlayerInfo.STEAM_ID] == steamId:
                data.remove(my_dict)

    def _updateInfoBySteamId(self, data: dict, steamId: str, tag: str = None, currentName: str = None):
        playInfoList = data[JsonConstants.playerInfo]
        for playerInfoDict in playInfoList:
            if playerInfoDict[JsonConstants.PlayerInfo.STEAM_ID] == steamId:
                if tag is not None:
                    playerInfoDict[JsonConstants.PlayerInfo.TAG] = tag
                if currentName is not None:
                    playerInfoDict[JsonConstants.PlayerInfo.CURRENT_NAME] = currentName


    def _isListContainStr(self, data: list, string: str):
        return string in data

if __name__ == "__main__":
    asyncio.run(ConfigManager("7613839263785067").updateAllCurrentName())
