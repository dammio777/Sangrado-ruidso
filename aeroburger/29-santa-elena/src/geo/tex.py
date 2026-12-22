# Sentinel-2 (color real, 10 m) -> recorte, deshaze, SR x4 -> rejilla Mercator 2x del DEM
import rasterio,numpy as np,math,time
from rasterio.warp import transform_bounds,reproject,Resampling
from rasterio.windows import from_bounds
from rasterio.transform import from_origin
from PIL import Image
u="/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/N/VM/2024/1/S2B_18NVM_20240123_0_L2A/TCI.tif"
W,S,E,N=-75.64,6.15,-75.42,6.33
with rasterio.open(u) as r:
    b=transform_bounds('EPSG:4326',r.crs,W-.002,S-.002,E+.002,N-0.0005+.0); w=from_bounds(*b,r.transform).round_offsets().round_lengths()
    a=r.read(window=w); tr=r.window_transform(w); crs=r.crs
print(a.shape); a=a.transpose(1,2,0)
np.save('raw.npy',a)
np.save('raw_tr.npy',np.array(tr)[:6]); open('crs.txt','w').write(crs.to_string())
