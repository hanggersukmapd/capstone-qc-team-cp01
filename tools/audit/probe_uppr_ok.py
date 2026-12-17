import torch, torch.nn.functional as F, numpy as np, sys, glob, cv2, os
sys.path.insert(0, r'C:\Users\MyBook Hype\AppData\Local\hermes\cache\scratch')
from unet_ref import StandardUNet
m = StandardUNet(4); m.load_state_dict(torch.load(r'C:\Users\MyBook Hype\Downloads\unet_scratch_10shot_s42.pt', map_location='cpu', weights_only=False)); m.eval()
MEAN=np.array([0.485,0.456,0.406],np.float32); STD=np.array([0.229,0.224,0.225],np.float32)
def prep(p,W=896,H=504):
    img=cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB); img=cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)
    return torch.from_numpy(((img.astype(np.float32)/255.0-MEAN)/STD).transpose(2,0,1)).unsqueeze(0)
root=r'C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team\RAW_IMAGE_PARTS\PARTS'
# same part as training (UPPR CVR) only
cands=glob.glob(os.path.join(root,'PART UPPR*','*','*.jpg'))
ok=[p for p in cands if 'OK' in p.upper() and 'NG' not in os.path.basename(p).upper()]
print('UPPR-CVR OK images found:', len(ok))
for p in sorted(ok)[:6]:
    with torch.no_grad(): pred=m(prep(p)).argmax(1)
    c=torch.bincount(pred.flatten(),minlength=4); t=c.sum().item()
    print('  %-45s defect-area %.2f%%  classes %s' % (os.path.basename(p)[:45], 100*float(c[1]+c[2]+c[3])/t, c.tolist()))
