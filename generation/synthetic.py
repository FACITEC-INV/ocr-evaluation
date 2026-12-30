import hashlib
import importlib.metadata
import random
import json
import unicodedata
from datetime import date, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from faker import Faker
from .schemas import Template, FIELDS
from . import __version__

def load_catalog():
    from .research_schemas import ParaguayCatalog
    return ParaguayCatalog.model_validate_json((Path(__file__).parent / "catalog.json").read_text(encoding="utf-8"))


def normalized_truth(truth):
    return {key:" ".join("".join(c for c in unicodedata.normalize("NFD",value) if not unicodedata.combining(c)).upper().split()) for key,value in truth.items()}

DOCUMENT_LABELS = {"given_names": "NOMBRES", "surnames": "APELLIDOS", "date_of_birth": "FECHA DE NACIMIENTO", "place_of_birth": "LUGAR DE NACIMIENTO", "expiration_date": "FECHA DE VENCIMIENTO", "sex": "SEXO", "document_number": "NUMERO DE DOCUMENTO"}

def reference_layout():
    """Original experimental layout inspired only by generic field placement."""
    from .schemas import Element
    positions=[("surnames",40,100,620),("given_names",40,165,620),("date_of_birth",40,245,450),("sex",540,245,140),("place_of_birth",40,325,620),("expiration_date",40,405,500),("document_number",720,485,230)]
    elements=[Element(field=field,x=x,y=y,width=width,height=55,font_size=25) for field,x,y,width in positions]
    elements.extend([Element(kind="label",text="REGISTRO EXPERIMENTAL OCR",x=40,y=65,width=650,height=28,font_size=20),Element(kind="graphic",x=720,y=110,width=230,height=330)])
    return Template(width=1000,height=630,background="#eff3f8",elements=elements)

def package_version(name):
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None

def versions():
    fonts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__).parent/"fonts").glob("*.ttf")}
    return {name: package_version(name) for name in ["Pillow", "numpy", "opencv-python-headless", "albumentations", "Faker", "pandas"]} | {"generator": __version__,"font_sha256":fonts}

def font(size, family="sans", bold=False):
    names = {"sans": ["DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf"], "serif": ["DejaVuSerif.ttf", "C:/Windows/Fonts/times.ttf"], "mono": ["DejaVuSansMono.ttf", "C:/Windows/Fonts/consola.ttf"]}
    if bold:
        names={"sans":["DejaVuSans-Bold.ttf","C:/Windows/Fonts/arialbd.ttf"],"serif":["DejaVuSerif-Bold.ttf","C:/Windows/Fonts/timesbd.ttf"],"mono":["DejaVuSansMono-Bold.ttf","C:/Windows/Fonts/consolab.ttf"]}
    names[family].insert(0,str(Path(__file__).parent/"fonts"/Path(names[family][0]).name))
    for name in names[family]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)

