import copy
import io
import math
import cv2
import numpy as np
import albumentations as A
from PIL import Image, ImageEnhance, ImageFilter
from .synthetic import mark_synthetic,font

def transform(image, spatial, pipeline, seed, synthetic=False, allow_occlusion=False, document_polygon=None):
    rng=np.random.default_rng(seed)
    image=image.convert("RGB")
    annotations=copy.deepcopy(spatial)
    applied=[]
    for step in sorted(pipeline,key=lambda s:s.order):
        if not step.enabled or rng.random()>step.probability:
            continue
        value=float(rng.uniform(step.minimum,step.maximum))*step.intensity
        name=step.name
        w,h=image.size
        arr=np.asarray(image).copy()
        matrix=None
        params={"value":value}
        if name in ["rotation","scale","translation","affine","perspective"]:
            if name=="rotation":
                # Expand the canvas, preserving all document fields.
                angle=math.radians(value)
                nw=math.ceil(w*abs(math.cos(angle))+h*abs(math.sin(angle)))
                nh=math.ceil(h*abs(math.cos(angle))+w*abs(math.sin(angle)))
                matrix=np.vstack([cv2.getRotationMatrix2D((w/2,h/2),value,1),[0,0,1]])
                matrix[:2,2]+=[(nw-w)/2,(nh-h)/2]
            elif name=="perspective":
                inset=abs(value)*min(w,h)
                src=np.float32([[0,0],[w,0],[w,h],[0,h]])
                dst=np.float32([[inset,inset/2],[w-inset,0],[w,h-inset],[0,h]])
                matrix=cv2.getPerspectiveTransform(src,dst); nw,nh=w,h
                params.update(corner_displacement_fraction=value,corner_displacement_pixels=inset,reference_length="minimum_image_dimension",source_corners=src.tolist(),destination_corners=dst.tolist())
            elif name=="scale":
                factor=max(.1,value); nw,nh=round(w*factor),round(h*factor)
                matrix=np.diag([nw/w,nh/h,1.])
            elif name=="translation":
                dx,dy=round(value*w),round(value*h); nw,nh=w+abs(dx),h+abs(dy)
                matrix=np.array([[1,0,max(0,dx)],[0,1,max(0,dy)],[0,0,1]],dtype=float)
            else:
                shear=value; nw,nh=w+math.ceil(abs(shear)*h),h
                matrix=np.array([[1,shear,max(0,-shear*h)],[0,1,0],[0,0,1]],dtype=float)
            if nw*nh>32000000:
                raise ValueError("Output exceeds pixel budget")
            arr=cv2.warpPerspective(arr,matrix,(nw,nh),borderValue=(245,245,245))
            params["matrix"]=matrix.tolist(); params["output_size"]=[nw,nh]
            for annotation in annotations:
                points=np.array(annotation["polygon"],dtype=float)
                projected=np.column_stack([points,np.ones(len(points))])@matrix.T
                annotation["polygon"]=(projected[:,:2]/projected[:,2:]).tolist()
        elif name in ["resolution","pixelation"]:
            factor=max(.03,min(1,value)); small=(max(1,round(w*factor)),max(1,round(h*factor)))
            image=image.resize(small,Image.Resampling.LANCZOS)
            if name=="pixelation":
                image=image.resize((w,h),Image.Resampling.NEAREST)
            else:
                for a in annotations:
                    a["polygon"]=[[x*small[0]/w,y*small[1]/h] for x,y in a["polygon"]]
            arr=np.asarray(image)
        elif name=="optical_distortion":
            # Replay records the actual distortion map parameters. Keypoints are
            # transformed by the same Albumentations operation as the image.
            points=[p for a in annotations for p in a["polygon"]]
            aug=A.ReplayCompose([A.OpticalDistortion(distort_limit=(value,value),p=1)],keypoint_params=A.KeypointParams(format="xy",remove_invisible=False))
            optical_seed=int(rng.integers(2**31))
            aug.set_random_seed(optical_seed)
            result=aug(image=arr,keypoints=points)
            arr=result["image"]
            cursor=0
            for a in annotations:
                count=len(a["polygon"]); a["polygon"]=[list(p[:2]) for p in result["keypoints"][cursor:cursor+count]]; cursor+=count
            params["distortion"]=value
            params["seed"]=optical_seed
        elif name=="specular_glare":
            fraction=value
            document_mask=np.ones((h,w),np.uint8)
            if document_polygon is not None:
                document_mask[:]=0;cv2.fillPoly(document_mask,[np.array(document_polygon,dtype=np.int32)],1)
            if not document_mask.any():document_mask[:]=1;document_polygon=None
            y_indices,x_indices=np.nonzero(document_mask)
            span_x=max(1,int(x_indices.max()-x_indices.min()));span_y=max(1,int(y_indices.max()-y_indices.min()))
            cx=float(x_indices.mean())+float(rng.uniform(-.15,.15))*span_x
            cy=float(y_indices.mean())+float(rng.uniform(-.15,.15))*span_y
            distance=((x_indices-cx)/span_x)**2+((y_indices-cy)/span_y)**2
            affected=max(1,round(fraction*len(x_indices)))
            chosen=np.argpartition(distance,affected-1)[:affected]
            mask=np.zeros((h,w),bool);mask[y_indices[chosen],x_indices[chosen]]=True
            arr[mask]=255
            params.update(requested_area_fraction=fraction,affected_area_fraction=affected/len(x_indices),affected_image_fraction=float(mask.mean()),center=[cx,cy],area_basis="document_polygon" if document_polygon is not None else "image_canvas_proxy",document_polygon=document_polygon)
        elif name in ["brightness","contrast","saturation","sharpness"]:
            enhancer={"brightness":ImageEnhance.Brightness,"contrast":ImageEnhance.Contrast,"saturation":ImageEnhance.Color,"sharpness":ImageEnhance.Sharpness}[name]
            arr=np.asarray(enhancer(image).enhance(max(0,value)))
        elif name=="gamma":
            arr=np.clip(255*(arr.astype(float)/255)**max(.1,value),0,255).astype(np.uint8)
        elif name=="temperature":
            arr=arr.astype(float); arr[:,:,0]+=value; arr[:,:,2]-=value
        elif name=="grayscale":
            arr=np.asarray(image.convert("L").convert("RGB"))
        elif name=="gaussian_blur":
            if value>0:arr=cv2.GaussianBlur(arr,(0,0),sigmaX=value,sigmaY=value)
            params["standard_deviation"]=value
        elif name=="defocus":
            arr=np.asarray(image.filter(ImageFilter.GaussianBlur(max(0,value))))
        elif name=="motion_blur":
            kernel=max(1,int(value))|1; k=np.zeros((kernel,kernel)); k[kernel//2,:]=1/kernel
            arr=cv2.filter2D(arr,-1,k); params["kernel_size"]=kernel
        elif name=="gaussian_noise":
            arr=arr.astype(float)+rng.normal(0,abs(value),arr.shape)
        elif name=="poisson_noise":
            rate=max(1,value); arr=rng.poisson(arr.astype(float)/255*rate)/rate*255
        elif name=="salt_pepper":
            mask=rng.random((h,w)); arr[mask<value/2]=0; arr[mask>1-value/2]=255
        elif name=="jpeg":
            buffer=io.BytesIO(); quality=max(5,min(100,round(value))); image.save(buffer,"JPEG",quality=quality)
            arr=np.asarray(Image.open(io.BytesIO(buffer.getvalue())).convert("RGB")); params["quality"]=quality
        else:
            yy,xx=np.mgrid[0:h,0:w]; strength=abs(value)
            if name=="occlusion":
                if not allow_occlusion:
                    raise ValueError("Occlusion requires explicit authorization")
                ow,oh=max(1,int(w*strength)),max(1,int(h*strength))
                x,y=int(rng.integers(max(1,w-ow+1))),int(rng.integers(max(1,h-oh+1)))
                arr[y:y+oh,x:x+ow]=40; params["rectangle"]=[x,y,ow,oh]
                for a in annotations:
                    polygon=np.array(a["polygon"],np.float32)
                    rect=np.float32([[x,y],[x+ow,y],[x+ow,y+oh],[x,y+oh]])
                    area,_=cv2.intersectConvexConvex(polygon,rect)
                    a["visibility"]*=max(0,1-area/max(1,cv2.contourArea(polygon)))
            elif name in ["glare","localized_light"]:
                cx,cy=float(rng.uniform(0,w)),float(rng.uniform(0,h)); radius=min(w,h)*.25
                mask=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*radius**2))*strength
                arr=arr.astype(float)*(1-mask[:,:,None])+255*mask[:,:,None]
                params.update(center=[cx,cy],radius=radius)
            else:
                if name=="underexposure": mask=np.full((h,w),1-strength*.9)
                elif name=="overexposure": mask=np.full((h,w),1+strength*2)
                elif name in ["shadow","partial_darkness"]: mask=1-strength*(xx<w*.5)*.85
                else: mask=1-strength*.85*(xx/max(1,w-1))
                arr=arr.astype(float)*mask[:,:,None]
        image=Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
        for a in annotations:
            poly=np.array(a["polygon"],np.float32)
            bounds=np.float32([[0,0],[image.width,0],[image.width,image.height],[0,image.height]])
            area,_=cv2.intersectConvexConvex(poly,bounds)
            visible=min(1.,max(0.,area/max(1,cv2.contourArea(poly))))
            if not allow_occlusion and visible<.98:
                raise ValueError("Transformation would crop an annotated field")
            a["visibility"]=min(a.get("visibility",1),visible)
            a["occluded"]=a["visibility"]<.98
        applied.append({"name":name,"parameters":params,"order":step.order})
    if synthetic:
        minimum_width=font(8).getbbox("DOCUMENTO SINTÉTICO — SIN VALIDEZ")[2]+10
        if image.width<minimum_width:
            original_width=image.width
            left=(minimum_width-original_width)//2
            expanded=Image.new("RGB",(minimum_width,image.height),"white");expanded.paste(image,(left,0));image=expanded
            for a in annotations:a["polygon"]=[[x+left,y] for x,y in a["polygon"]]
            applied.append({"name":"synthetic_banner_width_padding","parameters":{"left":left,"right":minimum_width-left-original_width},"order":len(pipeline)})
        # Never paint a mandatory banner over a field after downscaling/warping.
        banner=max(26,round(image.height*.07))
        if any(y<banner or y>image.height-banner for a in annotations for _,y in a["polygon"]):
            padding=max(40,round(image.height*.09))
            expanded=Image.new("RGB",(image.width,image.height+2*padding),"white")
            expanded.paste(image,(0,padding)); image=expanded
            for a in annotations: a["polygon"]=[[x,y+padding] for x,y in a["polygon"]]
            applied.append({"name":"synthetic_banner_padding","parameters":{"top":padding,"bottom":padding},"order":len(pipeline)})
        image=mark_synthetic(image)
    return image,annotations,applied

def default_profiles():
    presets={"Low Light":("underexposure",.2,.6),"High Light":("overexposure",.1,.4),"Gaussian Blur":("gaussian_blur",.5,3),"Motion Blur":("motion_blur",3,11),"Rotation":("rotation",-12,12),"Perspective Distortion":("perspective",.02,.12),"JPEG Compression":("jpeg",20,75),"Low Resolution":("resolution",.3,.7),"Noise":("gaussian_noise",3,20),"Glare":("glare",.1,.5)}
    result={name:[{"name":n,"minimum":lo,"maximum":hi,"order":0}] for name,(n,lo,hi) in presets.items()}
    for name,factor in [("mild",.4),("moderate",.7),("severe",1.)]:
        result[name]=[{"name":"rotation","minimum":-12*factor,"maximum":12*factor,"order":0},{"name":"brightness","minimum":1-.6*factor,"maximum":1+.2*factor,"order":1},{"name":"gaussian_noise","minimum":2*factor,"maximum":25*factor,"order":2},{"name":"gaussian_blur","minimum":.2,"maximum":3*factor,"order":3}]
    result["Mixed Degradation"]=result["moderate"]
    return result
