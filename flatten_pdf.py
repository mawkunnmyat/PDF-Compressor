import fitz  # PyMuPDF
import os

def compress_pdf_snapshot(input_path, output_path, dpi=130, quality=60):
    """
    Converts each page to a single JPEG image to merge layers 
    (fixing the missing data issue) and drastically reduce size.
    
    Args:
        dpi (int): Resolution. 72 is screen standard. 130 is good for reading. 
                   Lower this number (e.g., to 96) to make the file smaller.
        quality (int): Image quality (1-100). Lower = smaller file.
    """
    try:
        print(f"Processing: {input_path}...")
        
        # Open the original PDF
        doc = fitz.open(input_path)
        # Create a new empty PDF
        new_doc = fitz.open()

        page_count = len(doc)

        for i, page in enumerate(doc):
            print(f"  - Snapshotting page {i+1} of {page_count}...")
            
            # 1. Take a picture (Pixmap) of the page
            # matrix controls the zoom/quality (dpi / 72)
            zoom = dpi / 72
            matrix = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=matrix, alpha=False) # alpha=False forces white background
            
            # 2. Compress this picture into JPEG bytes
            img_bytes = pix.tobytes("jpeg", jpg_quality=quality)
            
            # 3. Create a new page in the new PDF with the same dimensions
            new_page = new_doc.new_page(width=page.rect.width, height=page.rect.height)
            
            # 4. Paste the compressed picture onto the new page
            new_page.insert_image(new_page.rect, stream=img_bytes)

        # Save the new PDF
        new_doc.save(output_path, garbage=4, deflate=True)
        
        # Calculate stats
        original_size = os.path.getsize(input_path)
        new_size = os.path.getsize(output_path)
        savings = ((original_size - new_size) / original_size) * 100

        print(f"\nDone! Saved to: {output_path}")
        print(f"Original: {original_size / 1024:.2f} KB")
        print(f"New:      {new_size / 1024:.2f} KB")
        print(f"Reduction: {savings:.2f}%")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    source = "About Page Guide.pdf"
    destination = "About Page Guide_final.pdf"
    
    if os.path.exists(source):
        # SETTINGS:
        # dpi=130 and quality=60 is a good balance.
        # If you want it even SMALLER, change dpi to 96.
        compress_pdf_snapshot(source, destination, dpi=130, quality=60)
    else:
        print(f"File not found: {source}")