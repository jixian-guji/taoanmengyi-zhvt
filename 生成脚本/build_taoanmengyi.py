# -*- coding: utf-8 -*-
r"""《陶庵夢憶》竖排雕版 1 册 + 独立总目 生成器（2026-12-26）。

定稿版式（与《夢溪筆談》《劇談錄》《北夢瑣言》等同套）：
  · 每段只写一行 \hspace*{2em}…\\，折列全交 class；末段 \par 收尾。
  · 宫墙红 #9A2E2E 版框 + class 原生 title 框钤印 + 书口 18pt/16pt \hfil 居中。
  · 封面标题 2.0 倍（54.4pt，4 字书名入框）；卷题/条目标题独占列。
  · 底本：D:/git/core-books/笔记/陶庵夢憶.txt
    （UTF-8，繁体，夢憶序 + 陶庵夢憶序 + 卷一~卷八 127 则 + 陶庵夢憶補 4 则 + 伍跋 + 校記 12 条）。
  · 底本已是繁体，不做 s2t 转换（避免误改「天台」等）；仅清洗标点与字体缺字。
  · 清洗：行内 [n] 校记编号剥除、PUA→□、OCR 噪声→□、字体缺字→□；
    现代标点 → 圆圈句读（保留《》【】○◇），「」→□（同系列既定口径）。
  · 目录：序 2 + 卷 8 + 条目 131 + 補 + 跋 + 校記，正文 PDF 回查实际首见页。
"""
import collections
import pathlib
import re
import shutil
import subprocess

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parent
OUT = ROOT / "源码"
DIST = ROOT / "成品"
SRC = pathlib.Path("D:/git/core-books/笔记/陶庵夢憶.txt")
SEAL = ROOT / "模板" / "yshs.png"
MAIN_FONT_PATH = "C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/"
XIELATEX = "xelatex"

CN = "一二三四五六七八九十"
BOX = "□"
KEEP_SYMBOLS = set("，。、：；？！《》【】○◇·□（）“”‘’")
HEADINGS = {"夢憶序", "陶庵夢憶序", "陶庵夢憶補", "伍跋"}
SENT_PUNCT = "。？！；"
TITLE_MAX_HAN = 16

PREAMBLE = r"""\documentclass{zhvt-classic}
\usepackage{xcolor}
\usepackage{graphicx}
\definecolor{gongqianghong}{HTML}{9A2E2E}
\ExplSyntaxOn
\color_set:nnn { gongqianghong } { HTML } { 9A2E2E }
\ExplSyntaxOff
\zhvtset{
  grid color       = gongqianghong,
  main font        = GenRyuMin2TW-SB,
  main font path   = @MAIN_FONTPATH@,
  jiazhu font      = GenRyuMin2TW-M,
  jiazhu font path = @MAIN_FONTPATH@,
  shukou page number chars = 5,
  shukou title chars = 4,
}

\title{陶庵夢憶}[@DISPLAY@][2.0]
\author{明·張岱　撰}
\maker{闲叟漫记·重製}

\ExplSyntaxOn
\AtBeginDocument{
  \dim_set:Nn \l__zhvt_shukou_chapter_title_start_dim
    { \l__zhvt_shukou_title_height_dim + \l__zhvt_font_size_dim * 2 }
  \dim_set:Nn \l__zhvt_shukou_page_number_start_dim
    { \l__zhvt_shukou_chapter_title_start_dim + \l__zhvt_shukou_chapter_title_height_dim }
}
\NewDocumentCommand { \smartclear } { } {
  \int_compare:nNnTF { \value{thisframe} } = { 2 }
    { \newpage\newpage }
    { \clearpage }
}
\ExplSyntaxOff

\ExplSyntaxOn
% 卷/条目标题命令：#1=书口短题，#2=卷端完整题；目录单列（与《夢溪筆談》同定义）
\NewDocumentCommand { \juan } { mm } {
  \smartclear
  \tl_set:Nn \l__zhvt_chapter_title_tl { #1 }
  \tl_set:Nn \l_tmpa_tl { #2 }
  \tl_set:Nx \l_tmpb_tl { \zhnum { page } }
  \tl_put_left:Nn \l_tmpb_tl { \hspace { 1em } }
  \tl_put_left:Nn \l_tmpb_tl { #2 }
  \tl_put_left:Nn \l_tmpb_tl { \par \hspace { 2em } \fontsize{27.2pt}{14.4mm}\selectfont }
  \addtocontents { toc } { \l_tmpb_tl }
  \skip_horizontal:n { \l__zhvt_font_size_dim * 4 }
  \l_tmpa_tl
  \par
  \thispagestyle { empty }
}
\ExplSyntaxOff

\begin{document}
\xeCJKDeclareCharClass{CJK}{"25A1,"25CB,"25C7,"25CE}

\ExplSyntaxOn
\cs_set_protected:Npn \__zhvt_set_shukou_content: {
  \setstaticcontents * { title } {
    \vbox_to_ht:nn { \l__zhvt_baseline_skip_dim } {
      \vskip 14.2pt
      \hbox_to_wd:nn { \l__zhvt_shukou_title_height_dim } {
        \hfil
        \rotatebox [ origin = c ] { 90 } {
          \includegraphics [ width = 7mm , height = 33.8mm ] { yshs.png }
        }
        \hfil
      }
    }
  }
  \setdynamiccontents * { chapter }
  { \color{gongqianghong} \vbox { \vskip 8.2pt \hbox to \l__zhvt_shukou_chapter_title_height_dim
      { \hfil \fontsize{18pt}{18pt}\selectfont \l__zhvt_title_str \quad \l__zhvt_chapter_title_tl \hfil } } }
  \setdynamiccontents * { page~number }
  { \color{gongqianghong} \vbox { \vskip 9.2pt \hbox to \l__zhvt_shukou_page_number_height_dim
      { \hfil \fontsize{16pt}{16pt}\selectfont \zhnum { page } \hfil } } }
}
\__zhvt_set_shukou_content:
\ExplSyntaxOff

\maketitle
\tableofcontents
"""


