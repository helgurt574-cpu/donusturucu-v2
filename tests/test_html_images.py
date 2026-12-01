"""HTML pictures must fit the PDF page: big, linked, WebP and percentage-sized ones."""
from pathlib import Path
import base64
import re
import subprocess
import tempfile
import unittest
import zlib,struct
from donusturucu import core
from donusturucu.html_images import MAX_WIDTH,MAX_HEIGHT,fit_images,image_size

def png(w,h):
    rows=b''.join(b'\0'+b''.join(bytes((x*255//w,120,y*255//h)) for x in range(w)) for y in range(h))
    chunk=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b'')

def imgs(html):return re.findall(rb'<img\b[^>]*>',html)
def attr(tag,name):m=re.search(rb'\b'+name+rb'="([^"]*)"',tag);return m.group(1).decode() if m else None

class FitTests(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory(prefix='donustur-img-');self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def fit(self,body,to_png=None):
        src=self.root/'in.html';src.write_bytes(b'<html><body>'+body+b'</body></html>')
        return imgs(fit_images(src,self.root/'out.html',self.root,to_png).read_bytes())
    def test_sizes_from_headers(self):
        self.assertEqual(image_size(png(1600,1000)),(1600,1000))
        self.assertIsNone(image_size(b'not a picture'))
    def test_large_embedded_picture_is_scaled_keeping_ratio(self):
        tag,=self.fit(b'<img src="data:image/png;base64,'+base64.b64encode(png(1600,1000))+b'">')
        self.assertEqual((attr(tag,b'width'),attr(tag,b'height')),(str(MAX_WIDTH),str(round(1000*MAX_WIDTH/1600))))
    def test_tall_picture_is_limited_by_height(self):
        (self.root/'tall.png').write_bytes(png(300,1500))
        tag,=self.fit(b'<img src="tall.png">')
        self.assertEqual(attr(tag,b'height'),str(MAX_HEIGHT));self.assertEqual(attr(tag,b'width'),str(round(300*MAX_HEIGHT/1500)))
    def test_small_picture_keeps_its_size(self):
        tag,=self.fit(b'<img src="data:image/png;base64,'+base64.b64encode(png(120,80))+b'">')
        self.assertIsNone(attr(tag,b'width'))
    def test_linked_picture_with_unicode_name_is_embedded(self):
        (self.root/'haber görseli.png').write_bytes(png(50,40))
        tag,=self.fit('<img alt="x" src="haber%20g%C3%B6rseli.png"/>'.encode())
        self.assertTrue(attr(tag,b'src').startswith('data:image/png;base64,'));self.assertEqual(attr(tag,b'alt'),'x');self.assertTrue(tag.endswith(b'/>'))
    def test_inline_style_size_is_replaced(self):
        tag,=self.fit(b'<img style="width:2400px;border:1px solid red" src="data:image/png;base64,'+base64.b64encode(png(240,160))+b'">')
        self.assertEqual(attr(tag,b'width'),str(MAX_WIDTH));self.assertEqual(attr(tag,b'style'),'border:1px solid red')
    def test_percentage_width_gets_a_proportional_height(self):
        tag,=self.fit(b'<img width="50%" src="data:image/png;base64,'+base64.b64encode(png(800,400))+b'">')
        self.assertEqual((attr(tag,b'width'),attr(tag,b'height')),(str(MAX_WIDTH//2),str(MAX_WIDTH//4)))
    def test_unreachable_picture_keeps_a_page_sized_box(self):
        tag,=self.fit(b'<img src="https://example.com/a.png" width="2000" height="1000">')
        self.assertEqual((attr(tag,b'width'),attr(tag,b'height'),attr(tag,b'src')),(str(MAX_WIDTH),str(MAX_WIDTH//2),'https://example.com/a.png'))
    def test_unsupported_format_goes_through_png_conversion(self):
        (self.root/'a.webp').write_bytes(b'RIFF\0\0\0\0WEBPVP8 ')
        tag,=self.fit(b'<img src="a.webp">',to_png=lambda data:png(1280,640))
        self.assertTrue(attr(tag,b'src').startswith('data:image/png;base64,'));self.assertEqual(attr(tag,b'width'),str(MAX_WIDTH))
    def test_untouched_html_is_not_rewritten(self):
        src=self.root/'plain.html';src.write_text('<p>Merhaba</p>',encoding='utf-8')
        self.assertEqual(fit_images(src,self.root/'out.html',self.root),src)

class PdfTests(unittest.TestCase):
    """Through LibreOffice: every picture is inside the A4 text area and the text stays on one page."""
    def setUp(self):self.tmp=tempfile.TemporaryDirectory(prefix='donustur-img-pdf-');self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def test_html_to_pdf_pictures_fit_the_page(self):
        (self.root/'yan.png').write_bytes(png(1600,1000))
        subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc=s=1800x900','-frames:v','1','-y',str(self.root/'foto.webp')],check=True)
        big=base64.b64encode(png(2000,1200)).decode()
        page=self.root/'Haber sayfası.html'
        page.write_text('<!DOCTYPE html><html><head><meta charset="utf-8"></head><body><h2>Başlık</h2>'
            f'<img src="data:image/png;base64,{big}"><p>Gömülü</p><img src="yan.png"><p>Bağlantılı</p><img src="foto.webp"><p>WebP</p></body></html>',encoding='utf-8')
        pdf=core.Runner().convert(core.detect(page),'pdf',self.root/'out')
        listing=subprocess.run(['pdfimages','-list',str(pdf)],capture_output=True,text=True,check=True).stdout.splitlines()[2:]
        sizes=sorted({(int(r.split()[3]),int(r.split()[4])) for r in listing})
        self.assertEqual(sizes,[(1600,1000),(1800,900),(2000,1200)],listing)
        for row in listing:
            width_cm=int(row.split()[3])/int(row.split()[12])*2.54
            self.assertLessEqual(width_cm,17.0,row)

if __name__=='__main__':unittest.main()
