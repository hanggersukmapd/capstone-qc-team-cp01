import torch, json, collections
p = r'C:\Users\MyBook Hype\Downloads\unet_scratch_10shot_s42.pt'
ck = torch.load(p, map_location='cpu', weights_only=False)
print('TYPE:', type(ck))
if isinstance(ck, dict):
    ks = list(ck.keys())
    print('TOPKEYS n=%d' % len(ks))
    for k in ks[:40]:
        v = ck[k]
        if torch.is_tensor(v):
            print('  ', k, 'tensor', tuple(v.shape), v.dtype)
        elif isinstance(v, dict):
            print('  ', k, 'dict n=%d sample=%s' % (len(v), list(v.keys())[:5]))
        elif isinstance(v, (list, tuple)):
            print('  ', k, type(v).__name__, 'len=%d' % len(v), str(v)[:300])
        else:
            print('  ', k, type(v).__name__, str(v)[:300])
    sd = ck.get('state_dict') or ck.get('model_state_dict') or ck.get('model')
    if sd is None and all(torch.is_tensor(v) for v in ck.values()):
        sd = ck
    if isinstance(sd, dict):
        print('\nSTATE_DICT n=%d' % len(sd))
        tot = 0
        for k, v in sd.items():
            tot += v.numel()
        print('TOTAL PARAMS', tot)
        for i, (k, v) in enumerate(sd.items()):
            print('  ', k, tuple(v.shape))
        # last layer channels
        lastk = list(sd.keys())[-2:]
        for k in lastk:
            print('OUTKEY', k, tuple(sd[k].shape))
