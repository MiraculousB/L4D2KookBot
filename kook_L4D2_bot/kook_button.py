import json
class ButtonEventType:
    QUERY_PLAYER = "QUERY_PLAYER"
    SETUP_GUILD = "SETUP_GUILD"

class ButtonEvent:
    def __init__(self, event: str, guildId: str, value) -> None:
        self.event = event
        self.guildId = guildId
        self.value = value

    def to_json(self) -> str:
        return f'{{"event": "{self.event}", "guildId": "{self.guildId}", "value": "{self.value}"}}'
    
print(ButtonEvent('qwq',"abc","123").to_json())