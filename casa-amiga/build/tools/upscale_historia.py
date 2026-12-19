# Upscale IA (FSRCNN x2) de las fotos del video "Historia de Casa Amiga" -> assets/fotos-hist (lado largo hasta 3840, conserva proporción)
import cv2, os
from multiprocessing import Pool
M='../material/'
F={'terreno':'zip-montaje/montaje-17.jpg','bambu':'zip-montaje/montaje-03.jpg','obra-1':'zip-montaje/montaje-18.jpg',
 'obra-2':'zip-montaje/montaje-19.jpg','obra-3':'zip-montaje/montaje-08.jpg','obra-4':'zip-montaje/montaje-06.jpg',
 'galeria-luz':'fotos-2/02-galeria-general-iluminada-vertical.jpg','galeria-2':'fotos-7-drive-dic/IMG-20261119-WA0054.jpg',
 'retratos':'fotos-7-drive-dic/IMG-20261206-WA0027.jpg','ilustraciones':'fotos-1/06-ilustraciones-abeja-orquidea-dientedeleon.jpg',
 'ceramica':'fotos-7-drive-dic/20261206_182229.jpg','vasija':'fotos-7-drive-dic/20261206_183229.jpg','plantas':'fotos-8-duena-navidad/maceta-buda.jpg',
 'bonsai':'fotos-6-fin-de-ano/13.jpg','ropa':'fotos-7-drive-dic/20261206_174942.jpg','tiedye':'fotos-3/03-camisetas-tie-dye.jpg',
 'm-alima':'fotos-8-duena-navidad/alima.jpg','m-montana':'fotos-8-duena-navidad/montana-cafe.jpg','m-hizca':'fotos-8-duena-navidad/hizca-corset.jpg',
 'm-origen':'fotos-8-duena-navidad/tomaseca-origen.jpg','m-rhipsalis':'fotos-8-duena-navidad/rhipsalis-collares.jpg','m-pargo':'fotos-1/19-pargo-viche-hongo-luz.jpg',
 'gordo-1':'fotos-8-duena-navidad/gordo-puerta-1.jpg','gordo-2':'fotos-8-duena-navidad/gordo-puerta-2.jpg','gordo-3':'fotos-8-duena-navidad/gordo-puerta-sonrie.jpg',
 'cabana':'fotos-3/04-cabana-atardecer-perro.jpg','entrada-noche':'fotos-1/15-entrada-letrero-noche.jpg','calendario':'fotos-8-duena-navidad/calendario-2027.jpg',
 'libro':'fotos-8-duena-navidad/libro-ilustrado.jpg','hongo':'fotos-6-fin-de-ano/05.jpg','casa-suculenta':'fotos-8-duena-navidad/bulldog-blanco.jpg'}
_sr=None
def sr():
    global _sr
    if _sr is None:
        cv2.setNumThreads(1); _sr=cv2.dnn_superres.DnnSuperResImpl_create(); _sr.readModel('/tmp/sr/FSRCNN_x2.pb'); _sr.setModel('fsrcnn',2)
    return _sr
def job(kv):
    k,f=kv; dst=f'assets/fotos-hist/{k}.jpg'
    if os.path.exists(dst): return
    img=cv2.imread(M+f)
    if max(img.shape[:2])<2600: img=sr().upsample(img)
    h,w=img.shape[:2]; s=min(1,3840/max(h,w))
    if s<1: img=cv2.resize(img,(round(w*s),round(h*s)),interpolation=cv2.INTER_AREA)
    b=cv2.GaussianBlur(img,(0,0),1.2); img=cv2.addWeighted(img,1.3,b,-.3,0)
    cv2.imwrite(dst,img,[cv2.IMWRITE_JPEG_QUALITY,93])
if __name__=='__main__':
    os.makedirs('assets/fotos-hist',exist_ok=True)
    with Pool(4) as p: list(p.imap_unordered(job,F.items()))
    print('listo',len(F))
