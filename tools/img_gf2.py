"""Redraw the English text of the Geneforge 2 pictures in Japanese (BIZ UDPGothic, SIL OFL).
usage: python -I tools/img_gf2.py     (reads ../_backup_original/Data, writes img_out/)"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)) + '/../'
SRC, OUT, FONT = H + '../_backup_original/Data/', H + 'img_out/', H + 'work/fonts/BIZUDPGothic-Bold.ttf'
INK, NAVY = (1, 37, 60), (0, 5, 81)
W = (255, 255, 255)

def font(s): return ImageFont.truetype(FONT, s)

def mask_text(size, x, y, w, h, text, px, align='l'):
    """one line, vertically centred in (x,y,w,h); the size goes down until it fits the width"""
    while px > 8 and font(px).getlength(text) > w: px -= 1
    f = font(px); m = Image.new('L', size, 0)
    tw = f.getlength(text); x += {'l': 0, 'c': (w - tw) / 2, 'r': w - tw}[align]
    a, d = f.getmetrics()
    ImageDraw.Draw(m).text((round(x), round(y + (h - a - d) / 2)), text, font=f, fill=255)
    return m, px

def grad(size, y0, y1, stops):
    g = np.zeros((size[1], size[0], 3), np.uint8); n = len(stops) - 1
    for y in range(size[1]):
        t = min(.9999, max(0, (y - y0) / max(1, y1 - y0))) * n; i = int(t)
        g[y] = [stops[i][k] + (stops[i + 1][k] - stops[i][k]) * (t - i) for k in range(3)]
    return Image.fromarray(g)

def to_pal(rgb, pimg):
    pal = np.array((pimg.getpalette() + [0] * 768)[:768], np.int32).reshape(-1, 3)
    used = np.unique(np.array(pimg)); cand = pal[used]
    a = np.array(rgb.convert('RGB'), np.int32).reshape(-1, 3)
    c, inv = np.unique(a, axis=0, return_inverse=True)
    idx = used[((c[:, None] - cand[None]) ** 2).sum(2).argmin(1)]
    # pure white is the transparent colour: only pure white may map to it
    nw = [i for i, u in enumerate(used) if tuple(pal[u]) != W]
    idx2 = used[nw][((c[:, None] - cand[nw][None]) ** 2).sum(2).argmin(1)]
    iswhite = (c == 255).all(1); idx = np.where(iswhite, idx, idx2)
    o = Image.fromarray(idx[inv.reshape(-1)].reshape(rgb.size[1], rgb.size[0]).astype(np.uint8), 'P')
    o.putpalette(pimg.getpalette()); return o

def load(n):
    p = Image.open(f'{SRC}G{n}.BMP'); return p, p.convert('RGB')

def save(n, im, pimg):
    out = to_pal(im, pimg) if pimg.mode == 'P' else im.convert(pimg.mode)  # 'L': gray pictures must stay 8 bit
    assert out.size == pimg.size and out.mode == pimg.mode
    out.save(f'{OUT}G{n}.BMP')

def paste(im, colour, m):
    im.paste(colour if isinstance(colour, Image.Image) else Image.new('RGB', im.size, colour), (0, 0), m)

# ---- help panels: white boxes to clear, then lines (x, y, w, h, text, px[, align])
P = {}
def panel(n, clear, lines, ink=INK): P[n] = (clear, lines, ink)
T = 20   # heading size
S = 13   # body size
panel(190, [(2,0,165,27),(2,28,154,78),(163,62,292,112)], [
  (5,2,160,24,'アイテムを拾う',T),(5,29,149,16,'アイテムを拾うには……',S),(5,45,149,16,'1. 拾うボタンを押す',S),
  (18,61,136,16,'（またはGキー）。',S),(165,64,127,16,'2. 拾う画面で、',S),(165,80,127,16,'ほしいアイテムを',S),(165,96,127,16,'クリックする。',S)])
panel(191, [(2,0,184,27),(2,28,143,78),(341,29,469,80),(2,141,105,174),(364,141,469,174)], [
  (4,2,180,24,'装備する',T),(4,29,139,16,'アイテムを装備するには……',S),(4,45,139,16,'1. クリックして',S),(4,61,139,16,'持ち上げる。',S),
  (342,30,126,16,'2. キャラクターの上へ',S),(342,46,126,16,'動かし、もう一度',S),(342,62,126,16,'クリックする。',S),
  (4,142,100,16,'装備中の',S),(4,158,100,15,'アイテムはここ',S),(365,142,103,16,'背負い袋の',S),(365,158,103,15,'中身はここ',S)])
panel(192, [(2,0,150,28),(158,4,300,26),(2,28,195,46),(230,58,318,92),(8,116,62,133),(54,133,103,150),(91,116,149,133),(137,133,192,150)], [
  (6,3,150,24,'呪文を唱える',T),(162,7,140,18,'呪文を唱えるには……',S),(8,29,184,16,'1. 呪文のボタンを押す。',S),
  (232,60,86,16,'2. 唱える呪文',S),(232,76,86,16,'を選ぶ。',S),
  (8,117,54,16,'戦闘',S,'c'),(56,133,46,16,'精神',S,'c'),(92,117,56,16,'祝福',S,'c'),(138,133,52,16,'治癒',S,'c')])
panel(193, [(4,2,162,28),(4,28,134,60),(134,28,152,44),(4,60,203,92),(4,92,216,140),(4,140,235,176)], [
  (7,3,155,24,'創造体を作る',T),(7,29,127,16,'創造体を作るには……',S),(7,45,127,16,'1. このボタンを押す。',S),
  (7,61,196,16,'2. 創造体の種類を選ぶ。',S),(7,77,196,16,'（最初は1種類だけ。）',S),
  (7,93,208,16,'3. 必要なら能力を伸ばす。',S),(7,109,208,16,'（技能名をクリックすると',S),(7,125,208,16,'説明が出る。）',S),
  (7,141,227,16,'4. チェックボタンを押す。（やめる',S),(7,157,227,16,'ときはXボタン。）',S)])
panel(196, [(2,2,195,29),(2,29,190,62),(222,10,434,44)], [
  (7,4,185,24,'隊の一覧',T),(7,29,183,16,'キャラクターをクリック（または',S),(7,45,183,16,'1～8キー）して選ぶ。',S),
  (224,12,208,16,'枠で囲むと、一度に何人もの',S),(224,28,208,16,'キャラクターを選べる。',S)])
panel(197, [(2,2,140,29),(2,29,143,64),(156,50,292,100)], [
  (7,4,130,24,'日誌',T),(7,30,135,16,'このボタンを押すと',S),(7,46,135,16,'日誌が開く。',S),
  (158,52,132,16,'クエスト、メモ、',S),(158,68,132,16,'特別なアイテムを',S),(158,84,132,16,'すべて見られる。',S)])
panel(210, [(2,2,195,29),(2,29,162,62),(2,62,112,78),(151,62,260,112),(2,125,142,143)], [
  (7,4,185,24,'ゲームのセーブ',T),(7,29,150,16,'セーブするには……',S),(7,45,150,16,'1. ディスクのボタン',S),(7,61,104,16,'（かEsc）を押す。',S),
  (153,64,106,16,'3. 名前を入れ、',S),(153,80,106,16,'チェックボタン',S),(153,96,106,16,'を押す。',S),(7,126,135,16,'2. セーブを選ぶ。',S)])
panel(211, [(2,2,234,28),(2,28,174,46),(2,46,111,63),(2,63,103,78),(96,136,245,152),(96,152,197,170)], [
  (4,3,228,24,'新しいエリアに入る',T),(4,29,168,16,'別のエリアへ移るには……',S),(4,45,107,16,'1. 色の濃い',S),(4,61,98,16,'地面に入る。',S),
  (97,136,148,16,'2. 移動先をクリックする。',S),(97,152,100,16,'3. 「移動」を押す。',S)])
panel(212, [(2,2,236,28),(2,28,170,62),(2,62,184,78),(2,78,102,94),(2,147,172,166)], [
  (4,3,230,24,'新しいゲームを始める',T),(4,29,164,16,'手早く始めるには……',S),
  (4,62,178,16,'1. 好みでキャラクターの',S),(4,78,160,16,'タイプをクリックする。',S),(4,148,167,16,'2. チェックボタンを押す。',S)])
panel(213, [(2,2,234,27),(2,27,172,42),(2,42,222,57),(174,88,294,120),(174,120,267,136),(174,136,272,170)], [
  (4,3,228,23,'技能を伸ばす',T),(4,27,168,16,'キャラクターを鍛えるには……',S),(4,42,216,16,'1. 「能力を伸ばす」を押す。',S),
  (176,89,118,16,'2. 「+」を押して',S),(176,105,118,16,'伸ばす。',S),(176,121,91,16,'3. チェックで',S),(176,137,91,16,'変更を',S),(176,153,91,16,'確定する。',S)])
panel(214, [(2,2,172,29),(2,93,130,110),(2,110,126,126),(2,126,98,143),(172,143,424,162)], [
  (6,3,166,24,'アイテムを置く',T),(5,94,122,16,'アイテムを置くには……',S),(5,110,121,16,'1. クリックして',S),(5,126,93,16,'持ち上げる。',S),
  (176,145,246,16,'2. 地形の上をクリックして置く。',S)])
panel(216, [(2,2,172,26),(2,26,222,58),(38,127,132,142),(186,122,414,141),(2,144,424,161)], [
  (8,3,165,23,'攻撃のしかた',T),(8,26,212,16,'1. ふだん使う攻撃を選ぶ',S),(8,42,212,16,'（武器か呪文）。',S),
  (40,127,58,15,'武器',S,'c'),(100,127,32,15,'呪文',S,'c'),(190,123,222,16,'2. 敵をクリックして攻撃する。',S),
  (10,144,410,16,'注意: 攻撃呪文を一度唱えるまで、攻撃用の呪文は表示されない。',12)])
panel(217, [(2,0,220,22),(2,98,186,114),(2,114,310,163),(310,130,424,163)], [
  (4,0,216,22,'クイック呪文ボタン',T),(5,98,180,16,'呪文を登録するには:',S),(22,114,288,16,'1. 4つのクイック呪文ボタンのどれかを押す。',S),
  (22,130,390,16,'2. 覚えている呪文の一覧が出る。',S),(36,146,380,16,'その中から1つ選ぶ。',S)])
panel(194, [(2,2,94,17),(2,17,92,29),(2,29,87,41),(2,41,135,53),(95,51,130,54),(2,53,146,64),(2,64,145,86),(2,86,62,92),(2,92,58,104)], [
  (3,2,92,15,'創造体を作る',13),(3,17,88,12,'作るには……',11),(3,29,84,12,'1. このボタンを押す。',11),
  (3,41,132,12,'2. 種類を選ぶ。（最初は',11),(3,53,132,12,'1種類だけ。）',11),(3,65,142,12,'3. 必要なら能力を伸ばす。',11),
  (3,77,142,12,'（名前をクリックで説明）',11),(3,93,55,12,'4. 決定する。',11)])
panel(215, [(2,2,172,30),(64,30,172,82)], [
  (7,4,165,24,'戦闘を終える',T),(66,33,104,16,'平和のボタンを',S),(66,49,104,16,'押すと、戦闘を',S),(66,65,104,16,'終えられる。',S)])
c166 = ((16,68,['呪い','祝福','減速','加速','毒']),(84,135,['気絶','魅了','酸','恐怖','守護']),
        (151,222,['精神防護','魅力','エッセンスの盾','エッセンスの鎧','防護']),(239,309,['耐性','増強','厚い皮膚','幻惑']))
panel(166, [(88,2,206,22)] + [(a,24,b,96) for a,b,_ in c166], [(60,3,180,19,'魔法の効果',15,'c')] +
  [(a+1,24+14*i,b-a-1,14,t,12) for a,b,l in c166 for i,t in enumerate(l)], NAVY)
panel(167, [(180,12,316,118)], [(182,14+17*i,133,17,t,14) for i,t in enumerate(
  ['A - 地形画面','B - メッセージ欄','C - ボタン','D - 隊の一覧','E - 持ち物欄','F - 自動マップ'])])
panel(168, [(37,6,102,30),(37,30,102,63),(140,2,193,30),(140,33,193,62),(230,6,310,28),(230,33,310,62)], [
  (38,7,64,16,'拾う',12),(38,31,64,15,'日誌・特別な',11),(38,45,64,15,'品・クエスト',11),(141,7,52,16,'攻撃する',12),
  (141,31,52,15,'近接',12),(141,45,52,15,'攻撃',12),(231,7,78,16,'創造体を作る',12),(231,31,78,15,'クイック呪文',11),(231,45,78,15,'（未設定）',11)])
panel(169, [(2,0,157,17),(24,85,118,102)], [(3,1,154,16,'ふだんの攻撃ボタン:',13),(26,86,54,15,'武器',12,'c'),(82,86,34,15,'呪文',12,'c')])
panel(188, [(42,2,109,27),(42,28,109,48),(42,50,109,75),(151,4,221,24),(151,28,221,48)], [
  (43,3,66,13,'セーブ／',11),(43,15,66,13,'ロード／終了',11),(43,30,66,15,'操作説明',12),(43,55,66,15,'隊形を変える',12),
  (152,5,68,16,'戦闘終了',12),(152,30,68,16,'戦闘開始',12)])

def panels():
    for n, (clear, lines, ink) in P.items():
        pimg, im = load(n); d = ImageDraw.Draw(im)
        for b in clear: d.rectangle((b[0], b[1], b[2] - 1, b[3] - 1), fill=W)
        if n == 212:          # the pointer lines run through the last letters: remove the ink only
            d.rectangle((182, 71, 213, 78), fill=W)
            a = np.array(im); r = a[62:79, 180:212]; r[r.astype(int).sum(2) < 330] = W; im = Image.fromarray(a)
        for l in lines:
            m, px = mask_text(im.size, l[0], l[1], l[2], l[3], l[4], l[5], *(l[6:]))
            if px < l[5] - 1: print('small', n, px, l[4])
            paste(im, ink, m)
        save(n, im, pimg)

# ---- headings: blue gradient letters on white
HEAD = {150:'創造体を作る',151:'キャラクターの作成',152:'能力値',153:'特殊能力',155:'ゲームのセーブ',156:'ゲームのロード',
        159:'記録',160:'ジーンフォージ2 操作説明',161:'読み込み中……',164:'製品登録'}
def headings():
    for n, t in HEAD.items():
        pimg, im = load(n); w, h = im.size; im = Image.new('RGB', im.size, W)
        m, _ = mask_text(im.size, 3, 0, w - 6, h, t, 44 if n == 161 else 26)
        b = m.getbbox(); paste(im, grad(im.size, b[1], b[3], [(12,140,190), (4,54,118)]), m)
        save(n, im, pimg)

def glossy(im, x, y, w, h, t, px, align='c'):
    m, _ = mask_text(im.size, x, y, w, h, t, px, align)
    e = m.filter(ImageFilter.MaxFilter(3)); b = m.getbbox()
    paste(im, (0, 64, 128), e.point(lambda v: 255 if v > 90 else 0))
    paste(im, grad(im.size, b[1], b[3], [(166,202,240), (96,192,208), (64,128,192)]), m)

def menu():
    pimg, im = load(158); ImageDraw.Draw(im).rectangle((16, 18, 331, 358), fill=W)
    for yc, t in ((44,'新しいゲーム'),(86,'ゲームのロード'),(212,'操作説明'),(254,'設定'),(296,'クレジット'),(338,'終了')):
        glossy(im, 20, yc - 18, 308, 36, t, 28)
    save(158, im, pimg)
    pimg, im = load(133); a = np.array(im)
    bgr = cv2.cvtColor(a, cv2.COLOR_RGB2BGR).astype(np.uint8); ms = np.zeros(a.shape[:2], np.uint8)
    for x0, x1, dr in ((46, 76, 60), (84, 114, 14)):       # orange letters
        s = a[1:18, x0:x1].astype(int); ms[1:18, x0:x1] = ((s[:, :, 0] - s[:, :, 2]) > dr) * 255
    ms = cv2.dilate(ms, np.ones((3, 3), np.uint8)); ms[:, :44] = 0; ms[19:] = 0
    im = Image.fromarray(cv2.cvtColor(cv2.inpaint(bgr, ms, 3, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB))
    for x, c in ((42, (245,147,12)), (80, (216,184,135))):
        m, _ = mask_text(im.size, x, 0, 38, 18, '購入', 13, 'c'); paste(im, c, m)
    ImageDraw.Draw(im).rectangle((0, 204, 95, 229), fill=W)
    glossy(im, 2, 204, 92, 26, '移動', 23, 'l')
    save(133, im, pimg)
    pimg, im = load(163); d = ImageDraw.Draw(im); bg = (6, 1, 28)
    d.rectangle((30, 16, 258, 104), fill=bg)
    m, _ = mask_text(im.size, 30, 18, 228, 58, '一時停止', 46, 'c'); paste(im, (120,108,186), m)
    m, _ = mask_text(im.size, 30, 80, 228, 22, '画面をクリックで再開', 15, 'c'); paste(im, (120,108,186), m)
    save(163, im, pimg)

def maps():
    for n in (145, 146):
        pimg, im = load(n); box = (510, 0, 800, 34)
        if n == 145: im.paste(im.crop((510, 36, 800, 70)).transpose(Image.FLIP_TOP_BOTTOM), box[:2])
        else: ImageDraw.Draw(im).rectangle((510, 0, 799, 34), fill=(0, 0, 33))
        ms = Image.new('L', im.size, 0)
        for y, t in ((2, '赤いエリア: 未制圧　　緑のエリア: 制圧済み'), (17, '行き先のエリアを選び、「移動」を押してください。')):
            m, _ = mask_text(im.size, 516, y, 278, 15, t, 13); ms.paste(255, (0, 0), m)
        glow = ms.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
        paste(im, (228, 227, 234), glow); paste(im, (8, 6, 53), ms); save(n, im, pimg)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); panels(); headings(); menu(); maps()
