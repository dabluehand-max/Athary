# Handoff: Ahmad Haddad's three artist's books

Open a Claude Code session on Ahmad's laptop (Claude desktop app → Code, or `claude` in a terminal), inside a clone of `dabluehand-max/athary`, and paste this:

> Check out the branch `claude/youthful-mendel-7owzt5`, read `haddad-books/HANDOFF_PROMPT.md` from top to bottom, then continue from "What to do next". Talk to me in casual Gulf Arabic.

Everything below is for that session.

---

## Who and what

You are continuing a book project for Ahmad Haddad: visual artist and writer, founder of Haddad Studio (JAX District, Riyadh). Talk to him in casual Gulf Arabic/English. He has ADHD: short steps, no long recaps. Anything written for third parties (book copy, captions) is clean formal Arabic. Banned in both registers: clichés, filler connectors, the "ليس… بل" structure, inflated enthusiasm, canned closings. Run a separate review pass on any Arabic you write. He wants your opinion argued, then the final call left to him. He does not want files or artifacts he did not ask for.

## His goals (in his words, 3 Dec 2026)

- Take part in the **next PaperBack Art Book Fair**, then possibly the Riyadh International Book Fair.
- Have **more than one book** as an artist: books that show his artworks, talk about them, show his writing, and tie the two together.
- The books must be **art books, not documentation**: images filling the page, texts shown in an artistic way.
- Earlier answers: primary goal = a limited-edition artist's book (numbered, signed, the book itself an artwork). Secondary = a product the public can buy. Language = fully bilingual, every text in Arabic and English.

PaperBack facts found so far are under "Fairs" near the end of this file. Most were read in search extracts, not on the pages themselves: verify from the laptop before quoting.

## Where the work stands (7 Dec 2026)

All three books are laid out from cover to colophon as review proofs. Ahmad has received the three PDFs and has **not reacted to any of them yet**. Nothing is print-ready: images are at website resolution, and every translation and every piece of Arabic written by Claude awaits his review.

| | Book 1 | Book 2 | Book 3 |
|---|---|---|---|
| Title | «أخيط الحياة بالرسم والشعر» / *I Stitch Life with Drawing and Poetry* | «كيف يتحرك السعودي؟» / *How Does the Saudi Move?* | «الخطوة الثالثة» / *The Third Step* |
| What it is | All 35 literary texts and two prose openers, with the pen drawings | The agal study in full, the study «حدود جمال الرجل السعودي», the statement of «كبرت» | Paintings, pastel, collage, digital work, figure drawing, one installation; statements, biography, CV |
| Pages | 320 (20 signatures) | 240 (15 signatures) | 256 (16 signatures) |
| Accent | ballpoint blue `#2733a6` | agal black `#141414` with shemagh red `#b3261e` | burnt vermilion `#c0401a` |
| Layout script | `build/build.py` + `build/matter.py` | `build/book2.py` + `build/flow.py` | `build/book3.py` |
| Proof (screen copy) | `proofs/book1-full-v1.pdf` | `proofs/book2-full-v1.pdf` | `proofs/book3-full-v1.pdf` |

The three colours and the three titles are proposals. Book 2's title is the title of Part Four of the study; Book 3's and Book 1's are lines of his own.

## Decisions already made

