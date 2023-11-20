from decorator import singleton
import asyncio
import json
from steam_name_Requestor import SteamNameRequestor


class ConfigType:
    IP = "IP"
    PLAYER_INFO = "PLAYER_INFO"
    CHANNEL_ID = "CHANNEL_ID"
    LAST_PLAYER_INFO_MSG_ID = "PLAYER_INFO_MSG"
    BOT_TOKEN = "BOT_TOKEN"

class JsonConstants:
    class PlayerInfo:
        STEAM_ID = "steamId"
        CURRENT_NAME = "currentName"
        TAG = "tag"

    playerInfo = "playerInfo"
    ip = "ip"
    channelId = "channelId"
    playerInfoMsgId = "playerInfoMsgId"
    botToken = "botToken"

@singleton
class ConfigManager:
    def __init__(self,channelId):
        self.configName = f".\{channelId}.json"

    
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
                    self._updateInfoBySteamId(data[JsonConstants.playerInfo], steamId, tag, currentName)
                else:
                    
                    new_dict = {
                        JsonConstants.PlayerInfo.STEAM_ID: steamId,
                        JsonConstants.PlayerInfo.CURRENT_NAME: currentName,
                        JsonConstants.PlayerInfo.TAG: tag,
                    }
                    data[JsonConstants.playerInfo].append(new_dict)
            elif type == ConfigType.CHANNEL_ID:
                data[JsonConstants.channelId]=args[0]
            elif type == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                data[JsonConstants.playerInfoMsgId]=args[0]
            elif type == ConfigType.BOT_TOKEN:
                data[JsonConstants.botToken]=args[0]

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
            elif type == ConfigType.CHANNEL_ID:
                data[JsonConstants.channelId]=""
            elif type == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                data[JsonConstants.playerInfoMsgId]=""
            elif type == ConfigType.BOT_TOKEN:
                data[JsonConstants.botToken]=""

            self._writeJson(data)


    def query(self, type: ConfigType):
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)
            if type == ConfigType.IP:
                return data[JsonConstants.ip]
            elif type == ConfigType.PLAYER_INFO:
                return data[JsonConstants.playerInfo]
            elif type == ConfigType.CHANNEL_ID:
                return data[JsonConstants.channelId]
            elif type == ConfigType.LAST_PLAYER_INFO_MSG_ID:
                return data[JsonConstants.playerInfoMsgId]
            elif type == ConfigType.BOT_TOKEN:
                return data[JsonConstants.botToken]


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

        tasks = [SteamNameRequestor(steamId).getNameBySteamIdAsync() for steamId in steamIds]
        currentNames = await asyncio.gather(*tasks)

        for i, currentName in enumerate(currentNames):
            if currentName != "":
                data[JsonConstants.playerInfo][i][JsonConstants.PlayerInfo.CURRENT_NAME] = currentName

        self._writeJson(data)

    def getTagByCurrentName(self, currentName: str):
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)
            for dict in data[JsonConstants.playerInfo]:
                if dict[JsonConstants.PlayerInfo.CURRENT_NAME] == currentName:
                    return dict[JsonConstants.PlayerInfo.TAG]

    def updateCurrentName(self, steamId: str):
        with open(self.configName, "r", encoding="utf-8") as f:
            data = json.load(f)
            for dict in data[JsonConstants.playerInfo]:
                if dict[JsonConstants.PlayerInfo.STEAM_ID] == steamId:
                    currentName = SteamNameRequestor(dict[JsonConstants.PlayerInfo.STEAM_ID]).getNameBySteamId()
                    dict[JsonConstants.PlayerInfo.CURRENT_NAME] = currentName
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


    def _updateInfoBySteamId(self, data: list, steamId: str, tag: str,currentName: str):
        for my_dict in data:
            if my_dict[JsonConstants.PlayerInfo.STEAM_ID] == steamId:
                my_dict[JsonConstants.PlayerInfo.TAG] = tag
                my_dict[JsonConstants.PlayerInfo.CURRENT_NAME] = currentName


    def _isListContainStr(self, data: list, string: str):
        return string in data

if __name__ == "__main__":
    pass