TOC_PREAMBLE_EXTRA = r"""
\RenewDocumentCommand \tableofcontents { } {
  \clearpage
  目錄
  \input{mulu.toc}
  \clearpage
}
"""


def head(display):
    return (PREAMBLE.replace("@MAIN_FONTPATH@", MAIN_FONT_PATH)
                    .replace("@DISPLAY@", display))


def int2cn(n):
    d = "零一二三四五六七八九"
    s = ""
    if n >= 100:
        a, n = divmod(n, 100)
        s += (d[a] if a > 1 else "") + "百"
        if n == 0:
            return s
        if n < 10:
            s += "零"
    if n >= 10:
        a, n = divmod(n, 10)
        s += (d[a] if a > 1 else "") + "十"
    if n:
        s += d[n]
    return s


def cn2int(s):
    s = s.replace("零", "").replace("〇", "")
    d = {c: i for i, c in enumerate(CN, 1)}
    total = 0
    if "百" in s:
        a, b = s.split("百", 1)
        total += (d.get(a, 1) if a else 1) * 100
        s = b
    if "十" in s:
        a, b = s.split("十", 1)
        total += (d.get(a, 1) if a else 1) * 10
        s = b
    if s:
        total += d.get(s, 0)
    return total


def is_pua(c):
    return "\ue000" <= c <= "\uf8ff"


def is_han(c):
    return "\u4e00" <= c <= "\u9fff" or 0x3400 <= ord(c) <= 0x4DBF or ord(c) > 0x20000


def load_cmap():
    from fontTools.ttLib import TTFont
    return TTFont(str(pathlib.Path(MAIN_FONT_PATH) / "GenRyuMin2TW-SB.otf")).getBestCmap()


def clean_text(s, log):
    def ctx(tok):
        i = s.find(tok)
        if i < 0:
            return s[:80]
        a, b = max(0, i - 18), min(len(s), i + len(tok) + 22)
        return ("…" if a else "") + s[a:b] + ("…" if b < len(s) else "")

    s = re.sub(r"\[\d+\]", "", s)  # 行内校记编号

    rest = [c for c in s if is_pua(c)]
    if rest:
        for c in set(rest):
            log[("PUA→□", "U+%04X %s" % (ord(c), ctx(c)))] += rest.count(c)
        s = "".join(BOX if is_pua(c) else c for c in s)

    while "々" in s:
        s2 = re.sub(r"(.)々", lambda m: m.group(1) * 2, s)
        if s2 == s:
            s = s.replace("々", BOX)
            break
        s = s2

    bad = [c for c in s if not is_han(c) and c not in KEEP_SYMBOLS and not c.isspace()]
    if bad:
        for c in set(bad):
            log[("OCR噪声→□", "%s %s" % (c, ctx(c)))] += bad.count(c)
        s = "".join(BOX if (not is_han(c) and c not in KEEP_SYMBOLS and not c.isspace()) else c
                    for c in s)
    return s.strip()


def check_glyphs(s, log, cmap):
    miss = sorted({c for c in s if is_han(c) and ord(c) not in cmap})
    if miss:
        for c in miss:
            i = s.find(c)
            ctx = ("…" if i > 25 else "") + s[max(0, i - 25):min(len(s), i + 65)]
            log[("字体缺字形→□", "%s U+%04X %s" % (c, ord(c), ctx))] += s.count(c)
        for c in miss:
            s = s.replace(c, BOX)
    return s


