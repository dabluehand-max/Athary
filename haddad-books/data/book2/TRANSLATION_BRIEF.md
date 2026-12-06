# Translation brief (Arabic → English) for the artist's books

The English goes into a printed bilingual artist's book by a Saudi artist-researcher: Arabic on the
right-hand pages, English on the left. It is a first draft that the author will review, so it has to be
faithful first and readable second. The author writes in the first person, directly, as an artist doing
research; the English should sound like a person talking through what he found, not like a journal
abstract and not like marketing copy.

## Files

Input: a `.tsv` file, one unit per line: `id<TAB>type<TAB>Arabic text`.
Types: `h2` part title, `h3` sub-heading, `p` paragraph, `li` list item, `bq` testimony or quotation,
`cell` table cell, `fig` / `diagram` caption.

Output: a `.tsv` file with the same name under `data/book2/en/`, one line per unit:
`id<TAB>English text`. Same ids, same order, same number of lines. No tab and no line break inside a
translation. Write nothing else in the file.

## Rules

1. Translate everything. Add nothing, drop nothing, do not summarise, do not smooth over a claim, and
   write no translator's notes. If a sentence is hedged in Arabic, keep the hedge; if it is blunt, keep it blunt.
2. Keep `<b>…</b>` and `<i>…</i>` around the corresponding English words. Use no other markup.
3. Keep reference marks such as `[12]` exactly where they fall in the sentence. Keep Latin-script words
   that already appear in the Arabic (names, titles, terms in brackets) as they are, and do not repeat
   them: «الزي الوطني (National Dress)» becomes `National dress`, not `National dress (National Dress)`.
4. Western digits. British spelling (colour, centre, organise). Arabic «…» becomes “…”.
5. Units that are only a number, a date, a dimension or a dash are copied as they are.
6. Spoken testimonies and dialogue (often in Gulf or Hijazi dialect) become natural spoken English.
   Lines of verse are translated plainly, line for line, with ` / ` between lines when one unit holds several.
7. Names: the usual English spelling for known people and places (Marcel Mauss, Pierre Bourdieu,
   Jeddah, Riyadh, Najd, Hijaz, Asir); plain transliteration without diacritics for everything else.
8. Words to avoid in the English: delve, tapestry, testament, beacon, pivotal, invaluable, moreover,
   furthermore, additionally, "in today's world", "plays a vital role", "in conclusion". Do not build
   sentences on the pattern "not X but Y" unless the Arabic sentence itself is built that way.
9. Sentence rhythm follows the Arabic where English allows it. A long Arabic sentence chained with «و»
   may be split into two English sentences; nothing else is restructured.

## Glossary (use these forms every time)

| Arabic | English |
|---|---|
| العقال | the agal (lower case, no italics; plural agals) |
| الشماغ | the shemagh |
| الغترة | the ghutra |
| الثوب | the thobe |
| البشت | the bisht |
| الطاقية | the taqiyah (skullcap on first mention in a part: "the taqiyah, the skullcap worn under the shemagh") only if the Arabic explains it; otherwise just "the taqiyah" |
| العمامة | the turban |
| الغبانة | the ghabana |
| الطربوش | the tarboush |
| المقصّب | the muqassab |
| الشطفة | the shatfa |
| اللبس الرسمي / الزي الرسمي | formal dress |
| الزي الوطني | national dress |
| الزي التقليدي | traditional dress |
| الزي الموحد | uniform dress (or "the uniform" when it reads better) |
| الزي الشعبي | folk dress |
| الزي التراثي / الفولكلوري | heritage costume |
| اللباس اليومي | everyday wear |
| تقنيات الجسد | techniques of the body |
| الهابيتوس | habitus |
| الإدراك المُلبَّس | enclothed cognition |
| «بحث فنان» | “artist's research” |
| الهيبة | haybah on first mention with the gloss the Arabic gives, if any; otherwise "presence" |
| الوقار | dignity of bearing |
| الرجولة / المرجلة | manhood / marjalah |
| الذكورة | masculinity |
| الهالة | the halo |
| الفردية | individuality |
| الحجاز / نجد | Hijaz / Najd |
| الشعر النبطي | Nabati poetry |
| «يا ابن عمي» | “Ya Ibn Ammi” (title of the artwork; do not translate it) |
| «مشاهد العقال» | “Agal Scenes” |
| حداد استديو | Haddad Studio |
| شهادة. | Testimony. |
| الجزء الأول، الثاني… | Part One, Part Two… |
| ملحق 1 | Appendix 1 |

If a garment or field term is not in the table, transliterate it plainly, keep the Arabic's own
explanation, and list it in your final note.

## Before you finish

Run this check and fix the file until it prints `ok`:

```
python3 - <<'EOF'
import sys,re
src='data/book2/chunks/NAME.tsv'; out='data/book2/en/NAME.tsv'
S=[l.split('\t') for l in open(src).read().strip('\n').split('\n')]
O=[l.split('\t') for l in open(out).read().strip('\n').split('\n')]
assert len(S)==len(O),(len(S),len(O))
for s,o in zip(S,O):
    assert len(o)==2,o[:1]; assert s[0]==o[0],(s[0],o[0]); assert o[1].strip(),s[0]
    assert not re.search('[؀-ۿ]',o[1]),('arabic left in',s[0])
    assert o[1].count('<b>')==o[1].count('</b>'),s[0]
print('ok',len(O))
EOF
```

Work only on your own output file(s). Do not edit any other file, do not commit, do not open a pull request.
Your final message: at most ten lines, listing terms you were unsure about and any unit whose Arabic
looked broken or ambiguous (by id). No summary of the text.
