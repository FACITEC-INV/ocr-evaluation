import math
from typing import Literal
from pydantic import BaseModel, Field, model_validator, field_validator
from PIL import ImageColor
from .research_schemas import ExperimentSelection, ParaguayanData, ParaguayCatalog

FIELDS = ["given_names", "surnames", "place_of_birth", "sex", "date_of_birth", "expiration_date", "document_number"]

OPERATIONS = ["rotation", "perspective", "affine", "scale", "translation", "resolution", "optical_distortion", "brightness", "contrast", "gamma", "saturation", "temperature", "grayscale", "underexposure", "overexposure", "uneven_light", "gaussian_blur", "motion_blur", "defocus", "gaussian_noise", "poisson_noise", "salt_pepper", "jpeg", "pixelation", "sharpness", "shadow", "glare", "side_light", "partial_darkness", "localized_light", "occlusion", "specular_glare"]

class Transform(BaseModel):
    name: str
    enabled: bool = True
    probability: float = Field(default=1, ge=0, le=1)
    minimum: float = -5
    maximum: float = 5
    intensity: float = Field(default=1, ge=0, le=1)
    order: int = 0

    @model_validator(mode="after")
    def validate_ranges(self):
        if self.name not in OPERATIONS:
            raise ValueError("Unknown transformation")
        if not all(math.isfinite(x) for x in [self.minimum, self.maximum]) or self.minimum > self.maximum:
            raise ValueError("Invalid parameter range")
        bounds = {"specular_glare": (.001,.5), "rotation": (-45,45), "perspective": (0, .25), "affine": (-.3,.3), "scale": (.5,1.5), "translation": (-.2,.2), "resolution": (.1,1), "optical_distortion": (0,.2), "brightness": (.1,3), "contrast": (.1,3), "gamma": (.1,4), "saturation": (0,3), "temperature": (-80,80), "gaussian_blur": (0,20), "motion_blur": (1,31), "defocus": (0,20), "gaussian_noise": (0,80), "poisson_noise": (1,100), "jpeg": (5,100), "pixelation": (.03,1), "sharpness": (0,3)}
        low, high = bounds.get(self.name, (0,1))
        if self.minimum < low or self.maximum > high:
            raise ValueError(f"{self.name}: permitted range is {low}..{high}")
        return self

class Element(BaseModel):
    kind: Literal["field", "label", "graphic"] = "field"
    field: str = "given_names"
    text: str = "Label"
    x: int = Field(default=40, ge=0)
    y: int = Field(default=120, ge=60)
    width: int = Field(default=500, ge=20, le=4000)
    height: int = Field(default=55, ge=12, le=2000)
    font_size: int = Field(default=24, ge=8, le=150)
    color: str = "#172438"
    align: Literal["left", "center", "right"] = "left"
    spacing: int = Field(default=0, ge=0, le=20)
    bold: bool = True
    show_label: bool = False
    word_spacing: int = Field(default=0, ge=0, le=40)
    text_case: Literal["original","upper","lower","title"] = "upper"

    @model_validator(mode="after")
    def default_sex_case(self):
        if self.kind=="field" and self.field=="sex" and "text_case" not in self.model_fields_set:self.text_case="title"
        return self

    @field_validator("color")
    @classmethod
    def valid_color(cls,value):
        ImageColor.getrgb(value)
        return value

class Template(BaseModel):
    reference_id: str | None = None
    background_image: str | None = Field(default=None,pattern=r"^[a-f0-9]{64}$")
    width: int = Field(default=1000, ge=400, le=4000)
    height: int = Field(default=700, ge=400, le=4000)
    background: str = "#edf2f7"
    font: Literal["sans", "serif", "mono"] = "sans"
    elements: list[Element] = Field(default_factory=lambda: [Element(field=f, y=120+i*72, height=60, width=900) for i,f in enumerate(FIELDS)], max_length=100)
    values: dict[str, list[str]] = Field(default_factory=dict)
    date_format: Literal["%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"] = "%d/%m/%Y"
    identifier_length: int = Field(default=7, ge=5, le=18)
    data: ParaguayanData = Field(default_factory=ParaguayanData)
    texture: bool = True

    @field_validator("background")
    @classmethod
    def valid_background(cls,value):
        ImageColor.getrgb(value)
        return value

    @model_validator(mode="after")
    def validate_layout(self):
        for item in self.elements:
            if item.x + item.width > self.width or item.y + item.height > self.height-60:
                raise ValueError("Element outside content area (60px banners reserved)")
        if not set(FIELDS).issubset({e.field for e in self.elements if e.kind == "field"}):
            raise ValueError("All seven experimental fields are required")
        fields=[e.field for e in self.elements if e.kind=="field"]
        if len(fields)!=len(set(fields)):raise ValueError("Each field must appear once to keep ground truth unambiguous")
        for index,element in enumerate(self.elements):
            for other in self.elements[index+1:]:
                if max(element.x,other.x)<min(element.x+element.width,other.x+other.width) and max(element.y,other.y)<min(element.y+element.height,other.y+other.height):raise ValueError("Template element areas must not overlap")
        if any(not values or any(len(v)>500 for v in values) for values in self.values.values()):
            raise ValueError("Value lists must be nonempty; values max 500 characters")
        if any(value.upper() not in ["M","F","MASCULINO","FEMENINO"] for value in self.values.get("sex",[])):raise ValueError("Synthetic sex values must be MASCULINO or FEMENINO (M/F aliases supported)")
        if any(not v.isascii() or not v.isdigit() or len(v)!=self.identifier_length for v in self.values.get("document_number",[])):
            raise ValueError("Experimental identifiers must match the configured digit count (seven by default)")
        if self.identifier_length not in [5,7,8,9,10,11,12,13,14,15,16,17,18]:raise ValueError("Use seven digits; legacy configurations remain readable")
        return self
