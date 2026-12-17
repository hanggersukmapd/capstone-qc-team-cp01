import torch, collections
p = r'C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team\models\dinov2_semi_10shot_s42.pt'
ck = torch.load(p, map_location='cpu', weights_only=False)
print("type:", type(ck).__name__)
if isinstance(ck, dict):
    print("keys:", list(ck.keys())[:40])
    print("nkeys:", len(ck))
    for k in list(ck.keys())[:20]:
        v = ck[k]
        if torch.is_tensor(v):
            print("  TENSOR", k, tuple(v.shape), v.dtype)
        else:
            print("  META", k, type(v).__name__, str(v)[:80] if not isinstance(v,(list,dict)) else (len(v) if isinstance(v,list) else list(v)[:6]))
