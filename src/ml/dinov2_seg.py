"""DINOv2 ViT-S/14 + decoder U-Net (semantic segmentation 4 kelas).

Rekonstruksi arsitektur dari checkpoint `models/dinov2_semi_10shot_s42.pt`.
Nama modul & bentuk tensor dibuat PERSIS supaya `load_state_dict(strict=True)`
lolos (diverifikasi di `__main__`).

Kelas: 0 Background, 1 Short_Mold, 2 Flash, 3 Minus_Collar.
Catatan: checkpoint hanya 3 kelas cacat (belum silver_streak / filter_media_over).
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


# ---------------------------------------------------------------- backbone
class Mlp(nn.Module):
    def __init__(self, dim, hidden, drop=0.0):
        super().__init__()
        self.fc1 = nn.Linear(dim, hidden)
        self.act = nn.GELU()
        self.fc2 = nn.Linear(hidden, dim)

    def forward(self, x):
        return self.fc2(self.act(self.fc1(x)))


class LayerScale(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.gamma = nn.Parameter(torch.ones(dim))

    def forward(self, x):
        return x * self.gamma


class Attention(nn.Module):
    def __init__(self, dim, heads):
        super().__init__()
        self.heads = heads
        self.qkv = nn.Linear(dim, dim * 3, bias=True)
        self.proj = nn.Linear(dim, dim)

    def forward(self, x):
        b, n, c = x.shape
        qkv = self.qkv(x).reshape(b, n, 3, self.heads, c // self.heads)
        qkv = qkv.permute(2, 0, 3, 1, 4)
        q, k, v = qkv[0], qkv[1], qkv[2]
        attn = (q @ k.transpose(-2, -1)) * (c // self.heads) ** -0.5
        attn = attn.softmax(dim=-1)
        x = (attn @ v).transpose(1, 2).reshape(b, n, c)
        return self.proj(x)


class Block(nn.Module):
    def __init__(self, dim, heads, mlp_ratio=4.0):
        super().__init__()
        self.norm1 = nn.LayerNorm(dim)
        self.attn = Attention(dim, heads)
        self.ls1 = LayerScale(dim)
        self.norm2 = nn.LayerNorm(dim)
        self.mlp = Mlp(dim, int(dim * mlp_ratio))
        self.ls2 = LayerScale(dim)

    def forward(self, x):
        x = x + self.ls1(self.attn(self.norm1(x)))
        x = x + self.ls2(self.mlp(self.norm2(x)))
        return x


class PatchEmbed(nn.Module):
    def __init__(self, dim, patch=14):
        super().__init__()
        self.proj = nn.Conv2d(3, dim, kernel_size=patch, stride=patch)

    def forward(self, x):
        return self.proj(x).flatten(2).transpose(1, 2)


class DINOv2Backbone(nn.Module):
    """ViT-S/14: embed 384, depth 12, heads 6."""

    def __init__(self, dim=384, depth=12, heads=6, patch=14, n_reg=0):
        super().__init__()
        self.patch_embed = PatchEmbed(dim, patch)
        self.cls_token = nn.Parameter(torch.zeros(1, 1, dim))
        self.mask_token = nn.Parameter(torch.zeros(1, dim))
        self.pos_embed = nn.Parameter(torch.zeros(1, 1370, dim))
        self.blocks = nn.ModuleList([Block(dim, heads) for _ in range(depth)])
        self.norm = nn.LayerNorm(dim)
        self.patch = patch

    def forward(self, x, return_layers=()):
        b = x.shape[0]
        x = self.patch_embed(x)
        cls = self.cls_token.expand(b, -1, -1)
        x = torch.cat([cls, x], dim=1)
        if x.shape[1] != self.pos_embed.shape[1]:
            grid = self.pos_embed.shape[1] - 1
            g = int(grid ** 0.5)
            assert g * g == grid, f"pos_embed bukan grid persegi: {grid}"
            pe = self.pos_embed[:, 1:].reshape(1, g, g, -1).permute(0, 3, 1, 2)
            gh = gw = int((x.shape[1] - 1) ** 0.5)
            pe = F.interpolate(pe, size=(gh, gw), mode="bicubic", align_corners=False)
            pe = pe.permute(0, 2, 3, 1).reshape(1, gh * gw, -1)
            pe = torch.cat([self.pos_embed[:, :1], pe], dim=1)
        else:
            pe = self.pos_embed
        x = x + pe
        feats = []
        for i, blk in enumerate(self.blocks):
            x = blk(x)
            if i + 1 in return_layers:
                feats.append(x)
        return feats, self.norm(x)


# ---------------------------------------------------------------- decoder
def _doubleconv(i, o):
    return nn.Sequential(
        nn.Conv2d(i, o, 3, padding=1, bias=False), nn.BatchNorm2d(o),
        nn.ReLU(inplace=True),
        nn.Conv2d(o, o, 3, padding=1, bias=False), nn.BatchNorm2d(o),
        nn.ReLU(inplace=True),
    )


class DoubleConv(nn.Module):
    """Wrapper ber-atribut `.block` supaya nama kunci cocok dengan checkpoint."""

    def __init__(self, i, o):
        super().__init__()
        self.block = _doubleconv(i, o)

    def forward(self, x):
        return self.block(x)


class DINOv2Seg(nn.Module):
    """Backbone + 4 adapter (ambil fitur 4 blok) + decoder U-Net -> 4 kelas."""

    ADAPTER_LAYERS = (3, 6, 9, 12)  # 1-indexed blok ViT yang diambil

    def __init__(self, num_classes=4):
        super().__init__()
        self.backbone = DINOv2Backbone()
        self.adapters = nn.ModuleList(
            [nn.Sequential(nn.Conv2d(384, 256, 1, bias=False), nn.BatchNorm2d(256)) for _ in range(4)]
        )
        self.bottleneck_fuse = nn.Sequential(
            nn.Conv2d(1024, 512, 3, padding=1, bias=False), nn.BatchNorm2d(512),
            nn.ReLU(inplace=True),
        )
        self.spatial_stem = nn.ModuleDict({
            "stage_half": _doubleconv(3, 64),
            "stage_quarter": nn.Sequential(nn.MaxPool2d(2), DoubleConv(64, 128)),
            "stage_eighth": nn.Sequential(nn.MaxPool2d(2), DoubleConv(128, 256)),
        })
        self.dec_8 = DoubleConv(768, 256)
        self.dec_4 = DoubleConv(384, 128)
        self.dec_2 = DoubleConv(192, 64)
        self.dec_1 = DoubleConv(64, 32)
        self.seg_head = nn.Conv2d(32, num_classes, 1)

    def _tokens_to_map(self, tokens, hw):
        b, n, c = tokens.shape
        h, w = hw
        f = tokens[:, 1:].transpose(1, 2).reshape(b, c, h, w)
        return f

    def forward(self, x):
        b, _, H, W = x.shape
        feats, _ = self.backbone(x, return_layers=self.ADAPTER_LAYERS)
        # grid patch = H/14
        gh, gw = H // self.backbone.patch, W // self.backbone.patch
        maps = [self.adapters[i](self._tokens_to_map(f, (gh, gw))) for i, f in enumerate(feats)]
        fused = self.bottleneck_fuse(torch.cat(maps, dim=1))  # /14, 512

        half = self.spatial_stem["stage_half"](x)            # /1, 64
        quarter = self.spatial_stem["stage_quarter"](half)   # /2, 128
        eighth = self.spatial_stem["stage_eighth"](quarter)  # /4, 256

        d8 = self.dec_8(torch.cat([
            F.interpolate(fused, size=eighth.shape[-2:], mode="bilinear", align_corners=False),
            eighth], dim=1))                                  # /4, 256
        d4 = self.dec_4(torch.cat([
            F.interpolate(d8, size=quarter.shape[-2:], mode="bilinear", align_corners=False),
            quarter], dim=1))                                 # /2, 128
        d2 = self.dec_2(torch.cat([
            F.interpolate(d4, size=half.shape[-2:], mode="bilinear", align_corners=False),
            half], dim=1))                                    # /1, 64
        d1 = self.dec_1(d2)                                   # /1, 32
        return self.seg_head(d1)                              # /1, 4


if __name__ == "__main__":
    import sys
    from pathlib import Path

    ckpt = Path(__file__).resolve().parents[2] / "models" / "dinov2_semi_10shot_s42.pt"
    if len(sys.argv) > 1:
        ckpt = Path(sys.argv[1])
    sd = torch.load(ckpt, map_location="cpu", weights_only=False)
    model = DINOv2Seg()
    missing, unexpected = model.load_state_dict(sd, strict=False)
    print("missing:", len(missing), missing[:5])
    print("unexpected:", len(unexpected), unexpected[:5])
    assert not missing and not unexpected, "arsitektur TIDAK cocok"
    model.eval()
    with torch.no_grad():
        out = model(torch.zeros(1, 3, 518, 518))
    print("load strict OK; out", tuple(out.shape))
