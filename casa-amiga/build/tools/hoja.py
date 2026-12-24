# Hoja de contacto: python3 hoja.py <salida.png> <alto> <img…>
import sys, cv2, numpy as np
o, h, L = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; I = []
for f in L: i = cv2.imread(f); i = cv2.resize(i, (round(i.shape[1] * h / i.shape[0]), h), interpolation=cv2.INTER_AREA); cv2.putText(i, f.split('_')[-1][:4], (6, 18), 0, .5, (0, 0, 0), 2); I.append(i)
k = int(1900 // I[0].shape[1]); R = [I[a:a + k] for a in range(0, len(I), k)]; z = np.full_like(I[0], 255); [r.append(z) for r in R if len(R) > 1 for _ in range(k - len(r))]; cv2.imwrite(o, np.vstack([np.hstack(r) for r in R]))