def to_judu(s):
    for ch in "“”‘’（）()…—":
        s = s.replace(ch, "")
    s = s.replace("：", "。").replace("！", "。").replace("？", "。")
    s = s.replace("；", "、").replace("，", "、")
    s = s.replace(":", "。").replace("!", "。").replace("?", "。")
    s = s.replace(",", "、").replace(".", "。")
    s = s.replace("‧", "·")
    return s


def han_count(s):
    return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")


def is_title_line(t):
    if t in HEADINGS or re.match(r"^卷[一二三四五六七八九十]+$", t):
        return True
    if t.startswith("選自《"):  # 序文出处小注，作正文段处理
        return False
    if any(p in t for p in SENT_PUNCT):
        return False
    return han_count(t) <= TITLE_MAX_HAN


def parse():
    lines = open(SRC, encoding="utf-8").read().splitlines()
    cmap = load_cmap()
    log = collections.Counter()

    start = next(i for i, l in enumerate(lines) if l.strip() == "夢憶序" and i > 20)
    end = next(i for i, l in enumerate(lines) if re.match(r"^\[1\]", l.strip()))
    footnotes = [l.strip() for l in lines[end:] if l.strip()]

    items = []
    for raw in lines[start:end]:
        t = raw.strip().replace("\ufeff", "")
        if not t:
            continue
        t = re.sub(r"\[\d+\]", "", t).strip()
        if not t:
            continue

        if is_title_line(t):
            title = check_glyphs(to_judu(clean_text(t, log)), log, cmap)
            # 书口短题取前 4 字（不足则原样）
            items.append(("juan", title[:4], title))
            continue

        c = to_judu(clean_text(t, log))
        c = check_glyphs(c, log, cmap)
        if c:
            items.append(("para", "", c))

    # 校记 12 条
    items.append(("juan", "校記", "校記"))
    for i, fn in enumerate(footnotes, 1):
        txt = re.sub(r"^\[\d+\]\s*", "", fn)
        txt = to_judu(clean_text(txt, log))
        txt = check_glyphs(txt, log, cmap)
        if txt:
            items.append(("para", "", "%s　%s" % (int2cn(i), txt)))

    return items, log


def body_lines(items):
    out = []
    nchar = npara = nentry = 0
    for kind, short, text in items:
        if kind == "juan":
            out.append("\\juan{%s}{%s}" % (short, text))
            nentry += 1
        else:
            out.append("\\hspace*{2em}%s" % text)
            npara += 1
            nchar += han_count(text)
    for i in range(len(out) - 1, -1, -1):
        if out[i].startswith("\\hspace*{2em}"):
            out[i] += "\\par"
            break
    return out, nentry, nchar, npara


def compile_tex(tex_path, jobname):
    cwd = str(tex_path.parent)
    log = ""
    for _ in range(2):
        r = subprocess.run([XIELATEX, "-cnf-line=pool_size=12000000",
                            "-interaction=nonstopmode", "-jobname", jobname,
                            "-output-directory", cwd, str(tex_path)],
                           capture_output=True, cwd=cwd)
        log = r.stdout.decode("utf-8", "ignore") + r.stderr.decode("utf-8", "ignore")
    pdf = pathlib.Path(cwd) / (jobname + ".pdf")
    pages = -1
    if pdf.exists():
        try:
            import pymupdf
            with pymupdf.open(str(pdf)) as d:
                pages = len(d)
        except Exception:
            pages = -1
    return pages, log


def pad_toc(toc_path, width=13, cell="\u3000"):
    lines = toc_path.read_text(encoding="utf-8").splitlines()
    out = []
    n = 0
    for line in lines:
        m = re.search(r"(selectfont )(.+?)(\s*\\hspace\s*\{1em\})", line)
        if not m:
            out.append(line)
            continue
        title = "".join(m.group(2).split())
        title_han = sum(1 for c in title if "\u4e00" <= c <= "\u9fff")
        k = max(0, width - title_han)
        if k:
            n += 1
            line = (line[:m.start(2)] + m.group(2)
                    + cell * k + m.group(3) + line[m.end(3):])
        out.append(line)
    toc_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return n


def fix_toc_pages(pdf_path, toc_path, skip_pages):
    import pymupdf
    with pymupdf.open(str(pdf_path)) as d:
        pages = ["".join(p.get_text().split()) for p in d]
        n = len(pages)
    lines = toc_path.read_text(encoding="utf-8").splitlines()
    fixed = 0
    for i, line in enumerate(lines):
        m = re.search(r"selectfont (.+?)\s*\\hspace\s*\{1em\}(\S+)", line)
        if not m:
            continue
        title = "".join(m.group(1).split())
        old = cn2int(m.group(2))
        hit = next((p + 1 for p in range(skip_pages, n)
                    if pages[p].startswith(title)), None)
        if hit and hit != old:
            lines[i] = line[:m.start(2)] + int2cn(hit) + line[m.end(2):]
            fixed += 1
    toc_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return fixed


