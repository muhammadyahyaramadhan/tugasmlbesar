import numpy as np
import torch
import torch.nn as nn

class ChurnMLP(nn.Module):
    def __init__(self, input_dim, hidden=(64, 32), dropout=0.3):
        super().__init__()
        layers, d = [], input_dim
        for h in hidden:
            layers += [nn.Linear(d, h), nn.BatchNorm1d(h), nn.ReLU(), nn.Dropout(dropout)]
            d = h
        layers.append(nn.Linear(d, 1))
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x).squeeze(1)

def load_churn_model(path="artifacts/churn_model.pth", map_location="cpu"):
    ckpt = torch.load(path, map_location=map_location, weights_only=True)
    model = ChurnMLP(ckpt["input_dim"], tuple(ckpt["hidden"]), ckpt["dropout"])
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    return model, ckpt

def predict_proba(model, x):
    model.eval()
    with torch.no_grad():
        return torch.sigmoid(model(torch.as_tensor(np.asarray(x), dtype=torch.float32))).cpu().numpy()