1. **Three companion books, one design.** 17 × 24 cm, opens from the right. Arabic on the right-hand page, English facing it on the left. One PDF page of a "spreads" file is one opened spread (340 × 240 mm).
2. **Limited edition idea:** exposed spine sewn with thread the blue of a ballpoint pen (Book 1; a thread in each book's own colour for the other two is a suggestion, not agreed); in Book 1 one page in every copy is left blank for him to draw on by hand; numbered and signed. The trade edition has the same interior. Edition size is his decision: «نسخة ــــ من ــــ» stays blank. (A suggestion only: 95 copies, for his birth year 1995.)
3. **Art direction** (after he rejected a quiet "drawing centred on a white page" look): works fill the page and run off its edges; landscape works cross the whole opened book; titles in a hand-like script (placeholder font: Aref Ruqaa); whole pages flooded with the book's colour, text reversed in white; one line of a text set huge, as an image; reading pages stay calm (Amiri for Arabic, Crimson Pro for English); a dashed line (the "stitch") is the only ornament.
4. **Text rules:** his spelling is kept exactly («كنتي», «انتي», dropped hamzas); he writes about it himself in «أستحي من لغتي العربية». Evident typing slips fixed in Book 1 are logged in `data/textlog.md`. Nothing of his is rewritten; where something is left out, the book's "Note on This Copy" says so.
5. **Never use** the images embedded in his old blog posts or the third-party figures of the agal study (other people's work). `prep_study.py` drops them.
6. **Never invent** dates, sizes, edition numbers, exhibition names in Arabic, or biography. Ask him.

## What exists in the repo (`haddad-books/`)

| Path | What it is |
|---|---|
| `data/src/pieces.json` | The studio journal: 40 pieces by Ahmad (35 literary, 3 art texts, 2 studies). |
| `data/src/gallery.json` | 330 works with ids, titles, years, sizes, media; his bio, statement and CV. |
| `data/poems_en_1.txt`, `poems_en_2.txt`, `data/poems.json` | Book 1: draft English of the 35 texts, and every text as paired Arabic/English lines (built by `build/prep_text.py`, which fails if line counts differ). |
| `data/book2/*.json` | Book 2: the studies as ordered blocks with stable ids (`q0001`… for the agal study, `ja`/`je` for the beauty study, `k` for «كبرت»). Built by `build/prep_study.py`. |
| `data/book2/chunks/*.tsv`, `data/book2/en/*.tsv` | Book 2: the Arabic by id, and Claude's English by the same id. `TRANSLATION_BRIEF.md` holds the glossary and rules used. **The English is keyed to the ids: do not renumber blocks.** |
| `build/fetch_images.py` | Downloads web images (max about 1400 px) into `assets/img/`, and the journal photographs of the studies into `assets/journal/`. |
| `build/prep_images.py` | webp → JPEG in `assets/plates/`; pushes paper to white so a drawing sits on the page with no visible box. Per-work white points and crops. |
| `build/build.py` | The engine all three books share (spreads, placement of ink, running feet, anchors, writer), and the layout of Book 1. `build/matter.py` holds Book 1's editorial side: sequence, pairings of texts and drawings, front and back matter. |
| `build/book2.py`, `build/book2.css` | Book 2. `build/flow.py` sets long prose: the browser breaks it into pages, Python rebuilds them. `fitted()` in `book2.py` copyfits each part so Arabic and English end on the same page (type a tenth of a point smaller or larger, or the page one line deeper or shallower; it prints what it chose). |
| `build/book3.py`, `build/book3.css` | Book 3. |
| `build/render.cjs` | HTML → PDF with Playwright Chromium. |
| `build/finish_pdf.py` | Printer's file: trim and bleed boxes, right-to-left reading direction, title. |
| `build/contact.py` | Contact sheets of a spreads PDF, for checking a layout by eye. |
| `build/sample.py`, `build/book.css`, `build/paginate.js` | Earlier direction sample and engine. Superseded; kept for reference. |
| `proofs/` | PDFs shown to Ahmad. |

`assets/` and `out/` are gitignored: rebuild them on the laptop.

Set-up and build:

```
cd haddad-books/build
npm install                       # fonts (@fontsource)
npm install playwright && npx playwright install chromium
pip install pillow numpy pypdf beautifulsoup4
cd ..
python3 build/fetch_images.py && python3 build/prep_images.py
python3 build/prep_text.py        # Book 1 text; must end with "bad 0"

# one book (book1 = build.py, book2 = book2.py, book3 = book3.py)
python3 build/book2.py
node build/render.cjs out/book2-view.html  out/book2-spreads.pdf        # reading copy, one spread per page
node build/render.cjs out/book2-pages.html out/book2-pages-raw.pdf      # single pages with 3 mm bleed
python3 build/finish_pdf.py out/book2-pages-raw.pdf out/book2-pages.pdf # printer's file
python3 build/book2.py --screen && node build/render.cjs out/book2-screen.html out/book2-screen.pdf   # light copy for the phone
python3 build/contact.py out/book2-spreads.pdf out/cs/book2             # contact sheets
```

Run the normal build before `--screen`. Each build prints its spread and page count; keep every book on a multiple of 16 pages. `prep_study.py` only needs running if the journal sources change, and then the ids must stay as they are.

## What to do next

1. **Get his reaction to the three proofs**, one book at a time, starting with whichever he opens first. Ask what he wants more of and less of. Then the colours and titles.
2. **Find the originals on the laptop.** Web files are 1400 px at most: a page-filling image prints at about 150 ppi, a full-spread one at about 100 ppi. Ask him where his artwork folders are, match files to the work ids in `gallery.json` by looking at them, write the mapping to `data/hires_map.json`, copy the files to `assets/hires/` (gitignored), and make `prep_images.py` prefer them. Report which works have no high-resolution file: those need scanning (600 ppi for ballpoint line work) or reshooting. Also look for works that are on the laptop and not on the site.
3. **Book 2 is built on an old version of the study.** The book follows the version published on the site on 29 Nov 2026 (the same text as the Drive document «بحث العقال — النسخة الكاملة (مراجعة نوفمبر 2026)», 27 Nov). Ahmad says he took the research further in another conversation with Claude and nearly finished it, with images. That conversation was not visible from the cloud session. First job on Book 2: get the latest version of the study and its images from him (or from that conversation's files), compare it with `data/book2/iqal.json`, rebuild the blocks with `prep_study.py` (new ids for new blocks; existing ids and their English stay), translate what is new, and place the new images. Of the 458 image references in the 29 Nov version, only seven are his own (`/journal/agal/ya-ibn-ammi-*`); the rest (Wikimedia, Getty, shops, press) were left out on purpose because a printed book needs rights for each. Ask him which images he means before adding any; Wikimedia images under a free licence can go in with credits, Getty and shop images cannot without a licence.
4. **Book 2 also needs from the laptop:** a clean scan of the cover drawing (`identity-010`, now cut out of a phone photograph of the sketchbook); the survey export from the form (the spread now shows screenshots of its charts: redraw them from the numbers); photographs of «كبرت» (the study mentions a draft with 21 images; none is in the book); the installation photographs of «يا ابن عمي» at full size.
5. **His handwriting for the titles** (suggested to him, not yet agreed). If he agrees: he writes the "Handwriting list" below with a ballpoint on white paper, scans at 600 ppi, and you cut each one out to replace the placeholder font.
6. **Give him the review lists** ("Open questions for Ahmad") in small batches, not all at once.
7. **Verify the fair facts** in a browser, and find out how one gets a table at the next PaperBack.
8. **Print files:** 3 mm bleed is in the pages files; keep text 6–12 mm from the trim; tell the printer the book binds on the right. Make a paper dummy before any print order. Saudi route for a trade edition: content clearance (فسح), ISBN and legal deposit through King Fahd National Library.
9. Commit on `claude/youthful-mendel-7owzt5`. No pull request unless he asks. No model names in commits or files. Lovable (the studio site, project "Midad Studio") costs credits per change: read only, ask before any change.

## Editorial choices made by Claude that he has not confirmed

**Book 1.** Which drawing meets which text (`TEXT` in `build/matter.py`); the four chapter titles (his lines) and the life notes under them (from his CV only); the big lines set as images; the English of all 35 texts; the note on the text, the colophon and the "page left for the pen".

**Book 2.**
- The English of the whole agal study, both tables, the diagram labels, the statement of «كبرت» and the acknowledgements is Claude's draft. The beauty study's English is his own as published, except that the line "Here’s the translation of your text into English:" was dropped.
- Web-only sentences were cut from one paragraph (`q0007`: "this is the full text version… on the website") and its lead reworded to «كيف يُقرأ هذا البحث».
- The three diagrams are redrawn in the book's colours.
- The works of the "Identity" collection that open the parts were assigned to parts by Claude (`ART` in `book2.py`); the sentence set alone on black in each part is taken word for word from that part (`PQ`).
- Table 1's reference marks [150]–[182] were removed from the table: the reference list ends at [100].
- The answers to the survey question «ممكن تذكره؟» are left out: in the source they run together with no breaks (`ja0071`).
- One pair of emoji was removed from his English of a survey answer; the Arabic answers are printed with their own spelling.
- The second study is set from the journal's Arabic (spoken register) exactly as written.

**Book 3.**
- 201 of the 274 works outside the pen drawings are shown; the sequence and the pairings on each spread are Claude's (`CH` in `book3.py`).
- The Arabic of the collection statements, the biography, the artist's statement and the CV was drafted or edited by Claude from his site texts.
- «أصل» is printed abridged: passages copied from reference works are left out and his own lines stay.

## Open questions for Ahmad

Things in his own sources that do not agree, or look unfinished:
- The Paris exhibition is "The Lost Other" in his CV and «The Last of Others» in the agal study's caption. Which is right?
- «كبرت» in English: "I Grew Up" (his English in the study) or "You Grew Up" (his English on the statement)? The book uses "I Grew Up".
- The agal study still carries a placeholder, printed as it stands: «هذا القسم يُملأ بالنتائج والرسوم عند توفر المقاطع» (`q0171`). His own note says sources [31] and [32] need their exact titles. Foucault is cited as both [19] and [25].
- Spellings: «الثول» in the beauty study (`ja0140`); "Noura Al-Shuqair" in English; "prevision" in the Baseera statement; "Hayy Jameel, Riyadh" in the CV.
- Are the photographs filed under "painting-collage" on the site pictures of «كبرت»?
- Years, sizes and media missing for many works, most of the pen drawings among them.

Decisions that are his:
- The three-book plan, the three titles, the three colours.
- Edition sizes and price tiers.
- Arabic names of exhibitions and projects (Reflection, Sindbad: I See the Land, Delicacy of Dualities, The Lost Other, The Nest, Your Artistic Reflection, Madinah Arts Symposium, Ash Café, Azur Gallery, DaBlueHands, Intermix, POUSH). Until he gives them, the Latin form stays.
- Clearance risk for a Saudi trade edition: nudity (several works in Books 1 and 3), religious quotations and imagery, one profanity in Book 1 («كسم الأمل»), found photographs inside the collages, identifiable people in photographs, and the survey respondents' words. Whether the trade edition differs from the limited one.

Book 1, translation choices that need his word (poem id in brackets):
- [729] «لنقف أمام المرأة عراة بلا انعكاس»: translated as "the mirror". Did he mean المرآة?
- [12] «أجر الهوى معك»: translated "I tug at love with you". Is it a song lyric?
- [726] «متى يأتي ليكتب / متى يبكي ليرسم»: who comes, the sorrow or the artist?
- [699] «تجود قلبك بيديك»: translated "smooth your heart".
- [637] «رجلا مجد»: translated "an earnest man".
- [752] «ثم تبرده»: translated "file it down" (or "cool it"?). «شذب زواياك»: "honed your corners".
- [733] «الهذرجة»: "babble". «مروءة»: "chivalry".
- [1058] «لكن حادثيا معاصرا»: read as حداثيًا, "modern and contemporary".
- [1173] «يا ورد»: "O roses" (or is Ward a name?). «لا يكذب ولا يعدّ»: "does not count" (or "does not promise"?).
- [1174] «روحٌ قدسٌ وقدسين»: "a holy spirit and two holies". «وألمّ قصيدة في كفين»: "I gather a poem". «أطرق»: "I bow my head".
- [1171] «أمد يدي في الهوى»: "into love" (the pun with air is lost). The last two lines.
- English diacritics: macrons kept (nūn), dots and ʿ/ʾ should be simplified (ḥ→h, ʿ→‘) because Crimson Pro may lack them: do this in `prep_text.py`.

## Handwriting list (if he agrees to write the titles himself)

Book 1 — title: أخيط الحياة بالرسم والشعر
Chapters: هناك فراشة في فمي · لم ارسم نفسي ولا لمره بجناح · في هذا الكوكب مكان للدوائر · نحن نلهث يا ورد
Openers: أستحي من لغتي العربية · وكان القلم أولًا
Poems: فراشة في فمي · تعلم انك ستحيا · أي ربي · فالتتركيني أحبك · ضلوع · كن وحيدا · إكرهيه · افتح فاك بيديك · فرح · إن هذا الكون لا يضيع فيه شيء · الحركة الأولى · قصيدة زعلانة · ٣ · حوار مع الحزن الزعلان · غضب · الفنان يتسائل منزعجاً · محاولة نجاة ناجحة · تشبهين الجنة في كل شيء · على مهل · وردةٌ تحترقْ · ٣. · ١. · عاديّ · كتف البدائي · أنثى واحدة · جائعٌ الان · دائرة · حياة المكعب · جدة · هو لا يحبك أنتي · قليلا منك يكفي · خطوة في عشب أخضر بارد · كنتي بين يدي عيسى · أريد أن أأكل شاعرا
Also: تُركت هذه الصفحة للقلم

Book 2 — title: كيف يتحرك السعودي؟
Parts: المقدمة · مشكلة البحث والسؤال والمنهج · أنواع اللباس · كيف يتحرك السعودي؟ · كيف وصلنا إلى العقال؟ · تشريح العقال · المعاني الخفية · الحجاز · العقال في الثقافة · المقارنات العالمية · الوحدة والفردية · من البحث إلى الممارسة · النتائج والأسئلة المفتوحة والخاتمة · المراجع والملاحق
Also: حدود جمال الرجل السعودي · كبرت · the numerals ١ to ١٤

Book 3 — title: الخطوة الثالثة
Chapters: الهوية · شبه بورتريهات ذاتية · ما وراء الواقع · الأنثوي · التواصل · بصيرة · لوحات · رسم وكولاج وتوضيح · أعمال رقمية وكولاج · قبل ٤٨ · رسم الجسد واسكتشات · أصل

## References

From the first research pass (specs partly unverified: check before quoting them to anyone): Leonard Cohen, *Book of Longing* (poems with his own drawings); John Berger, *Bento's Sketchbook* (Verso); the Kamal Boullata volumes (Hirmer); Khatt Books (17 × 24 cm bilingual formats); Phaidon Contemporary Artists series; *Desert of Pharan* (Lars Müller); Irma Boom's *Sheila Hicks: Weaving as Metaphor*; Jörg Colberg on sequencing. Press profile of Ahmad: [Arab News](https://www.arabnews.pk/node/2613556/saudi-arabia).

### Second pass: layout references, fairs, pricing

How far to trust this: the cloud session could run searches but could not open most pages. Everything below was read in a search-result extract of the page cited, not in the page itself, unless marked *(inference)*, which means it is a guess. Open the pages from the laptop before any of it is quoted to Ahmad as fact or acted on, especially dates.

**Books to look at, and what each does on the page**

Arabic and bilingual:
- Etel Adnan, *The Arab Apocalypse* (Post-Apollo 1989; Litmus reprint). 59 poems with her hand-drawn signs set alongside the type; she called them "an excess of emotion". [Litmus](https://litmuspress.org/product/the-arab-apocalypse/)
- Etel Adnan's leporellos: accordion books, e.g. *Kalimat II*, 25.1 × 12.4 cm closed, 444 cm open. [Galerie Lelong](https://galerielelong.com/content/feature/1928/artworks-21619-etel-adnan-kalimat-ii-2015)
- Rachid Koraïchi / Mahmoud Darwish / Hassan Massoudy, *A Nation in Exile* (Darat al Funun 1997). Each calligraphy leaf faces an etching leaf: poem and image as equal pages. [British Museum](https://www.britishmuseum.org/collection/object/W_2016-6059-8-b)
- Dia al-Azzawi's *dafatir*, collected in *A Picture of Poetry* (Skira 2023, 240 × 325 mm). Hand-painted books where the painting does not illustrate the poem. [Ashmolean](https://shop.ashmolean.org/products/a-picture-of-poetry-azzawi)
- Ibrahim El-Salahi, *Prison Notebook* (MoMA / Sharjah Art Foundation 2018). Facsimile of a notebook of ink drawings with Arabic prose and poetry; the English translation sits apart from the facsimile. [Artbook](https://www.artbook.com/9781633450554.html)
- Survey: Venetia Porter, *Artists Making Books: Poetry to Politics* (British Museum 2023). [The Art Newspaper](https://www.theartnewspaper.com/2023/11/07/paper-politics-and-poetry-why-artists-books-from-the-middle-east-north-africa-and-south-asia-deserve-a-closer-look)

International:
- Louise Bourgeois, *The Insomnia Drawings* (Scalo 2000, two volumes). Volume I shows all 220 sheets, both sides, at 95% of real size and nothing else; every word of text is in volume II. [Hauser & Wirth](https://shop.hauserwirth.com/products/insomnia-drawings/)
- William Kentridge, *Waiting for the Sibyl* (Walther König 2020). Drawings on found pages, fragments of text treated as images. [Books On Books](https://books-on-books.com/2021/07/23/books-on-books-collection-william-kentridge/)
- Anne Carson, *Nox* (New Directions 2010). One continuous accordion in a box, a facsimile of a handmade notebook.
- Dayanita Singh, *Museum Bhavan* (Steidl 2017). A box of nine small accordion books that open into an exhibition; each box in a different cloth. [Steidl](https://steidl.de/Books/Museum-Bhavan-1423374648.html)
- Sophie Calle, *Take Care of Yourself* (Actes Sud 2007). Smaller booklets bound inside the main book. [Artbook](https://artbook.com/9782742768936.html)
- Raymond Pettibon, *Homo Americanus* (David Zwirner Books 2016). A zine bound in on rough, yellowed stock: the paper changes mid-book. [David Zwirner Books](https://davidzwirnerbooks.com/product/raymond-pettibon-homo-americanus)
- Roni Horn, *Another Water* (Steidl 2011). 47 double-page images with numbered footnotes. [Steidl](https://steidl.de/Books/Another-Water-0314323539.html)
- Christopher Wool, *Black Book* (1989, 58.4 × 40.6 cm). One word-painting per full sheet: text as poster. Edition of 350, signed. [MoMA](https://www.moma.org/collection/works/10397)
- Henri Michaux, *Mouvements* (Gallimard 1951). 64 ink signs come before, interrupt and close a single poem. [Cerise Press](https://www.cerisepress.com/02/06/on-michauxs-movements)

Not found: specs for Twombly facsimiles, Kayfa ta trim size, anything usable on Hassan Sharif's books.

**Principles**
- Johanna Drucker: an artist's book "integrates the formal means of its realization and production with its thematic or aesthetic issues". The form has to mean something (here: the thread, the pen, the blue). [Monoskop PDF](https://www.monoskop.org/images/9/9c/Drucker_Johanna_The_Century_of_Artists_Books_1995.pdf)
- Ulises Carrión: "A book is a sequence of spaces." [MIT Press Reader](https://thereader.mitpress.mit.edu/the-new-art-of-making-books-on-bookworks)
- Irma Boom starts every book with a tiny handmade model to check structure and the spread of text and images. Make a paper dummy before any print file. [Designers & Books](https://www.designersandbooks.com/blog/book-builder-conversation-irma-boom)
- Jörg Colberg's first rule: "Why does this book have to be made?"
- Keep faces, hands and key lines out of the gutter. An open-spine or Swiss binding lies flat, which is what lets a drawing cross the spread: this supports the exposed-spine choice.
- Two scripts in one book, the known ways: facing pages (Koraïchi; Library of Arabic Literature), two front covers meeting in the middle (*Journal Safar*: "neither dominates", [magCulture](https://magculture.com/safar-journal-4/)), separate editions (Kayfa ta), facsimile plus translation apart (El-Salahi). A warning from the literature: Latin usually ends up dominant and Arabic secondary. Book 1 uses facing pages with Arabic larger and in black; keep it that way.

**Ideas to put to Ahmad** *(inference: mine, he has seen none of them)*
1. A change of paper for the two prose openers, or for the back matter, so the poems and drawings own the main stock.
2. Small drawn signs lifted from his own drawings at stanza breaks, in place of the typeset separator, after Adnan and Michaux.
3. Sketchbook drawings reproduced at real size where the page allows, after Bourgeois.
4. For the limited edition: a folded accordion insert of one long drawing sequence, or the edition housed in a box.
5. A cheap zine made from one chapter, as the entry price on a fair table (see pricing below).

**Fairs**

PaperBack (Diriyah Biennale Foundation, JAX): billed as for "artists, collectives, independent publishers and booksellers". 2024 had 14 exhibitors (Brownbook, Cairo Art Book Fair, Set Margins, Kaph among them). 2025: "30 publishers selected after extensive research by the Biennale team" (Rawdah Print, Bin Atiah Studio, Misk among them). 2026: 23 organisations from 19 countries (Art Jameel, Khunfus, Manfalah Vintage among them). 2026 venue given as Studio B6, JAX; entry free with booking in 2025. Channels: [biennale.org.sa/ar/fairs/paperback](https://biennale.org.sa/ar/fairs/paperback), Instagram @paperback_sa.

Ways in *(inference)*: write to the Foundation months ahead, presenting Haddad Studio as a publishing studio with several titles rather than one artist with one book; or place the books on a participant's table. Possible hosts: Khunfus (Saudi, founded 2025), The Book Department (bookshop in JAX, opened Nov 2026; reported that under 5% of its stock is Arabic and those titles sold out in two days, [Arab News](https://www.arabnews.pk/saudi-arabia/in-diriyah-a-bookshop-looks-to-fill-a-gap-in-arabic-language-art-publishing-3006454)), Kaph Books (opening in JAX).

Other fairs:

| Fair | When | How to get in |
|---|---|---|
| Misk Art Week Art Book Fair, Riyadh | 5–10 Dec 2026 | Open call ran 9 Jul–31 Aug 2026, listed as free, open to zine makers, artists, designers, illustrators. [Misk](https://miskartinstitute.org/en/exhibitions/art-book-fair-2026) |
| Focal Point, Sharjah Art Foundation | December, yearly | Invitation or open call; the 2026 call was for UAE-based makers. [SAF](https://www.sharjahart.org/en/press/details/focal-point-returns-this-december) |
| Cairo Art Book Fair | 16–19 Dec 2026 | Applications closed 30 Jul; table about 80 × 150 cm. |
| Riyadh International Book Fair | 10–19 Dec 2026 (one source) | Has a "Saudi Authors Corner" for self-published books. [Saudi Gazette](https://saudigazette.com.sa/article/664561/saudi-arabia/riyadh-international-book-fair-2026-set-for-december-10-19) |
| Fall for Print, Beirut Art Center | first edition Sept 2025 | Not checked. |

**Pricing and run sizes**
- Fair tables elsewhere: zines $1–15, artists' books around $40, photobooks around $70. [Printed Matter table listing](https://www.printedmatter.org/catalog/tables/979)
- Printed Matter takes books on consignment at 50/50 under $100. [Printed Matter](https://www.printedmatter.org/submit)
- Runs: a few hundred copies for a first book; offset often starts around 750; a special edition can share the trade interior's print run. [Kickstarter guide](https://updates.kickstarter.com/planning-your-photobook-or-art-book/)
- Top of the regional market: Dongola's *The Book of Mud*, edition of 65, signed and numbered, $4,200–5,000; their *Cities Under Quarantine*, 750 copies at $95. [Dongola](https://dongola.com/?p=1324)
- A ladder to propose *(inference)*: zine or chapbook → trade edition of 300–500 → 30–65 signed copies, each with an original ballpoint drawing on the pen page. Numbers are his to set.
