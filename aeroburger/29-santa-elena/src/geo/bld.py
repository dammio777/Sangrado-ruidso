import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.compute as pc, numpy as np, shapely, cv2, math, time
t0=time.time(); s3=fs.S3FileSystem(anonymous=True,region='us-west-2'); W,S,E,N=-75.612,6.195,-75.485,6.30
d=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/theme=buildings/type=building/",filesystem=s3,format='parquet')
f=(pc.field('bbox','xmin')<E)&(pc.field('bbox','xmax')>W)&(pc.field('bbox','ymin')<N)&(pc.field('bbox','ymax')>S)
t=d.to_table(columns=['geometry','height','num_floors'],filter=f); print(t.num_rows,time.time()-t0)
g=shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False)); hh=t['height'].to_numpy(zero_copy_only=False).astype(float); nf=t['num_floors'].to_numpy(zero_copy_only=False).astype(float)
print('con altura',np.isfinite(hh).mean(),'pisos',np.isfinite(nf).mean(),np.nanpercentile(hh,[50,90,99,100]))
import pickle; pickle.dump((shapely.to_wkb(g),hh,nf),open('bld.pkl','wb')); print(time.time()-t0)