def write_logs(log):
    lines = ["《陶庵夢憶》底本清洗汇总",
             "底本：D:/git/core-books/笔记/陶庵夢憶.txt",
             "口径：行内 [n] 校记编号剥除、PUA→□、OCR 噪声→□、字体缺字→□；"
             "底本原样繁体，不作 s2t；「」→□（同系列既定口径）。",
             "=" * 72, ""]
    by_kind = collections.defaultdict(list)
    for (kind, tok), n in log.most_common():
        by_kind[kind].append((tok, n))
    for kind, items_ in by_kind.items():
        lines.append("【%s】共 %d 类 / %d 处" % (kind, len(items_), sum(x[1] for x in items_)))
        for tok, n in items_[:60]:
            lines.append("   %-24s × %d" % (tok[:24], n))
        if len(items_) > 60:
            lines.append("   … 其余 %d 类" % (len(items_) - 60))
        lines.append("")
    (BASE / "清洗汇总.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    items, log = parse()
    write_logs(log)
    njuan = sum(1 for k, _, _ in items if k == "juan")
    nchar = sum(han_count(t) for k, _, t in items if k == "para")
    npara = sum(1 for k, _, _ in items if k == "para")
    print("卷/条目 %d | 段 %d | 汉字 %d | 清洗类别 %d" %
          (njuan, npara, nchar, len(log)), flush=True)
    shutil.copyfile(SEAL, OUT / "yshs.png")

    body, _, _, _ = body_lines(items)
    tex = head("陶庵夢憶") + "\n" + "\n".join(body) + "\n\\end{document}\n"
    tex_path = OUT / "陶庵夢憶.tex"
    tex_path.write_text(tex, encoding="utf-8")
    pages, lg = compile_tex(tex_path, "taoanmengyi")
    over = lg.count("Overfull")
    missing = lg.count("Missing character")
    err = len(re.findall(r"^!", lg, re.M))
    print("正文: %d 段 %d 汉字 → %d 页 (Overfull %d / Missing %d / Error %d)" %
          (npara, nchar, pages, over, missing, err), flush=True)

    import pymupdf
    pdf_path = OUT / "taoanmengyi.pdf"
    first_para = re.sub(r"[^一-鿿]", "", next(t for k, _, t in items if k == "para"))[:12]
    with pymupdf.open(str(pdf_path)) as d:
        skip = next((p.number for p in d
                     if first_para in "".join(p.get_text().split())), 0)

    toc_path = OUT / "taoanmengyi.toc"
    fixed = fix_toc_pages(pdf_path, toc_path, skip_pages=skip)
    print("目录回查：正文起始索引 %d，修正 %d 处" % (skip, fixed), flush=True)

    npad = pad_toc(toc_path)
    print("目录定长补齐：%d 条 → 13 字，页码纵对齐" % npad, flush=True)

    toc_text = toc_path.read_text(encoding="utf-8")
    (OUT / "mulu.toc").write_text(toc_text, encoding="utf-8")

    tex2 = (head("陶庵夢憶")
            .replace("\n\\tableofcontents\n", "\n" + TOC_PREAMBLE_EXTRA + "\n\\tableofcontents\n")
            + "\n" + "\n".join(body) + "\n\\end{document}\n")
    tex_path.write_text(tex2, encoding="utf-8")
    pages, lg = compile_tex(tex_path, "taoanmengyi")
    over = lg.count("Overfull")
    missing = lg.count("Missing character")
    err = len(re.findall(r"^!", lg, re.M))
    print("正文(重编): %d 页 (Overfull %d / Missing %d / Error %d)" %
          (pages, over, missing, err), flush=True)

    mulu = (head("陶庵夢憶　總目")
            .replace("\n\\tableofcontents\n", "\n" + TOC_PREAMBLE_EXTRA + "\n\\tableofcontents\n")
            + "\n\\end{document}\n")
    mp = OUT / "陶庵夢憶_總目.tex"
    mp.write_text(mulu, encoding="utf-8")
    p2, lg2 = compile_tex(mp, "taoanmengyi_mulu")
    print("總目: %d 条 → %d 页 (Overfull %d / Error %d)" %
          (len(toc_text.splitlines()), p2, lg2.count("Overfull"),
           len(re.findall(r"^!", lg2, re.M))), flush=True)

    DIST.mkdir(exist_ok=True)
    shutil.copyfile(pdf_path, DIST / "陶庵夢憶.pdf")
    shutil.copyfile(OUT / "taoanmengyi_mulu.pdf", DIST / "陶庵夢憶_總目.pdf")


if __name__ == "__main__":
    main()
