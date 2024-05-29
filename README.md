# L4D2对抗小助手
部署于KOOK平台，主要用于追踪玩家

# DONE
+ 已经存在于某个服务器，但是没有记录的情况；有记录，但是消息发送失败的情况-》不存在于服务器-》删除服务器，频道不存在-》创建频道  
Testcase: 删除频道，频道改名。离线踢出BOT，离线邀请BOT。

+ baseUrl转到publicJson中  
Testcase: 修改json文件，在pubdata中新增字段server_base_url

+ 删除无效steamId（没有包含在所有私有数据中）  
Testcase: 删除存在2的steamId，删除存在1的steamId

+ 更新消息时显然没有多线程：已修复  

+ 指令前面带空格的情况：已修复  


# TODO
## FEAT  
+ 类位置重构，更符合python规范  
+ 搭建webserver，方便跳转  
+ 车队分析，根据游玩时间，阵营？  
+ 新增按钮查询服务器玩家状态：使用免费的敏感词过滤接口  
+ 追杀名单纯文本对齐

## BUGFIX
+ 重置steam_key，bot_token  
+ 处理转义markdown文本为纯文本：【zonemod】导致bug  
+ cacheServerInfo 更新策略：服务器名称和map会更新  
