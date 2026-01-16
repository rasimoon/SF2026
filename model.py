import os
import torch

import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import torch.optim as optim 
from torchvision import transforms
from torchvision.ops import generalized_box_iou_loss

from PIL import Image
import re 
from noiser import add_noise
import cv2 as cv

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from itertools import islice
from torchvision.models.detection import fasterrcnn_mobilenet_v3_large_fpn
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor

BACKBONE_NAME = "mobilenet_v3_large"

class SingleObjectDataset(torch.utils.data.Dataset):
    def __init__(self, img_dir, label_dir, transforms=None, noiser=None):
        self.img_dir = img_dir
        self.label_dir = label_dir
        self.transforms = transforms
        self.noiser = noiser 
        self.images = [f for f in os.listdir(img_dir) if f.lower().endswith(('.jpg','.jpeg','.png'))]
        self.images = sorted(self.images, key=lambda x: int(re.search(r'(\d+)', x).group()))  
        #self.images.remove("labels.txt")


    def __getitem__(self, idx):
        img_path = os.path.join(self.img_dir, self.images[idx])
        label_path = self.label_dir

        if self.noiser:
           image = add_noise(img_path, self.noiser)
           image = cv.cvtColor(image, cv.COLOR_BGR2RGB)
           image = Image.fromarray(image)
        else:
           image = Image.open(img_path).convert("RGB")

        with open(label_path) as f:
            all_boxes = f.readlines()
            box = list(map(int, all_boxes[idx].split()[:4]))

        if len(self.images) != len(all_boxes):
           print("warning, imbalance between images and labels")
        
        for i, j in enumerate(box):
           box[i] = j / 320
        
        box = torch.tensor([box], dtype=torch.float32)
        box = box.squeeze(-2)

        """
        target = {
            "boxes": boxes,
            "labels": labels
        }
        """
        if self.transforms:
            image = self.transforms(image)

        return image, box

    def __len__(self):
        return len(self.images)

def create_data_loader(name, noiser, shuffle=True):
    
    transform = transforms.Compose([
    transforms.ToTensor()])

    dataset = SingleObjectDataset( # Change this 
    img_dir=f"data/test/{name}",
    label_dir=f"data/test/{name}/labels.txt",
    transforms=transform,
    noiser=noiser)

    loader = torch.utils.data.DataLoader(
    dataset,
    batch_size=1,
    shuffle=shuffle,)
    
    return dataset, loader
   
class SimpleObjectDetector(nn.Module):
    def __init__(self, backbone_name='resnet18', pretrained=True):
        super().__init__()
        
        # ----------------------
        # Backbone: Feature extractor
        # ----------------------
        # Use a ResNet backbone without the classification head
        backbone = getattr(models, backbone_name)(pretrained=pretrained)
        self.backbone = nn.Sequential(*list(backbone.children())[:-2])  # remove avgpool + fc
        
        # Number of channels output from the backbone
        if backbone_name.startswith('resnet'):
            self.backbone_out_channels = 512 if backbone_name in ['resnet18', 'resnet34'] else 2048
        else:
            x = torch.randn(1, 3, 320, 320)
            with torch.no_grad():
               features = self.backbone(x)
               self.backbone_out_channels = features.shape[1] # get out channels for convolutional networks
        # ----------------------
        # Neck: feature aggregator
        # ----------------------
        # Simple convolutional neck to reduce channels
        self.neck = nn.Sequential(
            nn.Conv2d(self.backbone_out_channels, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d(1)  # global pooling to get a feature vector
        )
        
        # ----------------------
        # Head: predict bounding box
        # ----------------------
        # Fully connected layer to predict [xmin, ymin, xmax, ymax]
        self.head = nn.Linear(256, 4)
    
    def forward(self, x):
        """
        x: Tensor of shape (B, C, H, W)
        Returns: Tensor of shape (B, 4)
        """
        # Backbone
        features = self.backbone(x)          # (B, C, H', W')
        # Neck
        features = self.neck(features)       # (B, 256, 1, 1)
        features = features.view(features.size(0), -1)  # flatten -> (B, 256)
        # Head
        boxes = self.head(features)          # (B, 4)
        
        boxes = torch.sigmoid(boxes)  # output normalized [0,1]
        
        return boxes

def save(model, optimizer, name):
   save_path = f"{name}.pth"

   torch.save({
    "model_state_dict": model.state_dict(),
    "optimizer_state_dict": optimizer.state_dict(),
    "num_classes": 2
 }, save_path)

   print(f"Model saved to {save_path}")


def train():
 for i in range(3):
    if i == 0:
       name = "low"
    elif i == 1:
       name = "moderate"
    elif i == 2:
       name = "high"
    print(name)

    transform = transforms.Compose([
    transforms.ToTensor()
    ])

    dataset = SingleObjectDataset( # Change this 
    img_dir=f"data/train/{name}",
    label_dir=f"data/train/{name}/labels.txt",
    transforms=transform
    )

    loader = torch.utils.data.DataLoader(
    dataset,
    batch_size=8,
    shuffle=True,

    )
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = SimpleObjectDetector(backbone_name=BACKBONE_NAME).to(device)

    #optimizer = optim.Adam(model.parameters(), lr=1e-4)
    criterion = nn.SmoothL1Loss()
 
    base_lr = 1e-4

    optimizer = optim.Adam(model.parameters(), lr=base_lr,
    weight_decay=1e-4)
    num_epochs = 50
    warm_up_epochs = 5

    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
    optimizer,
    T_max=num_epochs - warm_up_epochs,
    eta_min=1e-6
    )
    
    for epoch in range(num_epochs):
     if epoch < warm_up_epochs:
        warmup_lr = base_lr * (epoch + 1) / warm_up_epochs
        for param_group in optimizer.param_groups:
            param_group["lr"] = warmup_lr
     else:
        scheduler.step()

     current_lr = optimizer.param_groups[0]["lr"]

     model.train()
     epoch_loss = 0
     for imgs, boxes in loader:
        imgs, boxes = imgs.to(device), boxes.to(device)

        optimizer.zero_grad()
        pred_boxes = model(imgs)  # (B,4)
        #loss = generalized_box_iou_loss(pred_boxes, boxes) 
        loss = criterion(pred_boxes, boxes)
        #loss = loss.mean()
        loss.backward()
        optimizer.step()

        epoch_loss += loss.item() * imgs.size(0)

     epoch_loss /= len(dataset)
     print(f"Epoch [{epoch+1}/{num_epochs}] - Loss: {epoch_loss:.4f}")
    
    save(model=model, optimizer=optimizer, name=name)

