from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, model_validator, field_serializer

LEVELS=["mild","moderate","severe"]

RESEARCH_TRANSFORMS={
    "T01":{"name":"Low illumination","operation":"brightness","parameter":"brightness_factor","values":[.85,.65,.45],"bounds":[.1,1]},
    "T02":{"name":"High illumination","operation":"brightness","parameter":"brightness_factor","values":[1.15,1.35,1.55],"bounds":[1,3]},
    "T03":{"name":"Gaussian blur","operation":"gaussian_blur","parameter":"standard_deviation","values":[.5,1.5,3.],"bounds":[0,20]},
    "T04":{"name":"Motion blur","operation":"motion_blur","parameter":"kernel_size","values":[3,7,15],"bounds":[1,31]},
    "T05":{"name":"Rotation","operation":"rotation","parameter":"angle_degrees","values":[5,15,30],"bounds":[-45,45]},
    "T06":{"name":"Perspective distortion","operation":"perspective","parameter":"corner_displacement","values":[.03,.07,.12],"bounds":[0,.25]},
    "T07":{"name":"Specular glare","operation":"specular_glare","parameter":"affected_area_fraction","values":[.05,.1,.2],"bounds":[.001,.5]},
    "T08":{"name":"Resolution reduction","operation":"resolution","parameter":"scale_factor","values":[.75,.5,.25],"bounds":[.1,1]},
}

ACTIVE_RESEARCH_CODES=[code for code in RESEARCH_TRANSFORMS if code!="T07"]

class ExperimentSelection(BaseModel):
    enabled: bool=True
    transformations:list[str]=Field(default_factory=lambda:ACTIVE_RESEARCH_CODES.copy(),max_length=8)
    levels:list[Literal["mild","moderate","severe"]]=Field(default_factory=lambda:LEVELS.copy(),max_length=3)
    parameters:dict[str,dict[str,float]]=Field(default_factory=dict)

    @model_validator(mode="after")
    def valid_matrix(self):
        import math
        if len(set(self.transformations))!=len(self.transformations) or len(set(self.levels))!=len(self.levels):raise ValueError("Repeated transformations or severities")
        if self.enabled and (not self.transformations or not self.levels):raise ValueError("Select at least one transformation and severity")
        for code in set(self.transformations)|set(self.parameters):
            if code not in RESEARCH_TRANSFORMS:raise ValueError("Unknown research transformation")
        for code,levels in self.parameters.items():
            low,high=RESEARCH_TRANSFORMS[code]["bounds"]
            for level,value in levels.items():
                if level not in LEVELS or not math.isfinite(value) or not low<=value<=high:raise ValueError(f"Invalid parameter for {code}")
                if code=="T04" and (value!=int(value) or int(value)%2!=1):raise ValueError("Motion kernel must be an odd integer")
        return self

class ParaguayanData(BaseModel):
    sex_m_probability:float=Field(default=.5,ge=0,le=1)
    compound_name_probability:float=Field(default=.6,ge=0,le=1)
    compound_surname_probability:float=Field(default=.8,ge=0,le=1)
    birth_start:date=date(1960,1,1)
    birth_end:date=date(2007,12,31)
    expiry_start:date=date(2027,1,1)
    expiry_end:date=date(2040,12,31)
    digit_weights:list[float]=Field(default_factory=lambda:[1.]*10,min_length=10,max_length=10)
    unique_identifiers:bool=False
    normalize:bool=True
    @field_serializer("birth_start","birth_end","expiry_start","expiry_end")
    def serialize_date(self,value):return value.isoformat()
    @model_validator(mode="after")
    def valid_data(self):
        import math
        if self.birth_start>self.birth_end or self.expiry_start>self.expiry_end or self.expiry_start<=self.birth_end:raise ValueError("Expiry interval must follow the valid birth interval")
        if any(not math.isfinite(x) or x<0 for x in self.digit_weights) or not math.isfinite(sum(self.digit_weights)) or sum(self.digit_weights)<=0:raise ValueError("Invalid digit distribution")
        return self

class ParaguayCatalog(BaseModel):
    names:list[str]=Field(min_length=1,max_length=10000)
    surnames:list[str]=Field(min_length=1,max_length=10000)
    locations:list[str]=Field(min_length=1,max_length=10000)
    @model_validator(mode="after")
    def valid_strings(self):
        if any(not text.strip() or len(text)>150 for values in [self.names,self.surnames,self.locations] for text in values):raise ValueError("Catalog values must contain 1..150 characters")
        return self
