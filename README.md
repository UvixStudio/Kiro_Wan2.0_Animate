# Kiro Wan2.0 Animate

🎬 **Character Animation and Replacement Tool** powered by Wan2.2-Animate-14B

A complete local setup for running Wan2.2 Animate with a user-friendly Gradio interface, optimized for RTX 3080 Ti and similar GPUs.

## ✨ Features

- **Character Animation**: Generate videos where character images mimic human motion from input videos
- **Character Replacement**: Replace characters in videos while maintaining motion and expressions  
- **High Resolution Support**: 720P generation with 1080P testing capability
- **Memory Optimized**: Runs on 16GB VRAM with intelligent offloading
- **User-Friendly Interface**: Clean Gradio web interface with dark/light themes
- **Local Processing**: Complete offline solution with no cloud dependencies

## 🖥️ System Requirements

### Recommended Hardware
- **GPU**: NVIDIA RTX 3080 Ti 16GB VRAM (or equivalent)
- **RAM**: 32GB system memory
- **Storage**: 100GB+ free space (for models and processing)
- **CPU**: Intel i9-12900H or equivalent

### Software Requirements
- **OS**: Windows 10/11
- **Python**: 3.10 (managed via Conda)
- **CUDA**: 12.1+ drivers
- **Conda**: Anaconda/Miniconda

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/UvixStudio/Kiro_Wan2.0_Animate.git
cd Kiro_Wan2.0_Animate
```

### 2. Setup Environment
```bash
# Create conda environment
conda create -n "wan2.0(Animate)" python=3.10 -y
conda activate "wan2.0(Animate)"

# Install dependencies
pip install torch==2.4.1 torchvision==0.19.1 --index-url https://download.pytorch.org/whl/cu121
pip install -r Wan2.2-main/Wan2.2-main/requirements.txt
pip install -r Wan2.2-main/Wan2.2-main/requirements_animate.txt
pip install gradio
```

### 3. Download Models
Download the Wan2.2-Animate-14B model from [HuggingFace](https://huggingface.co/Wan-AI/Wan2.2-Animate-14B) and place in `models/Wan2.2-Animate-14B/`

Required files:
- `config.json`
- `diffusion_pytorch_model-*.safetensors` (all 4 parts)
- `diffusion_pytorch_model.safetensors.index.json`
- `process_checkpoint/` directory with det, pose2d, and sam2 models

### 4. Launch Interface
```bash
cd interface
python app.py
```

Open your browser to `http://127.0.0.1:7861`

## 📖 Usage

1. **Upload Files**: Select input video (.mp4, .avi, .mov) and reference image (.jpg, .png)
2. **Choose Mode**: 
   - **Animation**: Character image mimics human motion from video
   - **Replacement**: Replace character in video with reference image
3. **Configure Settings**: Choose resolution and optimization options
4. **Generate**: Click generate and wait for processing
5. **Download**: Save your generated animation

## ⚙️ Configuration

### Memory Optimization (Recommended for 16GB VRAM)
- Enable "Use Memory Optimization" in the interface
- Uses `--offload_model`, `--convert_model_dtype`, and `--t5_cpu` flags

### Resolution Options
- **720P (1280x720)**: Recommended for most use cases
- **480P (640x480)**: Fallback for memory constraints
- **1080P**: Experimental (may require more VRAM)

## 🏗️ Project Structure

```
├── .kiro/                      # Kiro AI configuration
│   ├── steering/              # AI guidance documents
│   └── specs/                 # Project specifications
├── Wan2.2-main/               # Original Wan2.2 repository
├── models/                    # Model weights storage
│   └── Wan2.2-Animate-14B/   # Main model and checkpoints
├── interface/                 # Gradio web interface
│   ├── app.py                # Main application
│   └── wan_wrapper.py        # Model wrapper
└── workspace/                 # Processing workspace
    ├── inputs/               # User uploads
    ├── outputs/              # Generated results
    └── temp/                 # Temporary files
```

## 🔧 Troubleshooting

### Common Issues

**CUDA Out of Memory**
- Enable memory optimization in settings
- Reduce resolution to 480P
- Close other GPU-intensive applications

**Model Loading Errors**
- Verify all model files are downloaded correctly
- Check file paths in `models/Wan2.2-Animate-14B/`
- Ensure process_checkpoint directory is complete

**Slow Processing**
- Enable all optimization flags
- Use SSD storage for faster I/O
- Ensure adequate system cooling

## 🤝 Contributing

This project uses Kiro AI development practices:
- Follow the development guidelines in `.kiro/steering/`
- Use the spec-driven development workflow
- Maintain clean, documented code

## 📄 License

This project integrates multiple components:
- Wan2.2 model: [Original License](https://github.com/Wan-Video/Wan2.2)
- Interface code: MIT License
- See individual component licenses for details

## 🙏 Acknowledgments

- [Wan-Video Team](https://github.com/Wan-Video) for the amazing Wan2.2 model
- [Gradio](https://gradio.app/) for the web interface framework
- [Kiro AI](https://kiro.ai/) for development assistance

## 📞 Support

For issues and questions:
- Check the troubleshooting section above
- Review the project specifications in `.kiro/specs/`
- Open an issue on GitHub

---

**Built with ❤️ using Kiro AI development practices**