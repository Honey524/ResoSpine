import torch
import os
from torchvision import transforms
from PIL import Image
from ml.cervical_model.model import CervicalAbnormalityNet
from .gradcam import GradCAM
from .utils import overlay_heatmap

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Get absolute path to model file
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
model_path = os.path.join(PROJECT_ROOT, "backend", "models", "cervical_model.pth")

def generate_cervical_gradcam(image_path, save_path):
    model = CervicalAbnormalityNet().to(device)
    if os.path.exists(model_path):
        model.load_state_dict(
            torch.load(model_path, map_location=device)
        )
    model.eval()

    target_layer = model.model.layer4[-1].conv2
    cam_generator = GradCAM(model, target_layer)

    transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor()
    ])

    image = Image.open(image_path).convert("L")
    input_tensor = transform(image).unsqueeze(0).to(device)

    output = model(input_tensor)
    pred_class = output.argmax(1).item()

    cam = cam_generator.generate(input_tensor, pred_class)
    return overlay_heatmap(image_path, cam, save_path)
