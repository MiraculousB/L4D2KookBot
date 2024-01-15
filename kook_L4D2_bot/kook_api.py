import requests
import json
from .common import printRes, singleton
from .data import ConfigManager,ConfigType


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

        response = requests.post(url, headers=self.headers, data=json.dumps(postData))
        jsonData = json.loads(response.text)

        return jsonData

    def getMsgList(self):
        url = self.GET_MSG_LIST_URL
        url += "?target_id=" + ConfigManager().query(ConfigType.CHANNEL_ID)
        url += "?page_size=" + "10"

        response = requests.get(url, headers=self.headers)
        jsonData = json.loads(response.text)

        return jsonData

    @printRes
    def updateMsg(self, msgId: str, newContent: str):
        url = self.UPDATE_MSG_URL
        postData = {"msg_id": msgId, "content": newContent}

        response = requests.post(url, headers=self.headers, data=json.dumps(postData))
        jsonData = json.loads(response.text)

        return jsonData

    @printRes
    def sendMdMsg(self, content: str):
        url = self.SEND_MSG_URL
        postData = {
            "target_id": ConfigManager().query(ConfigType.CHANNEL_ID),
            "content": content,
            "type" : 9
        }
        response = requests.post(url, headers=self.headers, data=json.dumps(postData))
        jsonData = json.loads(response.text)

        return jsonData

class KookMessageUtil:
    def updateServerPlayerMsg(self,content: str):
        client = KookApiClient()

        lastestMsgId = client.getMsgList()["data"]["items"][-1]["id"]
        lastPlayerInfoMsgId = ConfigManager().query(ConfigType.LAST_PLAYER_INFO_MSG_ID)

        if lastestMsgId != lastPlayerInfoMsgId:
            client.deleteMsg(lastPlayerInfoMsgId)
            newMsgId = client.sendMdMsg(content)["data"]["msg_id"]
            ConfigManager().updateOrAdd(ConfigType.LAST_PLAYER_INFO_MSG_ID, newMsgId)
        else:
            client.updateMsg(lastPlayerInfoMsgId, content)

    def clearInvalidMsg(self):
        client = KookApiClient()
        msgList = client.getMsgList()["data"]["items"]
        for i in msgList:
            if i['author']['id'] == '2012638538' and i['id']!=ConfigManager().query(ConfigType.LAST_PLAYER_INFO_MSG_ID):
                client.deleteMsg(i['id'])
            if i['content'].startswith('/添加玩家') or i['content'].startswith('/删除玩家') or i['content'].startswith('/帮助'):
                client.deleteMsg(i['id'])

# 判断是否作为主程序直接运行
if __name__ == "__main__":
    KookMessageUtil().updateServerPlayerMsg("test3")
