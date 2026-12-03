class HeroNotFoundError(ValueError):
    def __init__(self, name: str):
        super().__init__(f"Героя с именем {name} нет")


class HeroAlreadyExistsError(ValueError):
    def __init__(self, name: str):
        super().__init__(f"Герой с именем {name} уже есть")


class InsufficientGoldError(RuntimeError):
    def __init__(self, required: int, available: int):
        super().__init__(f"Не хватает золота: нужно {required}, есть {available}")