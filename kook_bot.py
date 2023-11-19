from datetime import datetime
from khl import EventTypes, Bot, Event
from khl.card import Card, CardMessage, Module, Types, Element, Struct
import steamIdUtils
import traceback
import source_server_scrape
from source_server_scrape import ServerInfoConstants
from source_server_scrape import QueryType
from khl import Bot, Message
from configManager import ConfigManager
from configManager import ConfigType
from configManager import JsonConstants
from KookApi import KookMessageUtil
from KookApi import KookApiClient
from commonApi import commonApiClient


class ButtonEventType:
    UPDATE_SERVER_ENEMY_STATUS = "UPDATE_SERVER_ENEMY_STATUS"
    QUERY_PLAYER = "QUERY_PLAYER"
    QUERY_IP = "QUERY_IP"
    QUERY_SERVER_PLAYERS_INFO = "QUERY_SERVER_PLAYERS_INFO"


class MarkDownList(list):
    def __str__(self):
        listStr = ""
        for i in self:
            listStr += f"`{i}`, "
        return listStr[:-2]


## websocket
configManager = ConfigManager()
bot = Bot(token=configManager.query(ConfigType.BOT_TOKEN))
L4d2channelId = configManager.query(ConfigType.CHANNEL_ID)
commonClient = commonApiClient()


async def updateSbInfoMsg(isQueryByAutoRun):
    try:
        currentTime = datetime.now().strftime("%H:%M:%S")
        newMsg = f"---\n更新于*{currentTime}*\n"
        flag = 0
        count = 0
        playerInfoDict = await source_server_scrape.query(isQueryByAutoRun, QueryType.PLAYER_INFO)
        serverInfoDict = await source_server_scrape.query(False, QueryType.SERVER_INFO)
        for ip, value in playerInfoDict.items():
            if ServerInfoConstants.sbList in value:
                flag = 1
                count+=1
                redirectUrl = commonClient.getShortUrl(
                    "steam://connect/" + ip
                )
                newMsg += f"{str(count)}、{serverInfoDict[ip][ServerInfoConstants.serverName]}\n     IP： [{ip}(点击加入服务器)]({redirectUrl}) , 服务器人数**{len(value[ServerInfoConstants.serverPlayerList])}**， 存在龙鸣：{MarkDownList(value[ServerInfoConstants.sbList])}\n"
                # newMsg += f"{str(count)}、IP： [{ip}(点击加入服务器)]({redirectUrl}) , 服务器人数**{len(value[ServerInfoConstants.serverPlayerList])}**， 存在龙鸣：{MarkDownList(value[ServerInfoConstants.sbList])}\n人员{value[ServerInfoConstants.serverPlayerList]}\n"
                # newMsg += f"查询到{value[ServerInfoConstants.sbList]}位于{key}, 服务器人数{len(value[ServerInfoConstants.serverPlayerList])}, 人员{value[ServerInfoConstants.serverPlayerList]}\n"

        if flag == 0:
            newMsg += "没有查询到龙鸣\n"
        newMsg += "---\n"
        KookMessageUtil().updateServerPlayerMsg(newMsg)
    except:
        print(traceback.format_exc())


async def queryServerPlayers(isQueryByAutoRun):
    try:
        newMsg = ""
        count = 0
        playerInfoDict = await source_server_scrape.query(isQueryByAutoRun, QueryType.PLAYER_INFO)
        serverInfoDict = await source_server_scrape.query(False, QueryType.SERVER_INFO)
        for ip, playerInfoDict in playerInfoDict.items():
            if ServerInfoConstants.serverPlayerList in playerInfoDict:
                count+=1
                redirectUrl = commonClient.getShortUrl(
                    "steam://connect/" + ip
                )
                newMsg += f"{str(count)}、{serverInfoDict[ip][ServerInfoConstants.serverName]}\n     IP：[{ip}]({redirectUrl}), 服务器人数{len(playerInfoDict[ServerInfoConstants.serverPlayerList])}\n"

        await sendMessage(newMsg)
    except:
        print(traceback.format_exc())

