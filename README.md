# L4D2对抗小助手
本BOT为KOOK平台BOT，主要用于追踪特定玩家在L4D2公共对抗服务器的游玩情况。
# 部署GUIDE
+ Python要求3.9.0+版本。
+ pip安装`bs4`、`khl.py`、`request`、`Flask`模块。
+ 在cert文件夹中，存放SSL证书的公钥和私钥。private.key、public.crt。证书可以在**Let's Encrypt**免费获取。
+ 修改**public_data.json**文件夹中的字段。  
必须修改的字段：`steam_api_key`用于调用steam接口扫描服务器。`bot_token`用于连接kookbot。`server_base_url`用于点击超链接快速加入服务器。  
可选字段：`ipTag`表示需要扫描的服务器名称  
+ 由于steam_api接口获取steam个人资料并不稳定，所以需要使用VPN直接访问steam个人资料获取相关信息。推荐使用Clash。https://github.com/Elegycloud/clash-for-linux-backup
+ 输入`source run.sh`启动web以及kookbot。
+ 启动之后，邀请Bot进入频道即可，之后Bot会创建一个文字频道用于发送玩家信息。

# TODO
## FEAT  
+ 提供启动脚本
+ 类位置重构，更符合python规范  
+ 车队分析，根据游玩时间，阵营  
+ 新增按钮查询服务器玩家状态：使用免费的敏感词过滤接口  
+ 追杀名单纯文本对齐（做不到，需要kook做出改进）

## BUGFIX
+ 重置steam_key，bot_token  
+ 处理转义markdown文本为纯文本：【zonemod】导致bug  
+ cacheServerInfo 更新策略：服务器名称和map会更新  
