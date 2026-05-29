import os
import shutil
import datetime
import exifread
from hachoir.parser import createParser
from hachoir.metadata import extractMetadata

from PIL import Image
import pillow_heif

# Register HEIF opener
pillow_heif.register_heif_opener()

def get_media_date(file_path):
    """
    Extract date from media file.
    Returns: string YYYY-MM-DD
    """
    date = None
    
    # 1. Try EXIF (Photos)
    ext = os.path.splitext(file_path)[1].lower()
    if ext in ['.jpg', '.jpeg', '.png', '.heic', '.webp']:
        try:
            with open(file_path, 'rb') as f:
                # Disable process_file logging or catch it
                tags = exifread.process_file(f, stop_tag='EXIF DateTimeOriginal', details=False, quiet=True)
                if 'EXIF DateTimeOriginal' in tags:
                    date_str = str(tags['EXIF DateTimeOriginal'])
                    date = datetime.datetime.strptime(date_str[:10], '%Y:%m:%d')
        except:
            pass

        if not date:
            try:
                img = Image.open(file_path)
                exif_data = img._getexif()
                if exif_data:
                    date_str = exif_data.get(36867)
                    if date_str:
                        date = datetime.datetime.strptime(date_str[:10], '%Y:%m:%d')
            except:
                pass

    # 2. Try Hachoir (Videos)
    if not date and ext in ['.mp4', '.mov', '.avi', '.mkv', '.wmv']:
        try:
            parser = createParser(file_path)
            if parser:
                with parser:
                    metadata = extractMetadata(parser)
                    if metadata and metadata.has('creation_date'):
                        date = metadata.get('creation_date')
        except:
            pass

    # 3. Fallback to Modified Date (For Docs, PDF, etc.)
    if not date:
        try:
            mtime = os.path.getmtime(file_path)
            date = datetime.datetime.fromtimestamp(mtime)
        except:
            date = datetime.datetime.now()

    return date.strftime('%Y-%m-%d')

def get_safe_path(target_dir, filename):
    name, ext = os.path.splitext(filename)
    counter = 1
    target_path = os.path.join(target_dir, filename)
    while os.path.exists(target_path):
        target_path = os.path.join(target_dir, f"{name} ({counter}){ext}")
        counter += 1
    return target_path

def move_file(source_path, target_root, category):
    filename = os.path.basename(source_path)
    if category == 'moments':
        date_str = get_media_date(source_path)
        target_dir = os.path.join(target_root, 'moments', date_str)
    else:
        target_dir = os.path.join(target_root, 'sampah')
        
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
        
    target_path = get_safe_path(target_dir, filename)
    shutil.move(source_path, target_path)
    return target_path
