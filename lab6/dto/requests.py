from typing import Annotated

from pydantic import AfterValidator, Field

from lab6.dto.base import ApiModel


def _not_blank(value: str) -> str:
    if not value.strip():
        raise ValueError("не должно быть пустым")
    return value


NotBlank = Annotated[str, AfterValidator(_not_blank)]


class CreateHeroRequest(ApiModel):
    name: NotBlank = Field(
        max_length=20, pattern=r"^[\w -]+$", examples=["Артур"],
        description="Буквы, цифры, пробел, дефис и подчеркивание, до 20 символов",
    )
    hero_class_code: NotBlank = Field(examples=["warrior"], description="Код класса")


class PurchaseRequest(ApiModel):
    item_code: NotBlank = Field(examples=["iron-sword"], description="Код предмета")


class InventoryRequest(ApiModel):
    inventory_index: int = Field(
        ge=0, examples=[0], description="Индекс предмета в инвентаре, начиная с нуля"
    )


class ExpeditionRequest(ApiModel):
    location_code: NotBlank = Field(examples=["forest"], description="Код локации")
    tactic_code: NotBlank = Field(examples=["cautious"], description="Код тактики")