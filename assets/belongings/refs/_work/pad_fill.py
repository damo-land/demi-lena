import cv2, numpy as np, sys
im = cv2.imread(sys.argv[1]).astype(np.float32); lab = np.load(sys.argv[2])
g = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY)
m = np.isin(lab, [318, 509, 701, 990]).astype(np.uint8) * 255
m = cv2.dilate(m, np.ones((35, 35), np.uint8))
# body colour: smooth field from dark pixels only (normalized convolution), so pads don't bleed in
body = ((g < 75) & (m == 0)).astype(np.float32)
k = (151, 151)
num = cv2.GaussianBlur(im * body[..., None], k, 0)
den = cv2.GaussianBlur(body, k, 0)[..., None] + 1e-6
field = num / den
rng = np.random.default_rng(3)
field += rng.normal(0, 1.6, field.shape[:2])[..., None]
alpha = cv2.GaussianBlur((m > 0).astype(np.float32), (9, 9), 0)[..., None]
out = im * (1 - alpha) + field * alpha
out = np.clip(out, 0, 255).astype(np.uint8)
cv2.imwrite(sys.argv[3], out)
cv2.imwrite(sys.argv[3].replace('.png', '_zoom.png'), out[400:1300, 500:2100])
