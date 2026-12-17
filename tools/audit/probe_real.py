import torch, torch.nn.functional as F, numpy as np, sys, glob
sys.path.insert(0, r'C:\Users\MyBook Hype\AppData\Local\hermes\cache\scratch')
from unet_ref import StandardUNet
import cv2, os

sd = torch.load(r'C:\Users\MyBook Hype\Downloads\unet_scratch_10shot_s42.pt', map_location='cpu', weights_only=False)
m = StandardUNet(4); m.load_state_dict(sd); m.eval()

MEAN = np.array([0.485,0.456,0.406], np.float32)
STD  = np.array([0.229,0.224,0.225], np.float32)

def prep(p, W=896, H=504):
    img = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (W,H), interpolation=cv2.INTER_AREA)
    x = (img.astype(np.float32)/255.0 - MEAN)/STD
    return torch.from_numpy(x.transpose(2,0,1)).unsqueeze(0), img

root = r'C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team\RAW_IMAGE_PARTS\PARTS'
groups = {
 'FLASH':        glob.glob(os.path.join(root,'*','*FLASH*','*.jpg')),
 'MINUS_COLLAR': glob.glob(os.path.join(root,'*','*MINUS*','*.jpg')),
 'SHORT_MOLD':   glob.glob(os.path.join(root,'*','*SHORT*','*.jpg')),
 'OK':           glob.glob(os.path.join(root,'*','*OK*','*.jpg')),
}
print('available:', {k: len(v) for k,v in groups.items()})
for name, files in groups.items():
    if not files: continue
    for p in files[:5]:
        x, img = prep(p)
        with torch.no_grad():
            lg = m(x); p4 = F.softmax(lg,1)
            pred = lg.argmax(1)
        cnt = torch.bincount(pred.flatten(), minlength=4)
        tot = cnt.sum().item()
        pct = [round(float(c)/tot*100,2) for c in cnt]
        print('%-13s %-42s pred%% %s  maxprob %.3f' % (
            name, os.path.basename(p)[:42], pct, float(p4.max())))
