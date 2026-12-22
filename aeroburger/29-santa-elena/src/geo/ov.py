import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.compute as pc, sys, json, pickle, shapely
s3=fs.S3FileSystem(anonymous=True,region='us-west-2')
W,S,E,N=-75.60,6.18,-75.44,6.31
th,ty,cols=sys.argv[1:4]
d=ds.dataset(f"overturemaps-us-west-2/release/2026-12-16.0/theme={th}/type={ty}/",filesystem=s3,format='parquet')
f=(pc.field('bbox','xmin')<E)&(pc.field('bbox','xmax')>W)&(pc.field('bbox','ymin')<N)&(pc.field('bbox','ymax')>S)
t=d.to_table(columns=cols.split(','),filter=f).to_pylist()
pickle.dump(t,open(f'{ty}.pkl','wb')); print(ty,len(t))
