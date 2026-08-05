import os
import zipfile
import docx
import fitz

fixture_dir = "tests/fixtures"
os.makedirs(fixture_dir, exist_ok=True)

# 1. DOCX
doc = docx.Document()
doc.add_heading('Chapter 1', 1)
doc.add_paragraph('This is a test paragraph with a soft\u00ADhyphen and line wrap-\nexample.')
table = doc.add_table(rows=1, cols=1)
table.cell(0,0).text = 'Table cell content'
doc.save(os.path.join(fixture_dir, "sample.docx"))

# 2. PDF
pdf = fitz.open()
page = pdf.new_page()
page.insert_text((50, 50), "Running Header")
page.insert_text((50, 100), "This is a simple PDF paragraph.")
page2 = pdf.new_page()
page2.insert_text((50, 50), "Running Header")
page2.insert_text((50, 100), "Second page content.")
pdf.save(os.path.join(fixture_dir, "sample.pdf"))

# 3. EPUB
epub_path = os.path.join(fixture_dir, "sample.epub")
with zipfile.ZipFile(epub_path, 'w') as zf:
    zf.writestr("META-INF/container.xml", '''<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>''')
    zf.writestr("OEBPS/content.opf", '''<?xml version="1.0"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0">
  <manifest><item id="ch1" href="ch1.xhtml" media-type="application/xhtml+xml"/></manifest>
  <spine><itemref idref="ch1"/></spine>
</package>''')
    zf.writestr("OEBPS/ch1.xhtml", '''<html xmlns="http://www.w3.org/1999/xhtml">
<body><h1 class="title">EPUB Heading</h1><p style="color:red">EPUB paragraph with a zero\u200Bwidth space.</p></body></html>''')

# 4. IDML
idml_path = os.path.join(fixture_dir, "sample.idml")
with zipfile.ZipFile(idml_path, 'w') as zf:
    zf.writestr("Stories/Story_1.xml", '''<?xml version="1.0"?>
<idPkg:Story xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging">
  <Story>
    <ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/Heading 1">
      <CharacterStyleRange><Content>IDML Heading</Content></CharacterStyleRange>
    </ParagraphStyleRange>
    <ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/BodyText">
      <CharacterStyleRange><Content>IDML paragraph.</Content></CharacterStyleRange>
    </ParagraphStyleRange>
  </Story>
</idPkg:Story>''')

print("Fixtures created successfully.")
