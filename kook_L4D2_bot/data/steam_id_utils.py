def convert_64bit(steam_id):
    # Steam ID 的格式为 STEAM_X:Y:Z，其中 X、Y、Z 是数字
    parts = steam_id.split(':')
    
    if len(parts) == 3:
        universe = int(parts[0].split('_')[1])
        y = int(parts[1])
        z = int(parts[2])
        
        # 64 位 Steam ID 的计算公式
        steam_id_64bit = universe + (z * 2) + 76561197960265728 + y
        return str(steam_id_64bit - 1)
    else:
        return None

if __name__ == '__main__':
    print(convert_64bit('STEAM_1167483'))