class InventoryIndexError(Exception):
    def __init__(self):
        super().__init__("В инвентаре нет предмета с таким индексом")