from PIL import Image
import os

def create_stego_image():
    # Create a simple image with hidden flag using LSB steganography
    img = Image.new('RGB', (300, 300), color='darkgreen')
    pixels = img.load()
    
    # Flag to hide
    flag = "FLAG{lsb_stego_101}"
    binary_flag = ''.join(format(ord(c), '08b') for c in flag)
    
    # Hide flag in LSB of blue channel
    idx = 0
    for y in range(img.height):
        for x in range(img.width):
            if idx < len(binary_flag):
                r, g, b = pixels[x, y]
                # Modify LSB of blue channel
                b = (b & 0xFE) | int(binary_flag[idx])
                pixels[x, y] = (r, g, b)
                idx += 1
    
    # Save image
    img.save('static/images/stego1.png')
    print("Created stego1.png with flag: FLAG{lsb_stego_101}")

def create_stego2_image():
    # Create second stego image with EXIF metadata
    img = Image.new('RGB', (300, 300), color='darkblue')
    
    # Add metadata
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(img)
    draw.text((50, 150), "FLAG{exif_is_leaking}", fill="white")
    
    # Save image
    img.save('static/images/stego2.jpg')
    print("Created stego2.jpg with flag: FLAG{exif_is_leaking}")

if __name__ == '__main__':
    create_stego_image()
    create_stego2_image()