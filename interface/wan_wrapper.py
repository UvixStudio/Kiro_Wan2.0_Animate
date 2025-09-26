#!/usr/bin/env python3
"""
Wan2.2 Animate Wrapper
Handles model loading, preprocessing, and inference
"""

import os
import sys
import torch
import shutil
import subprocess
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
import tempfile
import time

# Add Wan2.2 to path
wan_path = Path(__file__).parent.parent / "Wan2.2-main" / "Wan2.2-main"
sys.path.insert(0, str(wan_path))

class Wan2AnimateWrapper:
    def __init__(self, model_path: str = "../models/Wan2.2-Animate-14B"):
        self.model_path = Path(model_path)
        self.wan_root = Path("Wan2.2-main/Wan2.2-main")
        self.workspace = Path("workspace")
        
        # Ensure workspace directories exist
        for subdir in ["inputs", "outputs", "temp"]:
            (self.workspace / subdir).mkdir(parents=True, exist_ok=True)
        
        self.model_loaded = False
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
    def check_model_files(self) -> Tuple[bool, str]:
        """Check if all required model files are present"""
        if not self.model_path.exists():
            return False, f"Model directory not found: {self.model_path}"
        
        required_files = [
            "config.json",
            "diffusion_pytorch_model.safetensors.index.json",
            "diffusion_pytorch_model-00001-of-00004.safetensors",
            "diffusion_pytorch_model-00002-of-00004.safetensors", 
            "diffusion_pytorch_model-00003-of-00004.safetensors",
            "diffusion_pytorch_model-00004-of-00004.safetensors"
        ]
        
        missing_files = []
        for file in required_files:
            if not (self.model_path / file).exists():
                missing_files.append(file)
        
        if missing_files:
            return False, f"Missing files: {', '.join(missing_files)}"
        
        return True, "All model files present"
    
    def check_environment(self) -> Tuple[bool, str]:
        """Check if the environment is properly set up"""
        try:
            import torch
            if not torch.cuda.is_available():
                return False, "CUDA not available"
            
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
            if gpu_memory < 15:  # Less than 15GB
                return False, f"Insufficient GPU memory: {gpu_memory:.1f}GB (need 16GB+)"
            
            return True, f"Environment ready - GPU: {torch.cuda.get_device_name(0)} ({gpu_memory:.1f}GB)"
            
        except Exception as e:
            return False, f"Environment check failed: {str(e)}"
    
    def preprocess_inputs(
        self, 
        video_path: str, 
        image_path: str, 
        mode: str,
        resolution: str = "720p"
    ) -> Tuple[bool, str, Optional[str]]:
        """Run preprocessing on input video and image"""
        
        try:
            # Parse resolution
            if "720p" in resolution:
                width, height = 1280, 720
            else:  # 480p
                width, height = 640, 480
            
            # Create unique temp directory for this processing
            timestamp = int(time.time())
            temp_dir = self.workspace / "temp" / f"process_{timestamp}"
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            # Copy input files to temp directory
            temp_video = temp_dir / "input_video.mp4"
            temp_image = temp_dir / "reference_image.jpg"
            
            shutil.copy2(video_path, temp_video)
            shutil.copy2(image_path, temp_image)
            
            # Prepare preprocessing command
            preprocess_script = self.wan_root / "wan" / "modules" / "animate" / "preprocess" / "preprocess_data.py"
            
            if not preprocess_script.exists():
                return False, f"Preprocessing script not found: {preprocess_script}", None
            
            # Build command based on mode
            cmd = [
                sys.executable,
                str(preprocess_script),
                "--ckpt_path", str(self.model_path / "process_checkpoint"),
                "--video_path", str(temp_video),
                "--refer_path", str(temp_image),
                "--save_path", str(temp_dir / "process_results"),
                "--resolution_area", str(width), str(height)
            ]
            
            if mode.lower() == "replacement":
                cmd.extend([
                    "--iterations", "3",
                    "--k", "7", 
                    "--w_len", "1",
                    "--h_len", "1",
                    "--replace_flag"
                ])
            else:  # animation mode
                cmd.extend([
                    "--retarget_flag",
                    "--use_flux"
                ])
            
            # Run preprocessing
            result = subprocess.run(
                cmd,
                cwd=str(self.wan_root),
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode != 0:
                return False, f"Preprocessing failed: {result.stderr}", None
            
            # Check if results were created
            results_dir = temp_dir / "process_results"
            if not results_dir.exists():
                return False, "Preprocessing completed but no results found", None
            
            return True, "Preprocessing completed successfully", str(results_dir)
            
        except subprocess.TimeoutExpired:
            return False, "Preprocessing timed out (>5 minutes)", None
        except Exception as e:
            return False, f"Preprocessing error: {str(e)}", None
    
    def run_inference(
        self,
        processed_path: str,
        mode: str,
        use_optimization: bool = True
    ) -> Tuple[bool, str, Optional[str]]:
        """Run inference to generate the final animation"""
        
        try:
            # Prepare inference command
            generate_script = self.wan_root / "generate.py"
            
            if not generate_script.exists():
                return False, f"Generate script not found: {generate_script}", None
            
            # Create output directory
            timestamp = int(time.time())
            output_dir = self.workspace / "outputs" / f"result_{timestamp}"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Build inference command
            cmd = [
                sys.executable,
                str(generate_script),
                "--task", "animate-14B",
                "--ckpt_dir", str(self.model_path),
                "--src_root_path", processed_path,
                "--refert_num", "1"
            ]
            
            # Add mode-specific flags
            if mode.lower() == "replacement":
                cmd.extend([
                    "--replace_flag",
                    "--use_relighting_lora"
                ])
            
            # Add optimization flags for 16GB VRAM
            if use_optimization:
                cmd.extend([
                    "--offload_model", "True",
                    "--convert_model_dtype",
                    "--t5_cpu"
                ])
            
            # Run inference
            result = subprocess.run(
                cmd,
                cwd=str(self.wan_root),
                capture_output=True,
                text=True,
                timeout=1800  # 30 minute timeout
            )
            
            if result.returncode != 0:
                return False, f"Inference failed: {result.stderr}", None
            
            # Find generated video (usually in the Wan2.2 directory)
            # Look for recently created video files
            possible_outputs = list(self.wan_root.glob("*.mp4"))
            if possible_outputs:
                # Get the most recent one
                latest_output = max(possible_outputs, key=lambda p: p.stat().st_mtime)
                
                # Move to our output directory
                final_output = output_dir / f"animated_result_{timestamp}.mp4"
                shutil.move(str(latest_output), str(final_output))
                
                return True, "Animation generated successfully!", str(final_output)
            else:
                return False, "Inference completed but no output video found", None
                
        except subprocess.TimeoutExpired:
            return False, "Inference timed out (>30 minutes)", None
        except Exception as e:
            return False, f"Inference error: {str(e)}", None
    
    def process_animation(
        self,
        video_path: str,
        image_path: str,
        mode: str,
        resolution: str = "720p",
        use_optimization: bool = True,
        progress_callback=None
    ) -> Tuple[bool, str, Optional[str]]:
        """Complete animation processing pipeline"""
        
        # Check model and environment
        model_ok, model_msg = self.check_model_files()
        if not model_ok:
            return False, f"Model check failed: {model_msg}", None
        
        env_ok, env_msg = self.check_environment()
        if not env_ok:
            return False, f"Environment check failed: {env_msg}", None
        
        if progress_callback:
            progress_callback(0.1, "Starting preprocessing...")
        
        # Step 1: Preprocessing
        preprocess_ok, preprocess_msg, processed_path = self.preprocess_inputs(
            video_path, image_path, mode, resolution
        )
        
        if not preprocess_ok:
            return False, f"Preprocessing failed: {preprocess_msg}", None
        
        if progress_callback:
            progress_callback(0.5, "Running inference...")
        
        # Step 2: Inference
        inference_ok, inference_msg, output_path = self.run_inference(
            processed_path, mode, use_optimization
        )
        
        if not inference_ok:
            return False, f"Inference failed: {inference_msg}", None
        
        if progress_callback:
            progress_callback(1.0, "Complete!")
        
        return True, f"Animation completed successfully! {inference_msg}", output_path