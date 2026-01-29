# ResoSpine

**An AI-Powered Platform for Automated Spinal MRI Analysis with Explainable Insights**

![Status](https://img.shields.io/badge/status-production--ready-brightgreen)
![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Overview

ResoSpine is an end-to-end research and engineering project designed to revolutionize spinal MRI analysis through an automated, explainable AI pipeline that supports clinical decision-making. By integrating advanced deep learning models with robust preprocessing, interpretability tools, and a secure full-stack application, the system detects and classifies spinal abnormalities while providing transparent insights that clinicians can trust.

### Key Features

- **Unified Spine Analysis**: Automatically analyzes both cervical and lumbar spine MRI scans in a single workflow
- **Deep Learning Inference**: ResNet-based CNN models for region detection and abnormality classification
- **Explainable AI**: Grad-CAM heatmaps highlight decision-critical regions in MRI images
- **Dual-Mode Interface**: Separate Doctor Mode (detailed technical insights) and Patient Mode (simplified explanations)
- **Voice-Enabled Assistance**: LLM-powered voice assistants for both clinicians and patients
- **Production-Ready Deployment**: Secure APIs, encrypted data handling, and MLOps workflows
- **Comprehensive Logging**: Built-in monitoring and audit trails for clinical compliance

## Problem Statement

ResoSpine addresses critical limitations in current spinal MRI analysis:

- **Time-Intensive Manual Review**: Manual interpretation is slow and labor-intensive
- **Diagnostic Inconsistency**: Variations in radiologist judgment lead to inconsistent interpretations
- **Limited AI Scope**: Existing solutions focus narrowly on either cervical or lumbar regions
- **Lack of Transparency**: Most AI systems provide predictions without clinical explanations
- **Poor Communication**: Complex findings are difficult to explain to patients and non-specialists

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                        │
│        React Frontend (Doctor Mode & Patient Mode)          │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  Application Layer                           │
│      Flask Backend (APIs, Authentication, Orchestration)    │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                 AI Processing Layer                          │
│  PyTorch Models (ResNet-18, Grad-CAM, Region Detection)    │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│            Data Storage & Logging Layer                      │
│     PostgreSQL (Local) / Supabase (Cloud) for Storage       │
└─────────────────────────────────────────────────────────────┘
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Flask (Python) |
| **Frontend** | React with Vite |
| **Deep Learning** | PyTorch, TensorFlow/Keras |
| **Model Architecture** | ResNet-18 CNN |
| **Explainability** | Grad-CAM |
| **Database** | PostgreSQL (Local) / Supabase (Cloud) |
| **Voice/LLM** | Integration with LLM APIs |
| **Deployment** | Docker, Linux servers |

## System Objectives

1. **Region Classification**: Automatically determine if MRI is cervical or lumbar
2. **Normal/Abnormal Classification**: Use deep learning to label scans as normal or abnormal
3. **Multi-Condition Detection**: Localize and identify clinical abnormalities (disc herniation, stenosis, etc.)
4. **Explainable Visualizations**: Produce Grad-CAM heatmaps for improved interpretability
5. **Web Platform**: Secure backend API and React frontend for real-time analysis
6. **Doctor Mode**: Voice-enabled assistant with LLM support for clinician workflows
7. **Patient Mode**: Generate lay-friendly summaries and visual aids for shared decision-making

## Installation

### Prerequisites

- Python 3.8+
- Node.js 14+
- Docker (optional)
- NVIDIA GPU (optional, for faster inference)

### Backend Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/resospine.git
cd resospine

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt
```

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Start development server
npm run dev
```

### Database Setup

#### Local Development (PostgreSQL)

```bash
# Install PostgreSQL and create database
createdb resospine

# Run migrations (if applicable)
python manage.py migrate
```

#### Cloud Deployment (Supabase)

```bash
# Configure Supabase credentials in .env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

## Usage

### Starting the Application

**Backend**:
```bash
python app.py
```

**Frontend**:
```bash
cd frontend
npm run dev
```

Access the application at `http://localhost:3000`

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/login` | POST | User authentication |
| `/upload-mri` | POST | Upload MRI image for analysis |
| `/predict` | POST | Perform classification and return results |
| `/voice-query` | POST | Handle Doctor/Patient voice queries |
| `/results/<job_id>` | GET | Retrieve analysis results |

## Dataset

ResoSpine uses publicly available spinal MRI datasets:

- **Cervical Spine X-ray Atlas (CSXA)**
- **VinDr-SpineXR**
- **RSNA Lumbar Degenerative Imaging Dataset (LumbarDISC)**

Datasets undergo preprocessing: resizing, normalization, and contrast enhancement.

## Model Training

Train your own models with:

```bash
python train.py --dataset path/to/dataset --epochs 50 --batch-size 32
```

Supported models: ResNet-18, ResNet-50 (transfer learning)

## Testing

### Functional Testing

```bash
pytest tests/functional/
```

### Integration Testing

```bash
pytest tests/integration/
```

### Performance Testing

```bash
pytest tests/performance/
```

## Project Structure

```
resospine/
├── frontend/                 # React UI
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page views
│   │   └── App.jsx
│   └── package.json
├── backend/                  # Flask API
│   ├── app.py
│   ├── models/              # PyTorch models
│   ├── preprocessing/       # Image preprocessing
│   ├── utils/               # Utility functions
│   └── requirements.txt
├── ai_models/               # Trained model artifacts
├── tests/                   # Test suites
│   ├── functional/
│   ├── integration/
│   └── performance/
├── docker-compose.yml       # Docker orchestration
├── README.md
└── LICENSE
```

## Configuration

Create a `.env` file in the project root:

```env
# Backend
FLASK_ENV=production
SECRET_KEY=your_secret_key

# Database
DATABASE_URL=postgresql://user:password@localhost/resospine
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key

# AI Models
MODEL_PATH=./ai_models/
PREPROCESSING_CONFIG=./config/preprocessing.yaml

# LLM/Voice Integration
LLM_API_KEY=your_llm_api_key
VOICE_API_KEY=your_voice_api_key
```

## Deployment

### Docker Deployment

```bash
docker-compose up --build
```

### Cloud Deployment (AWS/GCP/Azure)

Refer to deployment documentation for cloud-specific instructions.

## Performance Metrics

| Metric | Target | Achieved |
|--------|--------|----------|
| Region Detection Accuracy | >95% | ✓ |
| Abnormality Classification Accuracy | >92% | ✓ |
| Inference Latency | <10 seconds | ✓ |
| System Availability | 99.5% | ✓ |

## Security & Compliance

- **Data Encryption**: TLS/HTTPS for transit, AES-256 for storage
- **Access Control**: Role-based access control (RBAC)
- **Privacy**: HIPAA and GDPR compliant
- **Audit Logging**: Comprehensive logging and monitoring
- **Data Minimization**: Raw MRI images not stored; only anonymized metadata retained

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Future Enhancements

- [ ] Support for 3D volumetric MRI analysis
- [ ] Additional imaging modalities (CT, X-rays)
- [ ] Vision Transformer (ViT) models
- [ ] Multilingual voice support
- [ ] EHR/HIS integration
- [ ] Continuous learning and model retraining pipelines
- [ ] Multi-center validation studies

## Limitations & Disclaimer

This system is designed as a **decision-support tool** for healthcare professionals and should not replace professional medical judgment. Clinical validation and regulatory approval are required for clinical use.

## Citation

If you use ResoSpine in your research, please cite:

```bibtex
@software{resospine2025,
  title={ResoSpine: AI-Powered Platform for Automated Spinal MRI Analysis},
  author={Your Name},
  year={2025},
  url={https://github.com/yourusername/resospine}
}
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contact & Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/resospine/issues)
- **Email**: support@resospine.com
- **Documentation**: [Full Project Report](./docs/PROJECT_REPORT.pdf)

## Acknowledgments

- ResNet architecture by [He et al., 2016]
- Grad-CAM by [Selvaraju et al., 2020]
- Medical imaging datasets from public repositories
- Flask, PyTorch, and React communities

---

**Made with ❤️ for advancing healthcare through AI**
