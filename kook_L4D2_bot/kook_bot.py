import concurrent.futures
from datetime import datetime
from typing import List
from khl import EventTypes, Bot, Event
from khl.card import Card, CardMessage, Module, Types, Element
import traceback
from khl import Bot, Message, Guild, PublicChannel
from .kook_api import *
from .common import *
from .data import *
from .constant import Bot_Constants
from .kook_bot import *

class MD_InLineCodeFormatList(list):
    def __str__(self):
        listStr = ""
        for i in self:
            listStr += f"`{i}`, "
        return listStr[:-2]

class KookL4D2Bot:
    def __init__(self):
        botToken = ConfigManager().query(ConfigType.BOT_TOKEN)
        self.kookClient = KookApiClient(botToken)
        self.bot = Bot(token=botToken)
        self.pClient = PersonnalApiClient(ConfigManager().query(ConfigType.SERVER_BASE_URL))

    def setupBot(self):
        @self.bot.command(name="添加玩家")
        async def addOrUpdateSB(msg: Message, steamId: str, tag: str):
            try:
                parts = steamId.split(":")
                if len(parts) == 3:
                    steamId = convert_64bit(steamId)
                ConfigManager(msg.ctx.guild.id).updateOrAdd(ConfigType.PLAYER_TAG_INFO, steamId, tag)

                await msg.reply(str(ConfigManager(msg.ctx.guild.id).queryGetString(ConfigType.PLAYER_TAG_INFO)))

            except Exception as e:
                traceback.print_exc()


        @self.bot.command(name="删除玩家")
        async def deleteSB(msg: Message, steamId: str):
            try:
                ConfigManager(msg.ctx.guild.id).delete(ConfigType.PLAYER_TAG_INFO, steamId)

                await msg.reply(str(ConfigManager(msg.ctx.guild.id).queryGetString(ConfigType.PLAYER_TAG_INFO)))

            except Exception as e:
                traceback.print_exc()

        @self.bot.command(name="帮助")
        async def help(msg: Message):
            try:
                await msg.reply(Bot_Constants.STRING_HELP_MSG)

                cm = CardMessage()
                helpMessage = Card(
                    Module.ActionGroup(
                        Element.Button(
                            Bot_Constants.BUTTON_QUERY_PLAYER,
                            value=ButtonEvent(ButtonEventType.QUERY_PLAYER, msg.ctx.guild.id, "").to_json(),
                            click=Types.Click.RETURN_VAL,
                            theme=Types.Theme.INFO,
                        )
                    )
                )

                cm.append(helpMessage)
                await msg.reply(cm)
            except Exception as e:
                traceback.print_exc()

        @self.bot.on_startup
        async def bot_start_task(bot: Bot):
            await KookService().clearAllInvalidMsg()
            await self.checkIfSetupGuild()

            guildList = ConfigManager().query(ConfigType.GUILD)
            channelIdList = [ConfigManager(guild).query(ConfigType.CHANNEL_ID) for guild in guildList]
            with concurrent.futures.ThreadPoolExecutor() as executor:
                futures = [executor.submit(self.sendMsg, Bot_Constants.STRING_START_UP_MSG, channelId) for channelId in channelIdList]
                results = [future.result() for future in concurrent.futures.as_completed(futures)]

            await asyncio.gather(
                ConfigManager().updateAllCurrentName(),
                ConfigManager().updateIpList(),
                SourceServerScraper().query(QueryType.SERVER_INFO)
            )

        @self.bot.on_shutdown
        async def test_shutdown_task(b: Bot):
            guildList = ConfigManager().query(ConfigType.GUILD)
            channelIdList = [ConfigManager(guild).query(ConfigType.CHANNEL_ID) for guild in guildList]
            with concurrent.futures.ThreadPoolExecutor() as executor:
                futures = [executor.submit(self.sendMsg, Bot_Constants.STRING_EXIT_MSG, channelId) for channelId in channelIdList]
                results = [future.result() for future in concurrent.futures.as_completed(futures)]


        @self.bot.on_event(EventTypes.MESSAGE_BTN_CLICK)
        async def btn_click_event(b: Bot, e: Event):
            try:
                jsonDict = json.loads(e.body["value"])
                guild_id = jsonDict["guildId"]
                value = jsonDict["value"]
                if jsonDict["event"] == ButtonEventType.QUERY_PLAYER:
                    await self.queryPlayers(guild_id)
            except Exception as e:
                traceback.print_exc()

        @self.bot.on_event(EventTypes.SELF_JOINED_GUILD)
        async def channel_join_event(b: Bot, e: Event):
            try:
                guild_id = e.body['guild_id']
                guild = await b.client.fetch_guild(guild_id)
                await self._setupGuild(guild)
            except Exception as e:
                traceback.print_exc()

        @self.bot.on_event(EventTypes.SELF_EXITED_GUILD)
        async def channel_exit_event(b: Bot, e: Event):
            guild_id = e.body['guild_id']
            self._unSetupGuild(guild_id)

        @self.bot.task.add_interval(minutes=Bot_Constants.TASK_INTERVAL_FETCH_SERVER_INFO)
        async def task_updateSbInfoMsg():
            try:
                await self.updateSbInfoMsg()
            except Exception as e:
                traceback.print_exc()

        @self.bot.task.add_interval(minutes=Bot_Constants.TASK_INTERVAL_FETCH_PLAYER_NAME)
        async def task_update_player_name():
            try:
                await ConfigManager().updateAllCurrentName()
            except Exception as e:
                traceback.print_exc()

        @self.bot.task.add_interval(minutes=Bot_Constants.TASK_INTERVAL_FETCH_SERVER_FULL_INFO)
        async def task_update_servers_ip():
            try:
                await ConfigManager().updateIpList()
            except Exception as e:
                traceback.print_exc()

        @self.bot.task.add_interval(minutes=Bot_Constants.TASK_INTERVAL_CLEAR_MSG)
        async def task_clear_invalid_msg():
            try:
                await KookService().clearAllInvalidMsg()
            except Exception as e:
                traceback.print_exc()

        @self.bot.task.add_interval(minutes=Bot_Constants.TASK_INTERVAL_SETUP_CHECK)
        async def task_check_if_exist_unsetup_guild():
            try:
                await self.checkIfSetupGuild()
            except Exception as e:
                traceback.print_exc()        


    def sendMsg(self, msg: str, channelId: str):
        try:
            self.kookClient.sendMdMsg(msg, channelId)
        except Exception as e:
            traceback.print_exc()

    async def updateSbInfoMsg(self):
        try:
            playerInfoDict = await SourceServerScraper().query(QueryType.PLAYER_INFO)
            serverInfoDict = await SourceServerScraper().query(QueryType.SERVER_INFO)
            currentTime = datetime.now().strftime("%H:%M:%S")
            msgDict = defaultdict(dict) #每个频道应发的消息
            guildIdList = ConfigManager().query(ConfigType.GUILD)

            for ip, value in playerInfoDict.items(): #更新扫描表
                notFoundIpDict[ip] = 0

            for guild in guildIdList: #遍历KOOK服务器
                count = 0
                flag = 0
                print(f"更新于{currentTime}")
                serverInfoMsg = f"---\n更新于*{currentTime}*\n"
                for ip, value in playerInfoDict.items(): #遍历服务器用户信息，给kook应发的消息赋值
                    if ServerInfoConstants.sbList in value:
                        #获取服务器在线sb
                        serverSbPlayerSteamIdList = [ConfigManager().getSteamIdByCurrentName(name) for name in value[ServerInfoConstants.sbList]]
                        guildSbPlayerInfoList = ConfigManager(guild).query(ConfigType.PLAYER_TAG_INFO)
                        newList = []
                        for sbSteamId in serverSbPlayerSteamIdList:
                            if ConfigManager(guild).isContainSteamId(guildSbPlayerInfoList, sbSteamId): #如果sbSteamId包含在服务器的sb列表中
                                flag = 1
                                redirectUrl = self.pClient.getRedirectUrl(
                                    "steam://connect/" + ip
                                )
                                newList.append(ConfigManager(guild).getTagBySteamId(sbSteamId)+ ": "+ ConfigManager().getCurrentNameBySteamId(sbSteamId))
                        existSbStr = MD_InLineCodeFormatList(newList)

                        #获取服务器名称
                        if ServerInfoConstants.serverName in serverInfoDict[ip]:
                            serverName = serverInfoDict[ip][ServerInfoConstants.serverName]
                        else:
                            serverName = "UNKNOWN"
                        
                        #如果服务器确实有SB
                        if len(newList) > 0:
                            count += 1
                            flag = 1
                            serverInfoMsg += f"{str(count)}、{serverName}\n     IP： [{ip}(点击加入服务器)]({redirectUrl}) , 服务器人数**{len(value[ServerInfoConstants.serverPlayerList])}**， 存在玩家：{existSbStr}\n"        
                        
                if flag == 0:
                    serverInfoMsg += "没有查询到玩家\n"
                serverInfoMsg += "---\n"
                msgDict[guild] = serverInfoMsg

            await KookService().updateAllServerPlayerMsg(msgDict)
        except Exception as e:
            traceback.print_exc()

    async def queryPlayers(self, guild_id: str):
        try:
            self.sendMsg(ConfigManager(guild_id).queryGetString(ConfigType.PLAYER_TAG_INFO), ConfigManager(guild_id).query(ConfigType.CHANNEL_ID))
        except Exception as e:
            traceback.print_exc()

    async def checkIfSetupGuild(self):
        try:
            print("checkIfSetupGuild")
            guildList = await self.bot.client.fetch_guild_list()
            if len(guildList) == 0:
                print("len(guildList) == 0 return")
                return

            # remove if not exist
            realGuildIdList = [guild.id for guild in guildList]
            saveGuildIdList = ConfigManager().query(ConfigType.GUILD)
            for guild_id in saveGuildIdList:
                if guild_id not in realGuildIdList:
                    print(f"guild_id: {guild_id} not found, try delete.")
                    self._unSetupGuild(guild_id)

            for guild in guildList:
                await self._setupGuild(guild)
        except Exception as e:
            traceback.print_exc()

    async def _setupGuild(self, guild: Guild):
        print(f"setupGuild {guild.id}")
        channel = await self._getGuildChannel(Bot_Constants.STRING_BROADCAST_CHANNEL_NAME, guild)
        print(f"setupGuild get channelId {channel.id}")
        ConfigManager().updateOrAdd(ConfigType.GUILD, guild.id)
        ConfigManager(guild.id).updateOrAdd(ConfigType.CHANNEL_ID, channel.id)

    def _unSetupGuild(self, guild_id: str):
        ConfigManager().delete(ConfigType.GUILD, guild_id)

    async def _getGuildChannel(self, channelName: str, guild: Guild):
        channelList = await guild.fetch_channel_list()
        for existChannel in channelList:
            if existChannel.name == channelName:
                return existChannel
        channel = await guild.create_text_channel(channelName)
        await self.bot.client.send(channel, Bot_Constants.STRING_FIRST_JOIN)
        return channel

    def run(self):
        self.setupBot()
        self.bot.run()