def load(mod_file):
   device = torch.device("cuda" if torch.cuda.is_available() else "cpu")



   model = SimpleObjectDetector(backbone_name=BACKBONE_NAME).to(device)

   checkpoint = torch.load(mod_file, map_location=device)
   model.load_state_dict(checkpoint["model_state_dict"])


   model.to(device)
   model.eval()
   return model

def test(model, test_loader, visualize = False):
    """
    Evaluate model on validation set using Smooth L1 loss
    Returns average loss over the dataset
    """
    model.eval()
    total_loss = 0
    criterion = nn.SmoothL1Loss() 
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    with torch.no_grad():
        for imgs, boxes in test_loader:
            imgs, boxes = imgs.to(device), boxes.to(device)
            
            pred_boxes = model(imgs)  # shape [B,4]
            if visualize:
             for pred_box, img in zip(pred_boxes, imgs):
                visualize_prediction(img_tensor=img, pred_box=pred_box)
               
            loss = criterion(pred_boxes, boxes)
            
            # Multiply by batch size for proper averaging
            total_loss += loss.item() * imgs.size(0)
    
    avg_loss = total_loss / len(test_loader.dataset)
    
    return avg_loss

def visualize_prediction(img_tensor, pred_box, true_box=None):
    """
    img_tensor: Tensor [C,H,W] normalized [0,1]
    pred_box: tensor/list [xmin, ymin, xmax, ymax] normalized
    true_box: optional, tensor/list [xmin, ymin, xmax, ymax] normalized
    """
    pred_box = pred_box.cpu()
    # Convert tensor to numpy image HxWxC for plotting
    img_np = img_tensor.permute(1, 2, 0).cpu()
    img_np = img_np.detach().numpy()
    
    fig, ax = plt.subplots(1)
    ax.imshow(img_np)

    H, W, _ = img_np.shape

    # Scale normalized boxes to pixel coordinates
    px_pred = pred_box * torch.tensor([W, H, W, H])
    px_pred = px_pred.detach().numpy()
    rect_pred = patches.Rectangle(
        (px_pred[0], px_pred[1]),               # (xmin, ymin)
        px_pred[2] - px_pred[0],                # width
        px_pred[3] - px_pred[1],                # height
        linewidth=2,
        edgecolor='r',
        facecolor='none',
        label='Predicted'
    )
    ax.add_patch(rect_pred)

    if true_box is not None:
        px_true = true_box * torch.tensor([W, H, W, H])
        rect_true = patches.Rectangle(
            (px_true[0], px_true[1]),
            px_true[2] - px_true[0],
            px_true[3] - px_true[1],
            linewidth=2,
            edgecolor='g',
            facecolor='none',
            label='Ground Truth'
        )
        ax.add_patch(rect_true)
    
    ax.legend()
    plt.show()

def single_image_test(number, model_file, name):
   
   model = load(model_file)
   model.eval()
   device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

   for i in range(4):
        if i == 0:
           noiser = 0
        elif i == 1:
           noiser = 0.01
        elif i == 2:
           noiser = 0.05
        elif i == 3:
           noiser = 0.1

        dataset, loader = create_data_loader(name=name, noiser=noiser, shuffle=False)
        count = 0
        for imgs, boxes in loader:
         count += 1
         if count != number:
            continue
         imgs = imgs.to(device)
         pred_boxes = model(imgs) 
         for pred_box, img in zip(pred_boxes, imgs):
                visualize_prediction(img_tensor=img, pred_box=pred_box)
         break
   
#902
single_image_test(5, "high.pth", "high")

#train()