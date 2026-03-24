import json
class SettingInstance:
    def __init__(self, default_values: dict):
        for k, v in default_values.items():
            setattr(self, k, v)
    def __setattr__(self, k:str, v:str):
        setattr(self, k, v)
    def save(self):
        with open("settings.json", "w") as file:
            json.dump(file, self.__dict__)
    def load(self):
        with open("settings.json", "r") as file:
            loaded = json.load(file)
            for k, v in loaded:
                setattr(self, k, v)