async def queryServerInfo(isQueryByAutoRun):
    try:
        newMsg = ""
        count = 0
        serverInfoDict = await source_server_scrape.query(isQueryByAutoRun, QueryType.SERVER_INFO)
        for ip, serverInfoDict in serverInfoDict.items():
            if ServerInfoConstants.serverPlayerList in serverInfoDict:
                count+=1
                redirectUrl = commonClient.getShortUrl(
                    "steam://connect/" + ip
                )
                newMsg += f"{str(count)}、IP：[{ip}]({redirectUrl}), 服务器人数{len(serverInfoDict[ServerInfoConstants.serverPlayerList])}\n"

        await sendMessage(newMsg)
    except:
        print(traceback.format_exc())


async def queryPlayers():
    try:
        await sendMessage(str(configManager.queryGetString(ConfigType.PLAYER_INFO)))

    except:
        print(traceback.format_exc())


async def queryIP():
    try:
        await sendMessage(str(configManager.queryGetString(ConfigType.IP)))

    except:
        print(traceback.format_exc())


@bot.command(name="添加更新龙鸣")
async def test2(msg: Message, steamId: str, tag: str):
    try:
        parts = steamId.split(":")
        if len(parts) == 3:
            steamId = steamIdUtils.convert_64bit(steamId)
        configManager.updateOrAdd(ConfigType.PLAYER_INFO, steamId, tag)

        await msg.reply(str(configManager.queryGetString(ConfigType.PLAYER_INFO)))

    except:
        print(traceback.format_exc())


@bot.command(name="删除龙鸣")
async def test3(msg: Message, steamId: str):
    try:
        configManager.delete(ConfigType.PLAYER_INFO, steamId)

        await msg.reply(str(configManager.queryGetString(ConfigType.PLAYER_INFO)))

    except:
        print(traceback.format_exc())


@bot.command(name="添加IP")
async def test4(msg: Message, ip: str):
    try:
        configManager.updateOrAdd(ConfigType.IP, ip)

        await msg.reply(str(configManager.queryGetString(ConfigType.IP)))

    except:
        print(traceback.format_exc())


@bot.command(name="删除IP")
async def test5(msg: Message, ip: str):
    try:
        configManager.delete(ConfigType.IP, ip)

        await msg.reply(str(configManager.queryGetString(ConfigType.IP)))

    except:
        print(traceback.format_exc())


@bot.command(name="帮助")
async def test7(msg: Message):
    try:
        await msg.reply(
            "Steam_ID可通过在游戏中时，控制台输入status查询\n\n/添加更新龙鸣 <steamId/steamId64> <称呼>\n/删除龙鸣 <steamId>\n/添加IP <ipAddress>\n/删除IP <ipAddress>"
        )

        cm = CardMessage()
        helpMessage = Card(
            Module.ActionGroup(
                Element.Button(
                    "查询龙鸣名单",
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
                    "更新龙鸣当前状态",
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


async def sendMessage(msg: str):
    try:
        KookApiClient().sendMsg(msg)
    except:
        print(traceback.format_exc())


@bot.on_startup
async def bot_start_task(bot: Bot):
    jsonData = KookApiClient().getMsgList()
    for item in jsonData["data"]["items"]:
        if item["content"] == "拷打机器人已激活":
            KookApiClient().deleteMsg(item["id"])
        elif item["content"] == "拷打机器人已关闭":
            KookApiClient().deleteMsg(item["id"])
    await sendMessage("拷打机器人已激活")
    await source_server_scrape.query(True, QueryType.SERVER_INFO)


@bot.on_shutdown
async def test_shutdown_task(b: Bot):
    await sendMessage("拷打机器人已关闭")


@bot.on_event(EventTypes.MESSAGE_BTN_CLICK)
async def btn_click_event(b: Bot, e: Event):
    print(e.target_id)
    print(e.body, "\n")
    if e.body["value"] == ButtonEventType.QUERY_IP:
        await queryIP()
    elif e.body["value"] == ButtonEventType.QUERY_PLAYER:
        await queryPlayers()
    elif e.body["value"] == ButtonEventType.UPDATE_SERVER_ENEMY_STATUS:
        await updateSbInfoMsg(False)
    elif e.body["value"] == ButtonEventType.QUERY_SERVER_PLAYERS_INFO:
        await queryServerPlayers(False)


@bot.task.add_interval(minutes=1)  # 在这里传入参数，设定任务时间
async def task_interval_def():  # 函数不需要入参
    await updateSbInfoMsg(True)


bot.run()
