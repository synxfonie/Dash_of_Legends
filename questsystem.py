from ursina import *

class Quest:
    def __init__(self, **kwargs):
        for key, value in kwargs:
            setattr(self, key, value)
            del kwargs[key]
        default_values = {"goal": None, "reached": False, "name": "unnamed", "quester": "unknown"}
        for k, v in default_values.items():
            if hasattr(self, k):
                pass
            else:
                setattr(self, k, v)
        self.id = id(self)
    def on_reached():
        pass
    def update(self):
        if self.reached:
            return
        if hasattr(self, "goal"):
            if callable(self.goal):
                if self.goal():
                    self.reached = True 
            elif self.goal:
                self.reached = True
        if self.reached:
            if hasattr(self, "on_reached"):
                self.on_reached
    def __str__(self):
        return f"Quest(goal={self.goal}, reached={self.reached}, name={self.name}, quester={self.quester}, id={self.id})"
    def __repr__(self): 
        return f"Quest(goal={self.goal}, reached={self.reached}, name={self.name}, quester={self.quester}, id={self.id})"