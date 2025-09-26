#!/usr/bin/env python3
"""
Wan2.2 Animate - Gradio Interface
Character Animation and Replacement Tool
"""

import gradio as gr
import os
import sys
import time
import shutil
from pathlib import Path
from typing import Optional, Tuple, Dict, Any

# Import our Wan wrapper
from wan_wrapper import Wan2AnimateWrapper

class Wan2AnimateInterface:
    def __init__(self):
        self.wan_wrapper = Wan2AnimateWrapper()
        self.workspace = Path("workspace")
        self.inputs_dir = self.workspace / "inputs"
        self.outputs_dir = self.workspace / "outputs"
        self.temp_dir = self.workspace / "temp"
        
        # Create directories if they don't exist
        for dir_path in [self.inputs_dir, self.outputs_dir, self.temp_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def check_model_availability(self) -> Tuple[bool, str]:
        """Check if the Wan2.2-Animate-14B model is available"""
        model_ok, model_msg = self.wan_wrapper.check_model_files()
        env_ok, env_msg = self.wan_wrapper.check_environment()
        
        if not model_ok:
            return False, f"❌ {model_msg}"
        
        if not env_ok:
            return False, f"❌ {env_msg}"
        
        return True, f"✅ Model ready! {env_msg}"
    
    def process_animation(
        self,
        video_file: Optional[str],
        reference_image: Optional[str],
        mode: str,
        resolution: str,
        use_optimization: bool,
        progress=gr.Progress()
    ) -> Tuple[Optional[str], str]:
        """Process animation/replacement request"""
        
        # Check inputs
        if not video_file or not reference_image:
            return None, "❌ Please upload both video and reference image"
        
        # Check model
        model_available, model_status = self.check_model_availability()
        if not model_available:
            return None, f"❌ Model not available: {model_status}"
        
        try:
            # Progress callback for the wrapper
            def progress_callback(value, desc):
                progress(value, desc=desc)
            
            # Run the complete processing pipeline
            success, message, output_path = self.wan_wrapper.process_animation(
                video_path=video_file,
                image_path=reference_image,
                mode=mode,
                resolution=resolution,
                use_optimization=use_optimization,
                progress_callback=progress_callback
            )
            
            if success and output_path:
                return output_path, f"✅ {message}"
            else:
                return None, f"❌ {message}"
            
        except Exception as e:
            return None, f"❌ Unexpected error: {str(e)}"
    
    def create_interface(self) -> gr.Blocks:
        """Create the Gradio interface"""
        
        # Custom CSS for better styling
        css = """
        .main-container {
            max-width: 1200px;
            margin: 0 auto;
        }
        .status-box {
            padding: 10px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .success { background-color: #d4edda; color: #155724; }
        .error { background-color: #f8d7da; color: #721c24; }
        .warning { background-color: #fff3cd; color: #856404; }
        """
        
        with gr.Blocks(
            title="Wan2.2 Animate",
            theme=gr.themes.Soft(),
            css=css
        ) as interface:
            
            gr.Markdown("""
            # 🎬 Wan2.2 Animate
            ### Character Animation and Replacement Tool
            
            Upload a video and reference image to create character animations or replacements.
            """)
            
            # Model status
            model_available, model_status = self.check_model_availability()
            status_class = "success" if model_available else "error"
            
            gr.Markdown(f"""
            <div class="status-box {status_class}">
                <strong>Model Status:</strong> {model_status}
            </div>
            """)
            
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### 📁 Input Files")
                    
                    video_input = gr.File(
                        label="Input Video",
                        file_types=[".mp4", ".avi", ".mov"],
                        type="filepath"
                    )
                    
                    image_input = gr.File(
                        label="Reference Image", 
                        file_types=[".jpg", ".jpeg", ".png"],
                        type="filepath"
                    )
                    
                    gr.Markdown("### ⚙️ Settings")
                    
                    mode_select = gr.Radio(
                        choices=["Animation", "Replacement"],
                        value="Animation",
                        label="Processing Mode",
                        info="Animation: Character mimics video motion | Replacement: Replace character in video"
                    )
                    
                    resolution_select = gr.Dropdown(
                        choices=["720p (1280x720)", "480p (640x480)"],
                        value="720p (1280x720)",
                        label="Output Resolution"
                    )
                    
                    optimization_check = gr.Checkbox(
                        value=True,
                        label="Use Memory Optimization",
                        info="Recommended for 16GB VRAM (enables --offload_model --convert_model_dtype --t5_cpu)"
                    )
                    
                    process_btn = gr.Button(
                        "🚀 Generate Animation",
                        variant="primary",
                        size="lg"
                    )
                
                with gr.Column(scale=1):
                    gr.Markdown("### 📺 Output")
                    
                    output_video = gr.Video(
                        label="Generated Animation",
                        height=400
                    )
                    
                    status_output = gr.Textbox(
                        label="Status",
                        lines=3,
                        max_lines=10,
                        interactive=False
                    )
                    
                    download_btn = gr.DownloadButton(
                        "📥 Download Result",
                        visible=False
                    )
            
            # Theme selector
            with gr.Row():
                gr.Markdown("### 🎨 Interface Theme")
                theme_radio = gr.Radio(
                    choices=["Light", "Dark", "Soft"],
                    value="Soft",
                    label="Theme"
                )
            
            # Event handlers
            process_btn.click(
                fn=self.process_animation,
                inputs=[
                    video_input,
                    image_input, 
                    mode_select,
                    resolution_select,
                    optimization_check
                ],
                outputs=[output_video, status_output],
                show_progress=True
            )
            
            # Theme change handler (placeholder)
            def change_theme(theme_name):
                return f"Theme changed to {theme_name} (restart required for full effect)"
            
            theme_radio.change(
                fn=change_theme,
                inputs=[theme_radio],
                outputs=[status_output]
            )
            
            gr.Markdown("""
            ---
            ### 📋 Instructions:
            1. **Upload Files**: Select input video (.mp4, .avi, .mov) and reference image (.jpg, .png)
            2. **Choose Mode**: 
               - **Animation**: Character image will mimic the human motion from the video
               - **Replacement**: Replace the character in the video with your reference image
            3. **Configure Settings**: Choose resolution and optimization options
            4. **Generate**: Click the generate button and wait for processing
            5. **Download**: Save your generated animation
            
            ### 💡 Tips:
            - Use **Memory Optimization** for better performance on 16GB VRAM
            - Start with **720p** resolution, fallback to **480p** if needed
            - Processing time depends on video length and resolution
            """)
        
        return interface

def main():
    """Main function to launch the interface"""
    app = Wan2AnimateInterface()
    interface = app.create_interface()
    
    # Launch with public sharing disabled by default
    interface.launch(
        server_name="127.0.0.1",
        server_port=7861,
        share=False,
        debug=True,
        show_error=True
    )

if __name__ == "__main__":
    main()