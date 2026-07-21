import gradio as gr
import fitz  # PyMuPDF
from PIL import Image, ImageOps
import numpy as np
import io
import os

def process_and_compress_page(pil_img, mode="bw"):
    """
    Processes the page and converts it into a light, compressed byte stream.
    """
    img_rgb = pil_img.convert("RGB")
    
    if mode == "negative":
        # Classic color inversion
        processed = ImageOps.invert(img_rgb)
        
        # Save as optimized JPEG (high compression for full-color images)
        img_byte_arr = io.BytesIO()
        processed.save(img_byte_arr, format='JPEG', quality=75, optimize=True)
        return img_byte_arr.getvalue()
    
    else:  # mode == "bw"
        # High contrast thresholding
        gray = np.array(img_rgb.convert("L"), dtype=np.float32)
        bg_thresh, ink_thresh = 50.0, 100.0
        
        stroke_factor = np.clip((gray - bg_thresh) / (ink_thresh - bg_thresh), 0.0, 1.0)
        cleaned_gray = (1.0 - stroke_factor) * 255.0 + stroke_factor * 20.0
        
        processed = Image.fromarray(cleaned_gray.astype(np.uint8)).convert("L")
        
        # Grayscale JPEGs are tiny (usually ~150KB - 300KB per page)
        img_byte_arr = io.BytesIO()
        processed.save(img_byte_arr, format='JPEG', quality=70, optimize=True)
        return img_byte_arr.getvalue()


def convert_single_pdf(file_path, output_dir, mode, dpi):
    """Processes an individual PDF file with optimized stream compression."""
    filename = os.path.basename(file_path)
    base_name, ext = os.path.splitext(filename)
    output_pdf_path = os.path.join(output_dir, f"{base_name}_{mode}_{ext}")

    doc = fitz.open(file_path)
    printable_pdf = fitz.open()

    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # Render at requested DPI
        zoom = dpi / 72
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)

        raw_img = Image.open(io.BytesIO(pix.tobytes("png")))
        
        # Process and retrieve compressed image bytes directly
        compressed_image_bytes = process_and_compress_page(raw_img, mode=mode)

        # Build page in output PDF
        rect = page.rect
        new_page = printable_pdf.new_page(width=rect.width, height=rect.height)
        new_page.insert_image(rect, stream=compressed_image_bytes)

    # Deflate PDF structures for additional compression
    printable_pdf.save(output_pdf_path, deflate=True, garbage=4)
    printable_pdf.close()
    doc.close()
    
    return output_pdf_path


def batch_process_pdfs(files, output_folder, mode_display_name, dpi_val, progress=gr.Progress()):
    if not files:
        return "⚠️ Please upload or select at least one PDF file.", []

    if not output_folder or not output_folder.strip():
        output_folder = "converted_notes_output"
    
    os.makedirs(output_folder, exist_ok=True)
    
    mode = "bw" if "Black & White" in mode_display_name else "negative"
    
    processed_paths = []
    log_messages = []
    total_files = len(files)
    
    for idx, file_obj in enumerate(files):
        file_path = file_obj.name
        file_name = os.path.basename(file_path)
        
        progress((idx) / total_files, desc=f"Compressing & Processing {idx+1}/{total_files}: {file_name}")
        
        try:
            out_path = convert_single_pdf(file_path, output_folder, mode, dpi=int(dpi_val))
            
            # File size calculation for UI display
            size_mb = os.path.getsize(out_path) / (1024 * 1024)
            processed_paths.append(out_path)
            log_messages.append(f"✓ Converted: {file_name} ({size_mb:.2f} MB)")
        except Exception as e:
            log_messages.append(f"❌ Failed ({file_name}): {str(e)}")

    summary = (
        f"### 🎉 Conversion Complete!\n"
        f"**Saved to folder:** `{os.path.abspath(output_folder)}`  \n"
        f"**Successfully converted:** {len(processed_paths)} / {total_files} files\n\n"
        + "\n".join([f"- {msg}" for msg in log_messages])
    )
    
    return summary, processed_paths


# --- GRADIO WEB INTERFACE ---
with gr.Blocks(title="Compressed Coaching Note Converter", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        """
        # 📚 Compressed Coaching Note Converter
        Convert dark-mode PDF notes into **lightweight, print-ready PDFs** ($2-5\text{ MB}$ output sizes).
        """
    )
    
    with gr.Row():
        with gr.Column(scale=1):
            pdf_input = gr.File(
                label="Select PDF File(s)", 
                file_count="multiple", 
                file_types=[".pdf"]
            )
            
            mode_choice = gr.Radio(
                choices=["Pure Black & White (Ultra Light)", "Negative / Inverted Colors"],
                value="Pure Black & White (Ultra Light)",
                label="Conversion Mode"
            )
            
            output_dir_input = gr.Textbox(
                label="Output Folder Path",
                value="./printable_notes_output",
                placeholder="Enter path to store output PDFs..."
            )
            
            dpi_slider = gr.Slider(
                minimum=100, 
                maximum=250, 
                value=150, 
                step=25, 
                label="Resolution DPI (150 DPI is sweet spot for crisp text & tiny size)"
            )
            
            convert_btn = gr.Button("🚀 Convert & Compress PDFs", variant="primary", size="lg")

        with gr.Column(scale=1):
            status_output = gr.Markdown(label="Status")
            download_files = gr.File(label="Download Converted PDFs", file_count="multiple")

    convert_btn.click(
        fn=batch_process_pdfs,
        inputs=[pdf_input, output_dir_input, mode_choice, dpi_slider],
        outputs=[status_output, download_files]
    )

if __name__ == "__main__":
    demo.launch(inbrowser=True)