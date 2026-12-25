# pth (zip+pickle) -> ONNX a mano, sin torch: SRVGGNetCompact 64 canales, 32 convs, x4
import zipfile,pickle,numpy as np,io,onnx
from onnx import helper as H,numpy_helper as N,TensorProto as T
z=zipfile.ZipFile('x4v3.pth'); root=[n for n in z.namelist() if n.endswith('data.pkl')][0][:-8]
class St:
    def __init__(s,k,n): s.k,s.n=k,n
def rebuild(st,off,size,stride,*a):
    d=np.frombuffer(z.read(root+'data/'+st.k),st.t); n=int(np.prod(size)); return d[off:off+n].reshape(size).copy()
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if n=='_rebuild_tensor_v2': return rebuild
        if n=='_rebuild_parameter': return lambda d,*a:d
        if n=='OrderedDict':
            from collections import OrderedDict; return OrderedDict
        if n in('FloatStorage','HalfStorage'): return n
        raise pickle.UnpicklingError(m+n)
    def persistent_load(s,p): x=St(p[2],p[4]); x.t=np.float32 if p[1]=='FloatStorage' else np.float16; return x
d=U(io.BytesIO(z.read(root+'data.pkl'))).load(); d=d.get('params',d)
ks=sorted({int(k.split('.')[1]) for k in d}); nodes=[];ini=[];x='x'
for i in ks:
    w=d[f'body.{i}.weight'].astype(np.float32)
    if w.ndim==4:
        ini+= [N.from_array(w,f'w{i}'),N.from_array(d[f'body.{i}.bias'].astype(np.float32),f'b{i}')]
        nodes.append(H.make_node('Conv',[x,f'w{i}',f'b{i}'],[f'c{i}'],pads=[1,1,1,1],kernel_shape=[3,3]))
    else:
        ini.append(N.from_array(w.reshape(-1,1,1),f'w{i}')); nodes.append(H.make_node('PRelu',[x,f'w{i}'],[f'c{i}']))
    x=f'c{i}'
nodes.append(H.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'))
ini+=[N.from_array(np.float32([1,1,4,4]),'sc')]
nodes.append(H.make_node('Resize',['x','','sc'],['up'],mode='nearest',nearest_mode='floor',coordinate_transformation_mode='asymmetric'))
nodes.append(H.make_node('Add',['ps','up'],['y']))
g=H.make_graph(nodes,'g',[H.make_tensor_value_info('x',T.FLOAT,[1,3,None,None])],[H.make_tensor_value_info('y',T.FLOAT,[1,3,None,None])],ini)
m=H.make_model(g,opset_imports=[H.make_opsetid('',17)]); m.ir_version=9; onnx.checker.check_model(m); onnx.save(m,'x4v3.onnx'); print('ok',len(ks))
