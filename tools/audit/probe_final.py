import torch, torch.nn.functional as F, numpy as np, sys, glob, cv2, os
sys.path.insert(0, r'C:\Users\MyBook Hype\AppData\Local\hermes\cache\scratch')
from unet_ref import StandardUNet
sd = torch.load(r'C:\Users\MyBook Hype\Downloads\unet_scratch_10shot_s42.pt', map_location='cpu', weights_only=False)
m = StandardUNet(4); m.load_state_dict(sd); m.eval()
MEAN=np.array([0.485,0.456,0.406],np.float32); STD=np.array([0.229,0.224,0.225],np.float32)

# ---- 1) prove notebook's metric convention inflates mIoU ----
def compute_image_metrics(pred_mask, gt_mask, num_classes=4):
    ious={}
    for c in range(num_classes):
        pc=(pred_mask==c); gc=(gt_mask==c)
        tp=np.logical_and(pc,gc).sum(); fp=np.logical_and(pc,~gc).sum(); fn=np.logical_and(~pc,gc).sum()
        di=tp+fp+fn
        ious[c]=(tp/di) if di>0 else 1.0        # <-- notebook line: absent -> 1.0
    return float(np.mean(list(ious.values()))), ious

H,W=504,896
gt=np.zeros((H,W),np.uint8); gt[100:200,300:400]=2      # flash only
pred_bg=np.zeros((H,W),np.uint8)                          # model predicts NOTHING
miou,ious=compute_image_metrics(pred_bg,gt)
print('EMPTY prediction vs Flash GT -> mIoU = %.4f  per-class %s' % (miou,{k:round(v,3) for k,v in ious.items()}))
print('  ...a model that outputs only background scores %.4f mIoU. Notebook reports 0.8812.' % miou)
print('  exact 0.75 pattern in recap table (IoU_FB=0.750000, IoU_MC=0.750000) = this artifact.\n')

# ---- 2) real spot check on raw images ----
def prep(p,W=896,H=504):
    img=cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB); img=cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)
    x=(img.astype(np.float32)/255.0-MEAN)/STD
    return torch.from_numpy(x.transpose(2,0,1)).unsqueeze(0)
root=r'C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team\RAW_IMAGE_PARTS\PARTS'
for label,pat in [('FLASH','*FLASH*'),('MINUS_COLLAR','*MINUS*'),('OK','*OK*')]:
    files=sorted(glob.glob(os.path.join(root,'*',pat,'*.jpg')))[:8]
    fired=0; tot=0; areas=[]
    for p in files:
        with torch.no_grad(): pred=m(prep(p)).argmax(1)
        c=torch.bincount(pred.flatten(),minlength=4); tot+=1
        if (c[1]+c[2]+c[3])>0: fired+=1
        areas.append(100*float(c[1]+c[2]+c[3])/(c.sum()))
    print('%-13s n=%d  images with ANY defect pixel: %d  defect-area mean %.2f%%' % (label,tot,fired,float(np.mean(areas))))
