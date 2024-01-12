from datetime import datetime
from khl import EventTypes, Bot, Event
from khl.card import Card, CardMessage, Module, Types, Element
import traceback
from khl import Bot, Message
from .kook_api import *
from .common import *
from .data import *

class ButtonEventType:
    UPDATE_SERVER_ENEMY_STATUS = "UPDATE_SERVER_ENEMY_STATUS"
    QUERY_PLAYER = "QUERY_PLAYER"
    QUERY_IP = "QUERY_IP"
    QUERY_SERVER_PLAYERS_INFO = "QUERY_SERVER_PLAYERS_INFO"


class MD_InLineCodeFormatList(list):
    def __str__(self):
        listStr = ""
        for i in self:
            listStr += f"`{i}`, "
        return listStr[:-2]

@singleton
class KookL4D2Bot:
    def __init__(self, channelId, botToken):
        self.channelId = channelId
        self.botToken = botToken

        self.kookClient = KookApiClient(botToken)
        self.configManager = ConfigManager(channelId)
        self.bot = Bot(token=botToken)
        self.L4d2channelId = self.configManager.query(ConfigType.CHANNEL_ID)
        self.commonClient = CommonApiClient()

    def setupBot(self):
        @self.bot.command(name="添加玩家")
        async def addOrUpdateSB(msg: Message, steamId: str, tag: str):
            try:
                parts = steamId.split(":")
                if len(parts) == 3:
                    steamId = steam_id_utils.convert_64bit(steamId)
                self.configManager.updateOrAdd(ConfigType.PLAYER_INFO, steamId, tag)

                await msg.reply(str(self.configManager.queryGetString(ConfigType.PLAYER_INFO)))

            except:
                print(traceback.format_exc())


        @self.bot.command(name="删除玩家")
        async def deleteSB(msg: Message, steamId: str):
            try:
                self.configManager.delete(ConfigType.PLAYER_INFO, steamId)

                await msg.reply(str(self.configManager.queryGetString(ConfigType.PLAYER_INFO)))

            except:
                print(traceback.format_exc())


        @self.bot.command(name="添加IP")
        async def addIP(msg: Message, ip: str):
            try:
                self.configManager.updateOrAdd(ConfigType.IP, ip)

                await msg.reply(str(self.configManager.queryGetString(ConfigType.IP)))

            except:
                print(traceback.format_exc())


        @self.bot.command(name="删除IP")
        async def deleteIP(msg: Message, ip: str):
            try:
                self.configManager.delete(ConfigType.IP, ip)

                await msg.reply(str(self.configManager.queryGetString(ConfigType.IP)))

            except:
                print(traceback.format_exc())


        @self.bot.command(name="帮助")
        async def help(msg: Message):
            try:
                await msg.reply(
                    "Steam_ID可通过在游戏中时，控制台输入status查询\n\n/添加玩家 <steamId/steamId64> <称呼>\n/删除玩家 <steamId>\n/添加IP <ipAddress>\n/删除IP <ipAddress>"
                )

                cm = CardMessage()
                helpMessage = Card(
                    Module.ActionGroup(
                        Element.Button(
                            "查询玩家名单",
                            value=ButtonEventType.QUERY_PLAYER,
                            click=Types.Click.RETURN_VAL,
                            theme=Types.Theme.INFO,
                        ),
                        Element.Button(
                            "查询IP",
                            value=ButtonEventType.QUERY_IP,
                            click=Types.Click.RETURN_VAL,
                            theme=Types.Theme.INFO,
                        ),
                        Element.Button(
                            "更新玩家当前状态",
                            value=ButtonEventType.UPDATE_SERVER_ENEMY_STATUS,
                            click=Types.Click.RETURN_VAL,
                            theme=Types.Theme.INFO,
                        ),
                        Element.Button(
                            "查询服务器在线人员",
                            value=ButtonEventType.QUERY_SERVER_PLAYERS_INFO,
                            click=Types.Click.RETURN_VAL,
                            theme=Types.Theme.INFO,
                        ),
                    )
                )

                cm.append(helpMessage)
                await msg.reply(cm)
            except:
                print(traceback.format_exc())

        @self.bot.on_startup
        async def bot_start_task(bot: Bot):
            jsonData = self.kookClient.getMsgList()
            for item in jsonData["data"]["items"]:
                if item["content"] == "对抗小助手已激活":
                    self.kookClient.deleteMsg(item["id"])
                elif item["content"] == "对抗小助手已关闭":
                    self.kookClient.deleteMsg(item["id"])
            await self.sendMsg("对抗小助手已激活")
            await ConfigManager().updateAllCurrentName()
            await ConfigManager().updateIpList()
            await SourceServerScraper().query(QueryType.SERVER_INFO)

        @self.bot.on_shutdown
        async def test_shutdown_task(b: Bot):
            await self.sendMsg("对抗小助手已关闭")


        @self.bot.on_event(EventTypes.MESSAGE_BTN_CLICK)
        async def btn_click_event(b: Bot, e: Event):
            print(e.target_id)
            print(e.body, "\n")
            if e.body["value"] == ButtonEventType.QUERY_IP:
                await self.queryIP()
            elif e.body["value"] == ButtonEventType.QUERY_PLAYER:
                await self.queryPlayers()
            elif e.body["value"] == ButtonEventType.UPDATE_SERVER_ENEMY_STATUS:
                await self.updateSbInfoMsg()
            elif e.body["value"] == ButtonEventType.QUERY_SERVER_PLAYERS_INFO:
                await self.queryServerPlayers()


        @self.bot.task.add_interval(minutes=1)
        async def task_updateSbInfoMsg():
            await self.updateSbInfoMsg()

        @self.bot.task.add_interval(minutes=30)
        async def task_update_player_name():
            await ConfigManager().updateAllCurrentName()

        @self.bot.task.add_interval(minutes=5)
        async def task_update_servers_ip():
            await ConfigManager().updateIpList()

        @self.bot.task.add_interval(minutes=5)
        async def task_update_servers_ip():
            await KookMessageUtil().clearInvalidMsg()


    async def sendMsg(self, msg: str):
        try:
            self.kookClient.sendMdMsg(msg)
        except:
            print(traceback.format_exc())

    async def updateSbInfoMsg(self):
        try:
            flag = 0
            count = 0
            playerInfoDict = await SourceServerScraper().query(QueryType.PLAYER_INFO)
            serverInfoDict = await SourceServerScraper().query(QueryType.SERVER_INFO)
            currentTime = datetime.now().strftime("%H:%M:%S")
            newMsg = f"---\n更新于*{currentTime}*\n"
            for ip, value in playerInfoDict.items():
                if ServerInfoConstants.sbList in value:
                    flag = 1
                    count+=1
                    redirectUrl = self.commonClient.getShortUrl(
                        "steam://connect/" + ip
                    )
                    if redirectUrl is None :
                        newMsg += f"{str(count)}、{serverInfoDict[ip][ServerInfoConstants.serverName]}\n     IP： {ip} , 服务器人数**{len(value[ServerInfoConstants.serverPlayerList])}**， 存在玩家：{MD_InLineCodeFormatList(value[ServerInfoConstants.sbList])}\n"
                    else:
                        newMsg += f"{str(count)}、{serverInfoDict[ip][ServerInfoConstants.serverName]}\n     IP： [{ip}(点击加入服务器)]({redirectUrl}) , 服务器人数**{len(value[ServerInfoConstants.serverPlayerList])}**， 存在玩家：{MD_InLineCodeFormatList(value[ServerInfoConstants.sbList])}\n"
                    # newMsg += f"{str(count)}、IP： [{ip}(点击加入服务器)]({redirectUrl}) , 服务器人数**{len(value[ServerInfoConstants.serverPlayerList])}**， 存在玩家：{MarkDownList(value[ServerInfoConstants.sbList])}\n人员{value[ServerInfoConstants.serverPlayerList]}\n"
                    # newMsg += f"查询到{value[ServerInfoConstants.sbList]}位于{key}, 服务器人数{len(value[ServerInfoConstants.serverPlayerList])}, 人员{value[ServerInfoConstants.serverPlayerList]}\n"

            if flag == 0:
                newMsg += "没有查询到玩家\n"
            newMsg += "---\n"
            KookMessageUtil().updateServerPlayerMsg(newMsg)
        except:
            print(traceback.format_exc())


    async def queryServerPlayers(self):
        try:
            newMsg = ""
            count = 0
            playerInfoDict = await SourceServerScraper().query(QueryType.PLAYER_INFO)
            serverInfoDict = await SourceServerScraper().query(QueryType.SERVER_INFO)
            for ip, playerInfoDict in playerInfoDict.items():
                if ServerInfoConstants.serverPlayerList in playerInfoDict:
                    count+=1
                    redirectUrl = self.commonClient.getShortUrl(
                        "steam://connect/" + ip
                    )
                    if redirectUrl is not None:
                        newMsg += f"{str(count)}、{serverInfoDict[ip][ServerInfoConstants.serverName]}\n     IP：[{ip}]({redirectUrl}), 服务器人数{len(playerInfoDict[ServerInfoConstants.serverPlayerList])}\n"
                    else:
                        newMsg += f"{str(count)}、{serverInfoDict[ip][ServerInfoConstants.serverName]}\n     IP：{ip}, 服务器人数{len(playerInfoDict[ServerInfoConstants.serverPlayerList])}\n"

            await self.sendMsg(newMsg)
        except:
            print(traceback.format_exc())

    async def queryServerInfo(self, isQueryByAutoRun):
        try:
            newMsg = ""
            count = 0
            serverInfoDict = await SourceServerScraper().query(QueryType.SERVER_INFO)
            for ip, serverInfoDict in serverInfoDict.items():
                if ServerInfoConstants.serverPlayerList in serverInfoDict:
                    count+=1
                    redirectUrl = self.commonClient.getShortUrl(
                        "steam://connect/" + ip
                    )
                    if redirectUrl is not None:
                        newMsg += f"{str(count)}、IP：[{ip}]({redirectUrl}), 服务器人数{len(serverInfoDict[ServerInfoConstants.serverPlayerList])}\n"
                    else:
                        newMsg += f"{str(count)}、IP：{ip}, 服务器人数{len(serverInfoDict[ServerInfoConstants.serverPlayerList])}\n"

            await self.sendMsg(newMsg)
        except:
            print(traceback.format_exc())


    async def queryPlayers(self):
        try:
            await self.sendMsg(str(self.configManager.queryGetString(ConfigType.PLAYER_INFO)))

        except:
            print(traceback.format_exc())


    async def queryIP(self):
        try:
            await self.sendMsg(str(self.configManager.queryGetString(ConfigType.IP)))

        except:
            print(traceback.format_exc())

    def run(self):
        self.setupBot()
        self.bot.run()

if __name__ == "__main__":
    KookL4D2Bot("7613839263785067").run()