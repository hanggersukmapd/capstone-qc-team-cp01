import torch, torch.nn as nn, torch.nn.functional as F

class DoubleConv(nn.Module):
    def __init__(self, i, o):
        super().__init__()
        self.block = nn.Sequential(
            nn.Conv2d(i,o,3,padding=1,bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True),
            nn.Conv2d(o,o,3,padding=1,bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True))
    def forward(self,x): return self.block(x)

class StandardUNet(nn.Module):
    def __init__(self, nc=4):
        super().__init__()
        self.enc1=DoubleConv(3,64)
        self.enc2=nn.Sequential(nn.MaxPool2d(2),DoubleConv(64,128))
        self.enc3=nn.Sequential(nn.MaxPool2d(2),DoubleConv(128,256))
        self.enc4=nn.Sequential(nn.MaxPool2d(2),DoubleConv(256,512))
        self.bottleneck=nn.Sequential(nn.MaxPool2d(2),DoubleConv(512,1024))
        self.up4=nn.ConvTranspose2d(1024,512,2,2); self.dec4=DoubleConv(1024,512)
        self.up3=nn.ConvTranspose2d(512,256,2,2);  self.dec3=DoubleConv(512,256)
        self.up2=nn.ConvTranspose2d(256,128,2,2);  self.dec2=DoubleConv(256,128)
        self.up1=nn.ConvTranspose2d(128,64,2,2);   self.dec1=DoubleConv(128,64)
        self.head=nn.Conv2d(64,nc,1)
    def _cat(self,u,e):
        if u.shape[-2:]!=e.shape[-2:]: u=F.interpolate(u,size=e.shape[-2:],mode="bilinear",align_corners=False)
        return torch.cat([u,e],1)
    def forward(self,x):
        e1=self.enc1(x); e2=self.enc2(e1); e3=self.enc3(e2); e4=self.enc4(e3)
        d4=self.dec4(self._cat(self.up4(self.bottleneck(e4)),e4))
        d3=self.dec3(self._cat(self.up3(d4),e3))
        d2=self.dec2(self._cat(self.up2(d3),e2))
        d1=self.dec1(self._cat(self.up1(d2),e1))
        return self.head(d1)
