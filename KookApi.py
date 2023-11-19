from decorator import printRes
from configManager import manager
from configManager import ConfigType
import requests
import json

class KookApiClient:
    BASE_URL = "https://www.kookapp.cn"
    DELETE_MSG_URL = BASE_URL + "/api/v3/message/delete"
    UPDATE_MSG_URL = BASE_URL + "/api/v3/message/update"
    GET_MSG_LIST_URL = BASE_URL + "/api/v3/message/list"
    SEND_MSG_URL = BASE_URL + "/api/v3/message/create"

    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Authorization": "Bot " + configManager.query(ConfigType.BOT_TOKEN),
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
        url += "?target_id=" + configManager.query(ConfigType.CHANNEL_ID)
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
    def sendMsg(self, content: str):
        url = self.SEND_MSG_URL
        postData = {
            "target_id": configManager.query(ConfigType.CHANNEL_ID),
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
        lastPlayerInfoMsgId = configManager.query(ConfigType.LAST_PLAYER_INFO_MSG_ID)

        if lastestMsgId != lastPlayerInfoMsgId:
            client.deleteMsg(lastPlayerInfoMsgId)
            newMsgId = client.sendMsg(content)["data"]["msg_id"]
            configManager.updateOrAdd(ConfigType.LAST_PLAYER_INFO_MSG_ID, newMsgId)
        else:
            client.updateMsg(lastPlayerInfoMsgId, content)


# 判断是否作为主程序直接运行
if __name__ == "__main__":
    KookMessageUtil().updateServerPlayerMsg("test3")
