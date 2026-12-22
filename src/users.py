from serializable import Serializable


class User(Serializable):
    table_name = "users"

    def __init__(self, id: str, name: str):
        """id ist die E-Mail-Adresse"""
        super().__init__(id)
        self.name = name

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name}

    @classmethod
    def from_dict(cls, data: dict):
        return cls(data["id"], data["name"])
