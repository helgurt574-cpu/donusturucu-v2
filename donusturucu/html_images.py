"""Fit HTML pictures to the printed page before LibreOffice lays them out.

LibreOffice places an <img> without a size at its pixel size (96 dpi), so a
1600 px photo becomes ~42 cm wide and is cut off at the page edge. The HTML is
also converted from a copy in the work folder, and headless LibreOffice does
not load linked pictures at all; local pictures are read from the original
file's folder and embedded.
The file is edited as bytes so its own character encoding stays untouched.
"""
import base64,mimetypes,re,struct,urllib.parse
from pathlib import Path

MAX_WIDTH=640   # px at 96 dpi = 16.9 cm: inside the text width of A4 and Letter
MAX_HEIGHT=900  # px = 23.8 cm: leaves room for a heading or caption on A4

IMG=re.compile(rb'<img\b[^>]*>',re.I|re.S)
ATTR=re.compile(rb'''([A-Za-z_:][-\w:.]*)\s*=\s*("[^"]*"|'[^']*'|[^\s"'>]+)''',re.S)
LENGTH=re.compile(rb'^\s*(\d+(?:\.\d+)?)\s*(?:px)?\s*$',re.I)
LOADABLE={'image/png','image/jpeg','image/gif','image/bmp'}  # what LibreOffice's HTML import can show
STYLE_SIZE=re.compile(rb'(?:^|;)\s*(?:max-|min-)?(?:width|height)\s*:[^;]*',re.I)

def image_size(data):
    """Pixel size from the file header (PNG, GIF, BMP, WebP, JPEG), or None."""
    try:
        if data[:8]==b'\x89PNG\r\n\x1a\n':return struct.unpack('>II',data[16:24])
        if data[:6] in (b'GIF87a',b'GIF89a'):return struct.unpack('<HH',data[6:10])
        if data[:2]==b'BM':w,h=struct.unpack('<ii',data[18:26]);return w,abs(h)
        if data[:4]==b'RIFF' and data[8:12]==b'WEBP':
            chunk=data[12:16]
            if chunk==b'VP8X':return 1+int.from_bytes(data[24:27],'little'),1+int.from_bytes(data[27:30],'little')
            if chunk==b'VP8 ':w,h=struct.unpack('<HH',data[26:30]);return w&0x3fff,h&0x3fff
            if chunk==b'VP8L':bits=int.from_bytes(data[21:25],'little');return (bits&0x3fff)+1,((bits>>14)&0x3fff)+1
        if data[:2]==b'\xff\xd8':
            i=2
            while i+9<len(data):
                if data[i]!=0xff:i+=1;continue
                marker=data[i+1]
                if marker==0xff:i+=1;continue
                if marker in (0xd8,0x01) or 0xd0<=marker<=0xd7:i+=2;continue
                if 0xc0<=marker<=0xcf and marker not in (0xc4,0xc8,0xcc):
                    h,w=struct.unpack('>HH',data[i+5:i+9]);return w,h
                i+=2+struct.unpack('>H',data[i+2:i+4])[0]
    except (struct.error,IndexError):pass
    return None

def _mime(data):
    for magic,mime in ((b'\x89PNG',"image/png"),(b'GIF8',"image/gif"),(b'\xff\xd8',"image/jpeg"),(b'BM',"image/bmp")):
        if data.startswith(magic):return mime
    if data[:4]==b'RIFF' and data[8:12]==b'WEBP':return 'image/webp'
    return None

def _local_path(src,base):
    """The file an <img src> points to on this computer, or None (data, web, missing)."""
    parts=urllib.parse.urlsplit(src)
    if parts.scheme=='file':path=Path(urllib.parse.unquote(parts.path.lstrip('/') if len(parts.path)>2 and parts.path[2]==':' else parts.path))
    elif parts.scheme and len(parts.scheme)>1:return None
    elif re.match(r'^[A-Za-z]:[\\/]',src):path=Path(src)
    else:path=base/urllib.parse.unquote(parts.path)
    return path if path.is_file() else None

