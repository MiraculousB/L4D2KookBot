import re
import asyncio
import requests
import traceback
import json
from .common import printRes, singleton, kook_exec
from .data import ConfigManager,ConfigType
from .constant import Bot_Constants
from .kook_button import *
from datetime import datetime

@singleton
class KookApiClient:
    BASE_URL = "https://www.kookapp.cn"
    DELETE_MSG_URL = BASE_URL + "/api/v3/message/delete"
    UPDATE_MSG_URL = BASE_URL + "/api/v3/message/update"
    GET_MSG_LIST_URL = BASE_URL + "/api/v3/message/list"
    SEND_MSG_URL = BASE_URL + "/api/v3/message/create"

    def __init__(self, botToken):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Authorization": "Bot " + botToken,
            "Content-type": "application/json",
        }

    @printRes
    def deleteMsg(self, msgId: str):
        url = self.DELETE_MSG_URL
        postData = {"msg_id": msgId}
        print(f"删除消息：{postData}")

        response = requests.post(url, headers=self.headers, data=json.dumps(postData), timeout=2)
        jsonData = json.loads(response.text)

        return jsonData

    def getMsgList(self, channelId: str):
        url = self.GET_MSG_LIST_URL
        url += "?target_id=" + channelId
        url += "?page_size=" + "10"

        response = requests.get(url, headers=self.headers, timeout=2)
        jsonData = json.loads(response.text)

        return jsonData

    @printRes
    def updateMsg(self, msgId: str, newContent: str):
        url = self.UPDATE_MSG_URL
        postData = {"msg_id": msgId, "content": newContent}
        #print(f"更新消息：{postData}")

        response = requests.post(url, headers=self.headers, data=json.dumps(postData), timeout=2)
        jsonData = json.loads(response.text)

        return jsonData

    @printRes
    def sendMdMsg(self, content: str, channelId: str):
        url = self.SEND_MSG_URL
        postData = {
            "target_id": channelId,
            "content": content,
            "type" : 9
        }
        #print(f"发送消息：{content}")

        response = requests.post(url, headers=self.headers, data=json.dumps(postData), timeout=2)
        jsonData = json.loads(response.text)

        return jsonData
    
    @printRes
    def sendCardMsg(self, content: str, channelId: str):
        url = self.SEND_MSG_URL
        postData = {
            "target_id": channelId,
            "content": content,
            "type" : 10
        }
        #print(f"发送消息：{content}")

        response = requests.post(url, headers=self.headers, data=json.dumps(postData), timeout=2)
        jsonData = json.loads(response.text)

        return jsonData

class KookService:
    async def updateAllServerPlayerMsg(self, msgDict: dict):
        try:
            loop = asyncio.get_event_loop()
            tasks = [loop.run_in_executor(kook_exec, self.updateServerPlayerMsg, guildId, serverInfoContent) for guildId, serverInfoContent in msgDict.items()]
            await asyncio.gather(*tasks)
        except Exception as e:
            traceback.print_exc()
    
    def updateServerPlayerMsg(self, guildId: str, serverInfoContent: str):
        try:
            print(f"更新消息：{guildId}")
            client = KookApiClient()
            channelId = ConfigManager(guildId).query(ConfigType.CHANNEL_ID)
            cardMsg = self._getCardMessageContent(guildId, serverInfoContent)
            try:
                lastestMsgId = client.getMsgList(channelId)["data"]["items"][-1]["id"]
            except Exception as e:
                lastestMsgId = None
            lastPlayerInfoMsgId = ConfigManager(guildId).query(ConfigType.LAST_PLAYER_INFO_MSG_ID)

            if lastestMsgId != lastPlayerInfoMsgId:
                client.deleteMsg(lastPlayerInfoMsgId)
                newMsgId = client.sendCardMsg(cardMsg, channelId)["data"]["msg_id"]
                ConfigManager(guildId).updateOrAdd(ConfigType.LAST_PLAYER_INFO_MSG_ID, newMsgId)
            else:
                client.updateMsg(lastPlayerInfoMsgId, cardMsg)
        except Exception as e:
            traceback.print_exc()


    async def clearAllInvalidMsg(self):
        guildIdList = ConfigManager().query(ConfigType.GUILD)
        tasks = []
        for guildId in guildIdList:
            try:
                loop = asyncio.get_event_loop()
                tasks.append(loop.run_in_executor(kook_exec, self.clearInvalidMsg, guildId))
                await asyncio.gather(*tasks)
            except Exception as e:
                traceback.print_exc()

    def clearInvalidMsg(self, guildId):
        try:
            print(f"清除消息：{guildId}")
            client = KookApiClient()
            channelId = ConfigManager(guildId).query(ConfigType.CHANNEL_ID)
            msgList = client.getMsgList(channelId)["data"]["items"]
            for i in msgList:
                if i['id'] == ConfigManager(guildId).query(ConfigType.LAST_PLAYER_INFO_MSG_ID):
                    continue
                msgContent = i['content']
                if i['author']['id'] == ConfigManager().query(ConfigType.BOT_ID):
                    client.deleteMsg(i['id'])
                if re.search(Bot_Constants.RE_PATTERN_ADD, msgContent) or re.search(Bot_Constants.RE_PATTERN_DELETE, msgContent):
                    client.deleteMsg(i['id'])
        except Exception as e:
            traceback.print_exc()

    def _getCardMessageContent(self, guildId: str, serverInfoMsg: str):
        jsonStr = '''
            [
                {
                    "type": "card",
                    "theme": "secondary",
                    "size": "lg",
                    "modules": [
                    {
                        "type": "section",
                        "text": {
                        "type": "kmarkdown",
                        "content": "KOOK是最好的~~语音~~软件:smile:"
                        }
                    },
                    {
                        "type": "action-group",
                        "elements": [
                        {
                            "type": "button",
                            "theme": "primary",
                            "value": "ok",
                            "text": {
                            "type": "plain-text",
                            "content": "确定"
                            },
                            "click": "return-val"
                        }
                        ]
                    },
                    {
                        "type": "section",
                        "text": {
                        "type": "kmarkdown",
                        "content": "KOOK是最好的~~语音~~软件:smile:"
                        }
                    },
                    {
                        "type": "countdown",
                        "mode": "second",
                        "startTime": 1715543388986,
                        "endTime": 1715546988986
                    }
                    ]
                }
            ]
            '''
        my_dict = json.loads(jsonStr)
        helpDict = my_dict[0]["modules"][0]
        buttonDict = my_dict[0]["modules"][1]
        serverMsgDict = my_dict[0]["modules"][2]
        countDownDict = my_dict[0]["modules"][3]

        helpDict["text"]["content"] = Bot_Constants.STRING_HELP_MSG
        buttonDict["elements"][0]["text"]["content"] = Bot_Constants.BUTTON_QUERY_PLAYER
        buttonDict["elements"][0]["value"] = ButtonEvent(ButtonEventType.QUERY_PLAYER, guildId, "").to_json()
        serverMsgDict["text"]["content"] = serverInfoMsg
        current_timestamp = int(datetime.now().timestamp()) * 1000
        countDownDict["startTime"] = current_timestamp
        countDownDict["endTime"] = current_timestamp + Bot_Constants.COUNT_DOWN_TIME

        jsonStr = json.dumps(my_dict)
        return jsonStr