import cv2, numpy as np, sys
im = cv2.imread(sys.argv[1]); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
dark = (g < 70).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
body = (lab == big).astype(np.uint8)
cnts, _ = cv2.findContours(body, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
hull = np.zeros_like(body); cv2.fillPoly(hull, [cv2.convexHull(cnts[0])], 1)
bright = ((g > 170) & (hull > 0)).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(bright)
pads = [(i, st[i], cen[i]) for i in range(1, n) if 8000 < st[i, cv2.CC_STAT_AREA] < 80000]
print(len(pads))
for i, s, c in sorted(pads, key=lambda p: p[2][1]): print(i, s[4], c.round())
np.save(sys.argv[2], lab)