def _read(src,base):
    if src.startswith('data:'):
        header,_,payload=src.partition(',')
        try:return base64.b64decode(payload) if ';base64' in header.lower() else urllib.parse.unquote_to_bytes(payload)
        except ValueError:return None
    path=_local_path(src,base)
    return path.read_bytes() if path else None

def _unquote(value):return value[1:-1] if value[:1] in (b'"',b"'") else value

def _edit(tag,changes):
    """Replace, drop (None) or add attributes; everything else in the tag stays as written."""
    seen=set()
    def replace(match):
        name=match.group(1).lower()
        if name not in changes:return match.group(0)
        seen.add(name);value=changes[name]
        return b'' if value is None else match.group(1)+b'="'+value+b'"'
    tag=ATTR.sub(replace,tag)
    extra=b''.join(b' '+name+b'="'+value+b'"' for name,value in changes.items() if name not in seen and value is not None)
    end=-2 if tag.endswith(b'/>') else -1
    return tag[:end].rstrip()+extra+tag[end:]

def _length(attrs,name):
    """A size in pixels from the attribute or the inline style, or None (missing, %, em…)."""
    match=LENGTH.match(attrs.get(name,b''))
    if match:return float(match.group(1))
    match=re.search(rb'(?:^|;)\s*'+name+rb'\s*:\s*(\d+(?:\.\d+)?)px\s*(?:;|$)',attrs.get(b'style',b''),re.I)
    return float(match.group(1)) if match else None

def _embed(data,mime):return b'data:'+mime.encode()+b';base64,'+base64.b64encode(data)

def _fit(tag,base,to_png):
    attrs={name.lower():_unquote(value) for name,value in ATTR.findall(tag)}
    src=attrs.get(b'src',b'').decode('utf-8','replace').strip()
    if not src:return tag
    changes={}
    data=_read(src,base)
    if data and _mime(data) not in LOADABLE and to_png:
        # LibreOffice's HTML import shows WebP and similar formats as a broken-picture box.
        converted=to_png(data)
        if converted:data=converted;changes[b'src']=_embed(data,'image/png')
    if data and b'src' not in changes and not src.startswith('data:'):
        # Headless LibreOffice never loads linked pictures (even next to the file), so embed them.
        mime=_mime(data) or mimetypes.guess_type(urllib.parse.urlsplit(src).path)[0]
        if mime:changes[b'src']=_embed(data,mime)
    size=image_size(data) if data else None
    if size and (size[0]<=0 or size[1]<=0):size=None
    width,height=_length(attrs,b'width'),_length(attrs,b'height')
    percent=re.match(rb'^\s*(\d+(?:\.\d+)?)\s*%\s*$',attrs.get(b'width',b''))
    force=False
    if percent:
        if not size or height is not None or b'%' in attrs.get(b'height',b''):return _edit(tag,changes) if changes else tag
        # "width=N%" alone is stretched out of proportion by LibreOffice; give the same width in pixels.
        width=MAX_WIDTH*min(float(percent.group(1)),100)/100;force=True
    if width and height:w,h=width,height
    elif width:w,h=width,(width*size[1]/size[0] if size else None)
    elif height:w,h=(height*size[0]/size[1] if size else None),height
    elif size:w,h=size
    else:return _edit(tag,changes) if changes else tag
    scale=min(1.0,MAX_WIDTH/w if w else 1.0,MAX_HEIGHT/h if h else 1.0)
    if scale<1.0 or force:
        if w:changes[b'width']=str(max(1,round(w*scale))).encode()
        if h:changes[b'height']=str(max(1,round(h*scale))).encode()
        if b'style' in attrs:changes[b'style']=STYLE_SIZE.sub(b'',attrs[b'style']).strip(b' ;')
    return _edit(tag,changes) if changes else tag

def fit_images(source,target,base,to_png=None):
    """Write `source` to `target` with every picture fitted to the page; return the file to convert.
    `to_png(data)` turns a picture LibreOffice cannot show into PNG bytes (or returns None)."""
    html=Path(source).read_bytes()
    fitted=IMG.sub(lambda m:_fit(m.group(0),Path(base),to_png),html)
    if fitted==html:return Path(source)
    Path(target).write_bytes(fitted);return Path(target)
