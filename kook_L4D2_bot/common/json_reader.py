import asyncio
import copy
import json
import threading

lockDict = {}

class JsonReader():
    """
    用于Json文件读写自动保存
    """
    def __init__(self, file_name, isLock = False):
        self.isLock = isLock
        self.file_name = file_name+".json"
        self.variable_data = None
        self.origin_data = None

        if self.file_name not in lockDict:
            lockDict[self.file_name] = threading.Condition()

    def __enter__(self):
        if self.isLock:
            lockDict[self.file_name].acquire(timeout=1)
            print(f"get {self.file_name} lock")

        try:
            with open(self.file_name,mode='r',encoding='utf-8') as ff:
                pass
        except FileNotFoundError:
            with open(self.file_name, "w", encoding="utf-8") as ff:
                origin = {"playerInfo": [], "playerInfoMsgId": ""}
                json.dump(origin, ff, ensure_ascii=False, indent=4)
                print(f"{self.file_name}文件不存在，自动创建")

        with open(self.file_name, 'r', encoding="utf-8") as file:
            json_data = json.load(file)
            self.variable_data = json_data
            self.origin_data = copy.deepcopy(json_data)
        return self.variable_data

    def __exit__(self, exc_type, exc_value, traceback):
        if self.origin_data == self.variable_data:
            pass
            #print(f"read {self.file_name}")
        else:
            print(f"write {self.file_name}")
            with open(self.file_name, "w", encoding="utf-8") as f:
                json.dump(self.variable_data, f, ensure_ascii=False, indent=4)

        if self.isLock:
            lockDict[self.file_name].release()
            print(f"release {self.file_name} lock")