def mark_synthetic(image):
    image = image.convert("RGB")
    draw = ImageDraw.Draw(image)
    height = max(26, round(image.height*.07))
    text = "DOCUMENTO SINTÉTICO — SIN VALIDEZ"
    face = font(max(12, height//2))
    while draw.textbbox((0,0), text, font=face)[2] > image.width-8 and face.size>8:
        face = font(face.size-1)
    for y in [0, image.height-height]:
        draw.rectangle((0,y,image.width,y+height), fill="#7c1631")
        draw.text((image.width/2,y+height/2), text, fill="white", font=face, anchor="mm")
    return image

def render(template: Template, seed: int, identifier=None, catalog=None):
    rng = random.Random(seed)
    fake = Faker("es_ES")
    fake.seed_instance(seed)
    catalog=catalog or load_catalog()
    data=template.data
    birth=fake.date_between_dates(date_start=data.birth_start,date_end=data.birth_end)
    expiry=fake.date_between_dates(date_start=data.expiry_start,date_end=data.expiry_end)
    names=rng.choice(catalog.names)
    if rng.random()<data.compound_name_probability:names+=" "+rng.choice(catalog.names)
    surnames=rng.choice(catalog.surnames)
    if rng.random()<data.compound_surname_probability:surnames+=" "+rng.choice(catalog.surnames)
    number=identifier or "".join(rng.choices("0123456789",weights=data.digit_weights,k=template.identifier_length))
    if template.identifier_length not in [5,7] and identifier is None:number="000"+"".join(rng.choices("0123456789",weights=data.digit_weights,k=template.identifier_length-3))
    truth=dict(zip(FIELDS,[names,surnames,rng.choice(catalog.locations),"Masculino" if rng.random()<data.sex_m_probability else "Femenino",birth.strftime(template.date_format),expiry.strftime(template.date_format),number]))
    for key, values in template.values.items():
        truth[key] = rng.choice(values)
    truth["sex"]={"M":"Masculino","F":"Femenino","MASCULINO":"Masculino","FEMENINO":"Femenino"}[truth["sex"].upper()]
    if identifier is not None:truth["document_number"]=identifier
    if truth["place_of_birth"] not in catalog.locations:raise ValueError("Birthplace must come from the Paraguayan locality catalog")
    for field in ["date_of_birth","expiration_date"]:
        try:date_value=__import__("datetime").datetime.strptime(truth[field],template.date_format).date()
        except ValueError:raise ValueError("Invalid configured synthetic date") from None
        if field=="date_of_birth":birth=date_value
        else:expiry=date_value
    if expiry<=birth:raise ValueError("Expiry must be later than birth")
    for element in template.elements:
        if element.kind == "field" and element.field not in truth:
            truth[element.field] = "EXPERIMENTAL "+str(rng.randrange(100000))
    image = Image.new("RGB", (template.width,template.height), template.background)
    if template.background_image:
        from .backgrounds import background_path
        path=background_path(template.background_image)
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=template.background_image:raise ValueError("Background is missing or its checksum changed")
        with Image.open(path) as background:
            layer=background.convert("RGBA").resize(image.size,Image.Resampling.LANCZOS)
            image.paste(layer,(0,0),layer)
    draw = ImageDraw.Draw(image)
    if template.texture and not template.background_image:
        for _ in range(80):
            x,y = rng.randrange(template.width),rng.randrange(template.height)
            draw.ellipse((x,y,x+12,y+12), outline="#dbe3ec")
    spatial = []
    for element in template.elements:
        x,y,w,h = element.x,element.y,element.width,element.height
        if element.kind == "graphic":
            draw.rounded_rectangle((x,y,x+w,y+h), radius=8, fill="#b9cbd9")
            draw.ellipse((x+w*.3,y+h*.1,x+w*.7,y+h*.5), fill="#637d92")
            continue
        value = truth[element.field] if element.kind == "field" else element.text
        if element.text_case=="upper":value=value.upper()
        elif element.text_case=="lower":value=value.lower()
        elif element.text_case=="title":value=value.capitalize()
        if element.kind=="field":truth[element.field]=value
        label = DOCUMENT_LABELS.get(element.field, element.field.replace("_", " ").upper()) if element.kind == "field" and element.show_label else ""
        if label:
            draw.text((x,y),label,font=font(11,template.font),fill="#526277")
        text_y = y+16 if label else y
        size = min(element.font_size,h-18 if label else h-2)
        face = font(max(8,size),template.font,element.bold)
        def length():
            return sum(draw.textlength(c,font=face) for c in value)+max(0,len(value)-1)*element.spacing+value.count(" ")*element.word_spacing
        while length()>w-4 and face.size>8:
            face=font(face.size-1,template.font,element.bold)
        if length()>w-4:
            raise ValueError("Text does not fit template; enlarge the field")
        offset = {"left":0,"center":(w-length())/2,"right":w-length()}[element.align]
        cursor=x+offset
        for char in value:
            draw.text((cursor,text_y),char,font=face,fill=element.color)
            cursor+=draw.textlength(char,font=face)+element.spacing+(element.word_spacing if char==" " else 0)
        box = [x+offset,text_y,min(x+w,cursor),min(y+h,text_y+face.size+5)]
        spatial.append({"field":element.field if element.kind=="field" else None,"kind":element.kind,"text":value,"polygon":[[box[0],box[1]],[box[2],box[1]],[box[2],box[3]],[box[0],box[3]]],"visibility":1.0})
    return (image if template.background_image else mark_synthetic(image)),truth,spatial
