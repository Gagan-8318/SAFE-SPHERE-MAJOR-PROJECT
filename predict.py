import torch
from PIL import Image
from torchvision import transforms
import sys

from model import CSRNet

# ================= DEVICE =================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ================= LOAD MODEL =================
model = CSRNet()
checkpoint = torch.load("weights.pth", map_location=device)
model.load_state_dict(checkpoint)
model.to(device)
model.eval()

# ================= TRANSFORM =================
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std =[0.229, 0.224, 0.225]
    )
])

# ================= FUNCTION =================
def predict(image_path):
    img = Image.open(image_path).convert("RGB")
    img_tensor = transform(img).unsqueeze(0).to(device)

    with torch.no_grad():
        output = model(img_tensor)

    count = int(output.sum().item())
    return count

# ================= MAIN =================
if __name__ == "__main__":
    
    if len(sys.argv) < 2:
        print("Usage: python predict.py <image_path>")
        sys.exit()

    image_path = sys.argv[1]

    count = predict(image_path)
    print(f"Predicted Crowd Count: {count}")