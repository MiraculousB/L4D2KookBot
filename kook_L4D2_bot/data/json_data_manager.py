import asyncio
import json
from .steam_name_requestor import SteamNameRequestor
from ..common import singleton


class ConfigType:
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

@singleton
class ConfigManager:
    def __init__(self, channelId):
        self.channelId = channelId

    @property
    def configName(self) -> str:
        return f"{self.channelId}.json"

    def updateOrAdd(self, type: ConfigType, *args):
        """
        TYPE为ip时，提供ip
        TYPE为playerInfo时，提供steamId,tag
        """
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)
            if type == ConfigType.IP: #list
                ipAddress = args[0]
                if not self._isListContainStr(data[JsonConstants.ip], ipAddress):
                    data[JsonConstants.ip].append(ipAddress)

            elif type == ConfigType.PLAYER_INFO:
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
            elif type == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                data[JsonConstants.playerInfoMsgId]=args[0]

            self._writeJson(data)


    def delete(self, type: ConfigType, *args):
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)
            if type == ConfigType.IP:
                ipAddress = args[0]
                if self._isListContainStr(data[JsonConstants.ip], ipAddress):
                    data[JsonConstants.ip].remove(ipAddress)

            elif type == ConfigType.PLAYER_INFO:
                steamId = args[0]

                isExsit = self._isContainSteamId(data[JsonConstants.playerInfo], steamId)

                if isExsit:
                    self._delBySteamId(data[JsonConstants.playerInfo], steamId)
            elif type == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                data[JsonConstants.playerInfoMsgId]=""

            self._writeJson(data)


    def query(self, type: ConfigType):
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)
            if type == ConfigType.IP:
                return data[JsonConstants.ip]
            elif type == ConfigType.PLAYER_INFO:
                return data[JsonConstants.playerInfo]
            elif type == ConfigType.CHANNEL_ID:
                return self.channelId
            elif type == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                return data[JsonConstants.playerInfoMsgId]

    def queryGetString(self, type: ConfigType):
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)
            res = ""
            if type == ConfigType.IP:
                for i in data[JsonConstants.ip]:
                    res += i + "\n"
                return res
            elif type == ConfigType.PLAYER_INFO:
                for dict in data[JsonConstants.playerInfo]:
                    steamId = dict[JsonConstants.PlayerInfo.STEAM_ID]
                    currnetName = dict[JsonConstants.PlayerInfo.CURRENT_NAME]
                    tag = dict[JsonConstants.PlayerInfo.TAG]
                    res += tag + " 当前名字：" + currnetName + " steamID：" + steamId + "\n"
                return res

    async def updateAllCurrentName(self):
        steamIds = []
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)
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

        self._writeJson(data)

    def getTagByCurrentName(self, currentName: str):
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)
            for dict in data[JsonConstants.playerInfo]:
                if dict[JsonConstants.PlayerInfo.CURRENT_NAME] == currentName:
                    return dict[JsonConstants.PlayerInfo.TAG]
                
    def getSteamIdByCurrentName(self, currentName: str):
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)
            for dict in data[JsonConstants.playerInfo]:
                if dict[JsonConstants.PlayerInfo.CURRENT_NAME] == currentName:
                    return dict[JsonConstants.PlayerInfo.STEAM_ID]

    async def updateCurrentName(self, steamIds: list):
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)

        loop = asyncio.get_running_loop()
            
        tasks = [loop.create_task(SteamNameRequestor(steamId).getNameBySteamIdAsync(loop)) for steamId in steamIds]

        tupleList = await asyncio.gather(*tasks)

        for i in tupleList:
            steamId = i[0]
            currentName = i[1]
            print(f"steamId={steamId},currentName={currentName}")
            if i[1] != "":
                self._updateInfoBySteamId(data, steamId=steamId, currentName=currentName)

        self._writeJson(data)

    def _writeJson(self, data):
        #print("即将写入：" + str(data))
        with open(self.configName, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)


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


    def _updateInfoBySteamId(self, data: dict, steamId: str, tag: str = None,currentName: str = None):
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