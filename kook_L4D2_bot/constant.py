class Bot_Constants:
    BUTTON_QUERY_PLAYER = "查询玩家名单"

    #minute
    TASK_INTERVAL_FETCH_SERVER_INFO = 1
    TASK_INTERVAL_FETCH_SERVER_FULL_INFO = 5
    TASK_INTERVAL_FETCH_PLAYER_NAME = 90
    TASK_INTERVAL_CLEAR_MSG = 5
    TASK_INTERVAL_SETUP_CHECK = 10

    COUNT_DOWN_TIME = 65000

    STRING_HELP_MSG = f'Steam_ID可在游戏中，打开控制台输入`status`查询\n添加玩家 <steamId/steamId64> <称呼>\n删除玩家 <steamId64>\nSTEAM_ID也可以通过此[网址（点击以跳转）]({"https://steamid.io/"})，输入个人主页URL查询\n'
    STRING_START_UP_MSG = "对抗小助手已激活"
    STRING_EXIT_MSG = "对抗小助手更新维护中"
    STRING_BROADCAST_CHANNEL_NAME = "L4D2对抗小助手"
    STRING_FIRST_JOIN = "欢迎使用L4D2对抗小助手，BOT已经自动创建了一个频道，以发送服务器玩家状态。"

    RE_PATTERN_ADD = r'.*添加玩家.*'
    RE_PATTERN_DELETE = r'.*删除玩家.*'
    RE_PATTERN_HELP = r'.*帮助\s*'