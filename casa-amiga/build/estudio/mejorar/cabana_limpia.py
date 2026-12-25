# Prepara la foto de la cabaña: empareja la franja oscura de arriba, quita la unión de la tarima y desenfoca la repisa vieja del interior.
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]).astype(np.float32); h, w = im.shape[:2]; g = im.mean(2); f = np.median(g[:, int(.6 * w):int(.8 * w)], 1); s = int(.09 * h) + int(np.argmax(np.diff(f[int(.09 * h):int(.12 * h)]))) + 1
k = np.clip(np.median(im[s + 2:s + 12].mean(0) / (im[s - 12:s - 2].mean(0) + 2), axis=(0, 1)), 1, 2.2); r = np.ones(h, np.float32); r[:s] = 1 + (k - 1) * np.linspace(.35, 1, s); im = np.clip(im * r[:, None, None], 0, 255); print('union', s, 'ganancia', round(float(k), 2))
m = np.zeros((h, w), np.float32); m[int(.335 * h):int(.752 * h), int(.446 * w):int(.578 * w)] = 1; m = cv2.GaussianBlur(m, (0, 0), 7)[..., None]; im = im * (1 - m) + cv2.GaussianBlur(im, (0, 0), 7.5) * m
cv2.imwrite(sys.argv[2], im[:int(.829 * h)].astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
