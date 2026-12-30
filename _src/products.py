"""Product catalogue: categories, products and the menus built from them.

Edit this file to add, move or rename a product. build.py uses it for the header product menu,
the category tiles on the home page and the whole products page, in all four languages.

- Text tuples are (en, zh-Hant, ja, vi), the same order as i18n.py.
- Photos of catalogue products are img/p/<product id>-<colour id>-<n>.jpg, numbered from 1.
- `row` products reuse an <h3>/<p> row and an alt row that already live in i18n.py.
"""
import json, os, struct
from html import escape, unescape

IDX = {'en': 0, 'zh': 1, 'ja': 2, 'vi': 3}

UI = {
 'all': ('All products', '全部產品', 'すべての製品', 'Tất cả sản phẩm'),
 'menu': ('Menu', '選單', 'メニュー', 'Trình đơn'),
 'pick': ('Product category', '產品類別', '製品カテゴリー', 'Nhóm sản phẩm'),
 'search': ('Search products', '搜尋產品', '製品を検索', 'Tìm sản phẩm'),
 'search_ph': ('e.g. drawer, walnut, desk', '例如：抽屜、胡桃木、升降桌', '例：引き出し、ウォールナット、デスク', 'ví dụ: ngăn kéo, óc chó, bàn'),
 'none': ('No product matches this search. Try another word, or send us your drawing and we will quote it.',
          '找不到符合的產品。請換個關鍵字，或把圖面寄給我們報價。',
          '該当する製品がありません。別の言葉で検索するか、図面をお送りください。お見積もりします。',
          'Không tìm thấy sản phẩm phù hợp. Hãy thử từ khác hoặc gửi bản vẽ để chúng tôi báo giá.'),
 'count': ('{n} products', '{n} 項產品', '{n}件の製品', '{n} sản phẩm'),
 'details': ('View photos', '查看圖片', '写真を見る', 'Xem ảnh'),
 'quote': ('Request a quote', '索取報價', '見積もり依頼', 'Yêu cầu báo giá'),
 'colours': ('Colours', '顏色', 'カラー', 'Màu sắc'),
 'close': ('Close', '關閉', '閉じる', 'Đóng'),
 'photo': ('Photo', '圖片', '写真', 'Ảnh'),
 'render': ('product rendering', '產品示意圖', '製品イメージ', 'ảnh minh họa sản phẩm'),
 'img_note': ('The console, office credenza and sliding-door cabinet photos show products made in our factory. All other furniture images are product renderings.',
              '矮櫃與餐邊櫃、辦公邊櫃及推拉門櫃為本廠實拍照片，其餘家具圖片為產品示意圖。',
              'コンソール、オフィス用サイドキャビネット、引き戸キャビネットは当社工場で製造した製品の写真です。その他の家具の画像は製品イメージです。',
              'Ảnh tủ console, tủ văn phòng và tủ cửa lùa là ảnh chụp sản phẩm do nhà máy chúng tôi sản xuất. Các hình đồ nội thất khác là ảnh minh họa sản phẩm.'),
 'home': ('Home', '首頁', 'ホーム', 'Trang chủ'),
 'locale': ('en_US', 'zh_TW', 'ja_JP', 'vi_VN'),
 'locale_alt': ('<meta property="og:locale:alternate" content="zh_TW"><meta property="og:locale:alternate" content="ja_JP"><meta property="og:locale:alternate" content="vi_VN">', '<meta property="og:locale:alternate" content="en_US"><meta property="og:locale:alternate" content="ja_JP"><meta property="og:locale:alternate" content="vi_VN">', '<meta property="og:locale:alternate" content="en_US"><meta property="og:locale:alternate" content="zh_TW"><meta property="og:locale:alternate" content="vi_VN">', '<meta property="og:locale:alternate" content="en_US"><meta property="og:locale:alternate" content="zh_TW"><meta property="og:locale:alternate" content="ja_JP">'),
 'products': ('Products', '產品', '製品', 'Sản phẩm'),
 'prefill': ('I am interested in: ', '我想詢問的產品：', 'お問い合わせの製品：', 'Tôi quan tâm đến sản phẩm: '),
 'title': ('Office Cabinets, Desks &amp; Storage Furniture | Huan Mao International, Vietnam',
           '產品目錄：文件高櫃、邊櫃、升降桌與收納家具｜環貿國際（越南）',
           '製品一覧：書庫・サイドキャビネット・昇降デスク・収納家具｜環貿国際（ベトナム）',
           'Sản phẩm: tủ hồ sơ, tủ cạnh, bàn nâng hạ và nội thất lưu trữ | Huan Mao International, Việt Nam'),
 'desc': ('Browse filing cabinets, side cabinets, credenzas, sliding-door cabinets, electric standing desks, whiteboard desks and classroom storage from Huan Mao International, an OEM/ODM furniture manufacturer in Hai Phong, Vietnam.',
          '瀏覽環貿國際的文件高櫃、邊櫃、辦公邊櫃、推拉門櫃、電動升降桌、白板桌與教室收納家具。環貿國際是位於越南海防的 OEM/ODM 家具製造商。',
          '環貿国際の書庫、サイドキャビネット、引き戸キャビネット、電動昇降デスク、ホワイトボードデスク、教室用収納をご覧いただけます。ベトナム・ハイフォンのOEM/ODM家具メーカーです。',
          'Xem tủ hồ sơ, tủ cạnh, tủ văn phòng, tủ cửa lùa, bàn nâng hạ điện, bàn bảng trắng và tủ kệ lớp học của Huan Mao International, nhà sản xuất nội thất OEM/ODM tại Hải Phòng, Việt Nam.'),
 'h1': ('Find office and classroom furniture made in Vietnam, by category', '依類別尋找越南製造的辦公與教室家具', 'ベトナム製のオフィス・教室用家具をカテゴリーから探す', 'Tìm nội thất văn phòng và lớp học sản xuất tại Việt Nam theo nhóm'),
 'lede': ('Choose a category or search by name, colour or feature. We are an OEM/ODM factory, so we also build to your own drawings.',
          '選擇產品類別，或用名稱、顏色、功能搜尋。我們是 OEM/ODM 工廠，也可以依您的圖面生產。',
          'カテゴリーを選ぶか、名称・色・機能で検索してください。OEM/ODM工場として、お客様の図面どおりの製作も承ります。',
          'Chọn nhóm sản phẩm hoặc tìm theo tên, màu hay tính năng. Là nhà máy OEM/ODM, chúng tôi cũng sản xuất theo bản vẽ của bạn.'),
 'home_lede': ('Choose a category to see the products.', '選擇類別，查看產品與照片。', 'カテゴリーを選んで、製品と写真をご覧ください。', 'Chọn nhóm để xem sản phẩm và hình ảnh.'),
 'view_all': ('View all products', '查看全部產品', 'すべての製品を見る', 'Xem tất cả sản phẩm'),
}

COLOURS = {
 'white-charcoal': (('White / charcoal', '純白＋炭黑', 'ホワイト／チャコール', 'Trắng / than chì'), '#f1f1f0', '#2b2c2e'),
 'walnut-charcoal': (('Walnut / charcoal', '胡桃木色＋炭黑', 'ウォールナット／チャコール', 'Óc chó / than chì'), '#8a5a38', '#2b2c2e'),
 'walnut-white': (('Walnut / white', '胡桃木色＋純白', 'ウォールナット／ホワイト', 'Óc chó / trắng'), '#8a5a38', '#f1f1f0'),
 'natural-white': (('Natural wood tone / white', '原木色＋純白', 'ナチュラル木目／ホワイト', 'Vân gỗ tự nhiên / trắng'), '#d9b98a', '#f1f1f0'),
 'natural': (('Natural wood tone', '原木色', 'ナチュラル木目', 'Vân gỗ tự nhiên'), '#d9b98a', '#d9b98a'),
 'walnut': (('Walnut', '胡桃木色', 'ウォールナット', 'Óc chó'), '#6f4630', '#6f4630'),
 'eggshell': (('Eggshell', '灰白', 'エッグシェル', 'Trắng xám'), '#dde2df', '#dde2df'),
 'sage': (('Sage', '鼠尾草綠', 'セージグリーン', 'Xanh xô thơm'), '#7b917a', '#7b917a'),
 'charcoal': (('Charcoal', '炭黑', 'チャコール', 'Than chì'), '#2f3133', '#2f3133'),
}
TALL = ['walnut-white', 'walnut-charcoal', 'white-charcoal', 'natural-white']
FIVE = ['natural', 'walnut', 'eggshell', 'sage', 'charcoal']

CATS = [
 {'id': 'filing-cabinets', 'img': 'img/p/filing-cabinet-drawers-walnut-white-1.jpg',
  'name': ('Tall filing cabinets', '文件高櫃', '書庫・ハイキャビネット', 'Tủ hồ sơ cao'),
  'desc': ('Tall office cabinets that combine closed storage with open display shelves.', '結合門片收納與開放展示層架的辦公高櫃。', '扉付き収納とオープン棚を組み合わせたオフィス用ハイキャビネット。', 'Tủ văn phòng cao, kết hợp ngăn kín với kệ trưng bày mở.')},
 {'id': 'side-cabinets', 'img': 'img/p/side-cabinet-low-sage-1.jpg',
  'name': ('Side cabinets &amp; side tables', '邊櫃與邊几', 'サイドキャビネット・サイドテーブル', 'Tủ cạnh &amp; bàn phụ'),
  'desc': ('Compact cabinets and tables for beside a desk, sofa or bed.', '適合放在書桌、沙發或床邊的小型櫃與邊几。', 'デスク、ソファ、ベッドの横に置ける小型キャビネットとテーブル。', 'Tủ và bàn nhỏ gọn đặt cạnh bàn làm việc, sofa hoặc giường.')},
 {'id': 'credenzas', 'img': 'img/credenza.jpg',
  'name': ('Credenzas &amp; sliding-door cabinets', '辦公矮櫃與推拉門櫃', 'ローキャビネット・引き戸収納', 'Tủ thấp &amp; tủ cửa lùa'),
  'desc': ('Low storage with doors, drawers or sliding fronts for offices and meeting rooms.', '附門片、抽屜或推拉門的低矮收納，適合辦公室與會議室。', '扉、引き出し、引き戸を備えた、オフィスや会議室向けの低い収納。', 'Tủ thấp có cánh, ngăn kéo hoặc cửa lùa cho văn phòng và phòng họp.')},
 {'id': 'standing-desks', 'img': 'img/standing-desk.jpg',
  'name': ('Electric standing desks', '電動升降桌', '電動昇降デスク', 'Bàn nâng hạ điện'),
  'desc': ('Dual-motor height-adjustable desks with MDF tops.', '雙馬達升降桌，搭配 MDF 桌板。', 'MDF天板のデュアルモーター昇降デスク。', 'Bàn nâng hạ hai động cơ, mặt bàn MDF.')},
 {'id': 'training-desks', 'img': 'img/collaborative-desk.jpg',
  'name': ('Whiteboard &amp; training desks', '白板桌與培訓桌', 'ホワイトボードデスク・研修用デスク', 'Bàn bảng trắng &amp; bàn đào tạo'),
  'desc': ('Mobile, tilting and modular desks for classrooms and team rooms.', '可移動、可傾斜、可拼接的桌子，適合教室與討論空間。', '教室やチームスペース向けの、移動・チルト・連結ができるデスク。', 'Bàn di động, nghiêng và ghép module cho lớp học và phòng làm việc nhóm.')},
 {'id': 'classroom-storage', 'img': 'img/panel-board-loader.jpg',
  'name': ('Classroom storage &amp; custom parts', '教室收納與訂製板件', '教室用収納・特注部材', 'Tủ kệ lớp học &amp; chi tiết đặt làm'),
  'desc': ('Cubby units, carts, lockers and book displays, built to your drawings.', '置物格櫃、收納推車、衣帽櫃與書架，依您的圖面生產。', '小分け棚、ワゴン、ロッカー、ブックディスプレイを図面どおりに製作。', 'Kệ ô, xe đẩy, tủ để đồ và kệ sách, sản xuất theo bản vẽ của bạn.')},
]

PRODUCTS = [
 {'id': 'filing-cabinet-double-door', 'cat': 'filing-cabinets', 'colours': TALL, 'n': 3,
  'name': ('Double-door filing cabinet with open shelves', '雙門開架文件高櫃', '両開き扉＋オープン棚の書庫', 'Tủ hồ sơ hai cánh có kệ mở'),
  'desc': ('Two full-height doors beside open shelves of different sizes, with a small two-door compartment and long recessed handles.', '左側為雙門通高櫃，右側為大小不一的開放層架，中段附雙門小櫃，搭配長形內嵌把手。', '左に全高の両開き扉、右に大小のオープン棚と小型の両開き収納。長い埋め込み型ハンドル付き。', 'Hai cánh cao suốt bên trái, kệ mở nhiều kích cỡ bên phải, thêm một ngăn nhỏ hai cánh và tay nắm âm dài.')},
 {'id': 'filing-cabinet-drawers', 'cat': 'filing-cabinets', 'colours': TALL, 'n': 2,
  'name': ('Filing cabinet with three drawers', '三抽文件高櫃', '3段引き出し付き書庫', 'Tủ hồ sơ ba ngăn kéo'),
  'desc': ('One full-height door and open shelves above three wide drawers and a double-door cupboard. Clean fronts without handles.', '一扇通高門搭配上方開放層架，下方為三個寬抽屜與雙門櫃，門面無把手，線條俐落。', '全高の片開き扉と上部オープン棚、下部に幅広の引き出し3段と両開き収納。ハンドルのないすっきりした前面です。', 'Một cánh cao suốt, kệ mở phía trên, phía dưới là ba ngăn kéo rộng và tủ hai cánh. Mặt tủ phẳng, không tay nắm.')},
 {'id': 'filing-cabinet-mid-doors', 'cat': 'filing-cabinets', 'colours': TALL, 'n': 2,
  'name': ('Filing cabinet with centre cupboards', '中櫃式文件高櫃', '中段扉付き書庫', 'Tủ hồ sơ có ngăn cánh ở giữa'),
  'desc': ('One full-height door and four cupboard doors at mid height, with open shelves above and below. Round knobs.', '一扇通高門，中段為四扇門片櫃，上下皆為開放層架，搭配圓形把手。', '全高の片開き扉と中段の4枚扉収納、その上下にオープン棚。丸型のつまみ付き。', 'Một cánh cao suốt, bốn cánh tủ ở giữa, kệ mở phía trên và phía dưới. Tay nắm tròn.')},
 {'id': 'filing-cabinet-base-doors', 'cat': 'filing-cabinets', 'colours': TALL, 'n': 3,
  'name': ('Filing cabinet with base cupboards', '下櫃式文件高櫃', '下段扉付き書庫', 'Tủ hồ sơ có ngăn cánh phía dưới'),
  'desc': ('One full-height door, open shelves above and four cupboard doors below. Bevelled door edges replace handles, and the cabinet stands on feet.', '一扇通高門，上方開放層架，下方四扇門片櫃。門片斜邊設計取代把手，底部附櫃腳。', '全高の片開き扉、上部オープン棚、下部4枚扉収納。扉の面取りエッジで開けるハンドルレス仕様、脚付きです。', 'Một cánh cao suốt, kệ mở phía trên và bốn cánh tủ phía dưới. Cạnh cánh vát thay cho tay nắm, tủ có chân.')},
 {'id': 'side-cabinet-low', 'cat': 'side-cabinets', 'colours': FIVE, 'n': 6,
  'name': ('Low side cabinet with two drawers', '雙抽開架邊櫃', '2段引き出し付きサイドキャビネット', 'Tủ cạnh thấp hai ngăn kéo'),
  'desc': ('Two drawers with bevelled fronts beside two open compartments. A raised back panel with rounded corners keeps items on the top.', '左側兩個斜切面抽屜，右側兩格開放收納；加高圓角背板可防止桌面物品掉落。', '面取り前板の引き出し2段とオープン収納2段。角を丸めた立ち上がり背板が天板の物の落下を防ぎます。', 'Hai ngăn kéo mặt vát bên cạnh hai ngăn mở. Tấm lưng cao bo góc giữ đồ trên mặt tủ không bị rơi.')},
 {'id': 'side-cabinet-narrow', 'cat': 'side-cabinets', 'colours': FIVE, 'n': 3,
  'name': ('Narrow side cabinet with display shelves', '窄型層架邊櫃', 'スリムサイドキャビネット（飾り棚付き）', 'Tủ cạnh hẹp có kệ trưng bày'),
  'desc': ('Two drawers below and rounded open shelves above, in a slim shape for corners and small rooms.', '下方兩個抽屜，上方圓角開放層架，櫃身窄，適合角落與小空間。', '下段に引き出し2段、上段に角丸のオープン棚。スリムなので、コーナーや小さな部屋に収まります。', 'Hai ngăn kéo phía dưới, kệ mở bo góc phía trên, dáng hẹp, hợp với góc phòng và không gian nhỏ.')},
 {'id': 'side-table', 'cat': 'side-cabinets', 'row': 'Side tables', 'img': 'img/side-table.jpg', 'wh': (1164, 780), 'alt': 'Walnut-woodgrain triangle side table'},
 {'id': 'console', 'cat': 'credenzas', 'row': 'Consoles &amp; sideboards', 'img': 'img/console.jpg', 'wh': (1200, 1200), 'alt': 'Oak woodgrain console cabinet'},
 {'id': 'office-credenza', 'cat': 'credenzas', 'row': 'Office credenzas', 'img': 'img/credenza.jpg', 'wh': (1600, 1200), 'alt': 'Office credenza with drawer'},
 {'id': 'sliding-door-cabinet', 'cat': 'credenzas', 'row': 'Sliding-door cabinets', 'img': 'img/sliding-cabinet.jpg', 'wh': (1600, 1200), 'alt': 'Low cabinet with a sliding door'},
 {'id': 'modular-sliding-door-cabinet', 'cat': 'credenzas', 'row': 'Modular sliding-door cabinets', 'img': 'img/sliding-door-cabinets.jpg', 'wh': (1340, 880), 'alt': 'Three ash-woodgrain'},
 {'id': 'custom-credenza', 'cat': 'credenzas', 'row': 'Custom credenzas &amp; bench storage', 'img': 'img/custom-credenzas.jpg', 'wh': (785, 588), 'alt': 'Light-oak credenza'},
 {'id': 'standing-desk', 'cat': 'standing-desks', 'row': 'Electric standing desks', 'img': 'img/standing-desk.jpg', 'wh': (1480, 992), 'alt': 'Electric standing desk with'},
 {'id': 'standing-desk-drawer', 'cat': 'standing-desks', 'row': 'Standing desk with drawer', 'img': 'img/standing-desk-drawer.jpg', 'wh': (1492, 942), 'alt': 'Walnut-woodgrain standing desk'},
 {'id': 'tilting-whiteboard-desk', 'cat': 'training-desks', 'row': 'Tilting whiteboard desks', 'img': 'img/tilting-whiteboard-desk.jpg', 'wh': (1492, 980), 'alt': 'White whiteboard-top desk'},
 {'id': 'collaborative-desk', 'cat': 'training-desks', 'row': 'Mobile collaborative &amp; training desks', 'img': 'img/collaborative-desk.jpg', 'wh': (1492, 1052), 'alt': 'Sage-green capsule-shaped'},
 {'id': 'modular-whiteboard-desk', 'cat': 'training-desks', 'row': 'Modular whiteboard desks', 'img': 'img/modular-whiteboard-desks.jpg', 'wh': (1492, 992), 'alt': 'Four white curved whiteboard desks'},
]


def jpeg_size(src):
    """(width, height) from the JPEG frame header, so the build needs no image library."""
    b = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), src), 'rb').read()
    i = 2
    while i < len(b):
        marker, size = b[i + 1], struct.unpack('>H', b[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack('>HH', b[i + 5:i + 9])
            return w, h
        i += 2 + size
    raise SystemExit('products.py: cannot read the size of ' + src)


class Catalogue:
    """Renders the catalogue in one language. `rows` is the i18n table; rows it reads are added to `used`."""

    def __init__(self, lang, rows, used):
        self.lang, self.i, self.rows, self.used = lang, IDX[lang], rows, used
        self.items = [self._item(p) for p in PRODUCTS]

    def ui(self, key):
        return UI[key][self.i]

    def _row(self, start):
        for r in self.rows:
            if r[0].startswith(start):
                self.used.add(r[0])
                return r[self.i]
        raise SystemExit('products.py: no i18n row starts with ' + start)

    def _item(self, p):
        d = {'id': p['id'], 'cat': p['cat'], 'colours': []}
        if 'row' in p:
            h3, desc = self._row(f'<h3>{p["row"]}</h3><p>')[4:-4].split('</h3><p>')
            d.update(name=h3, desc=desc, img=p['img'], wh=p['wh'], alt=self._row('alt="' + p['alt'])[5:-1])
            return d
        d.update(name=p['name'][self.i], desc=p['desc'][self.i])
        for c in p['colours']:
            label, a, b = COLOURS[c]
            photos = []
            for n in range(1, p['n'] + 1):
                src = f'img/p/{p["id"]}-{c}-{n}.jpg'
                photos.append((src, jpeg_size(src)))
            d['colours'].append({'name': label[self.i], 'a': a, 'b': b, 'photos': photos})
        d.update(img=d['colours'][0]['photos'][0][0], wh=d['colours'][0]['photos'][0][1])
        d['alt'] = self.alt(d, d['colours'][0]['name'])
        return d

    def alt(self, d, colour):
        return f'{d["name"]} – {colour} ({self.ui("render")})'

    def in_cat(self, cid):
        return [d for d in self.items if d['cat'] == cid]

    # ---- menus ----
    def nav_links(self, base):
        return (f'<li><a href="{base}#all">{self.ui("all")}</a></li>'
                + ''.join(f'<li><a href="{base}#{c["id"]}">{c["name"][self.i]}</a></li>' for c in CATS))

    def tiles(self, base):
        out = []
        for c in CATS:
            pic = f'<img src="{c["img"]}" width="1200" height="900" loading="lazy" decoding="async" alt="">'
            out.append(f'<a class="tile" href="{base}#{c["id"]}">{pic}<span class="tile-t"><b>{c["name"][self.i]}</b><span>{c["desc"][self.i]}</span></span></a>')
        return '\n        '.join(out)

    # ---- products page ----
    def side(self):
        out = [f'<li><a href="#all" data-cat="all" aria-current="true"><span>{self.ui("all")}</span><i>{len(self.items)}</i></a></li>']
        for c in CATS:
            items = self.in_cat(c['id'])
            subs = ''.join(f'<li><a href="#{d["id"]}">{d["name"]}</a></li>' for d in items)
            out.append(f'<li><a href="#{c["id"]}" data-cat="{c["id"]}"><span>{c["name"][self.i]}</span>'
                       + (f'<i>{len(items)}</i></a><ul>{subs}</ul></li>' if items else '</a></li>'))
        return '\n          '.join(out)

    def options(self):
        return f'<option value="all">{self.ui("all")}</option>' + ''.join(f'<option value="{c["id"]}">{c["name"][self.i]}</option>' for c in CATS)

    def card(self, d, home):
        cat = next(c for c in CATS if c['id'] == d['cat'])
        en = next(p for p in PRODUCTS if p['id'] == d['id'])
        words = ' '.join([d['name'], d['desc'], cat['name'][self.i], cat['name'][0], en.get('name', (en.get('row'),))[0],
                          *(c['name'] for c in d['colours'])]).replace('&amp;', '&').lower()
        img = f'<img src="{d["img"]}" width="{d["wh"][0]}" height="{d["wh"][1]}" loading="lazy" decoding="async" alt="{d["alt"]}">'
        quote = f'<a class="btn ghost sm" href="{home}?product={d["id"]}#contact">{self.ui("quote")}</a>'
        img = f'<button type="button" class="zoom" aria-label="{self.ui("details")}: {d["name"]}">{img}</button>'
        act = f'<button type="button" class="btn sm more">{self.ui("details")}</button>'
        extra = ''
        if d['colours']:
            sw = ''.join(f'<button type="button" class="swatch" style="--a:{c["a"]};--b:{c["b"]}" data-c="{i}" aria-label="{c["name"]}" aria-pressed="{"true" if i == 0 else "false"}"></button>' for i, c in enumerate(d['colours']))
            extra = (f'<div class="sws" role="group" aria-label="{self.ui("colours")}">{sw}</div>')
        return (f'<article class="pcard" id="{d["id"]}" data-q="{escape(words)}">{img}<div class="pbody"><h3>{d["name"]}</h3><p>{d["desc"]}</p>'
                f'{extra}<div class="pact">{act}{quote}</div></div></article>')

    def sections(self, home):
        out = []
        for c in CATS:
            cards = ''.join('\n            ' + self.card(d, home) for d in self.in_cat(c['id']))
            if not cards:
                also = self._row('<b>We also make</b>').split('<span>')[1].replace('</span>', '')
                chips = ''.join(f'<li>{x}</li>' for x in also.split(' · '))
                words = escape((also + ' ' + c['name'][self.i] + ' ' + c['name'][0]).replace('&amp;', '&').lower())
                alt = self._row('alt="Stacked particleboard sheets')
                pic = f'<img src="{c["img"]}" width="1600" height="900" loading="lazy" decoding="async" {alt}>'
                cards = (f'\n            <div class="pcard custom" data-q="{words}">{pic}<div class="pbody"><ul class="chips">{chips}</ul>'
                         f'<div class="pact"><a class="btn sm" href="{home}#contact">{self._row("Ask about your product")}</a></div></div></div>')
            out.append(f'<section class="pcat" id="{c["id"]}"><h2>{c["name"][self.i]}</h2><p class="lede">{c["desc"][self.i]}</p>\n          <div class="pgrid">{cards}\n          </div></section>')
        return '\n        '.join(out)

    def data(self, prefix):
        """Photos per colour for the photo viewer, as JSON."""
        out = {d['id']: [{'n': c['name'], 'alt': self.alt(d, c['name']).replace('&amp;', '&'), 'p': [[prefix + s, w, h] for s, (w, h) in c['photos']]} for c in d['colours']]
               for d in self.items if d['colours']}
        # products with a single photo open in the same viewer, without colour buttons
        out.update({d['id']: [{'n': '', 'alt': unescape(d['alt']), 'p': [[prefix + d['img'], *d['wh']]]}] for d in self.items if not d['colours']})
        return json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

    def names(self):
        return json.dumps({d['id']: d['name'].replace('&amp;', '&') for d in self.items}, ensure_ascii=False, separators=(',', ':'))

    def jsonld(self, url, home_url):
        un = lambda s: s.replace('&amp;', '&')
        hl = 'zh-Hant' if self.lang == 'zh' else self.lang
        graph = [
            {'@type': 'CollectionPage', '@id': url, 'url': url, 'name': un(self.ui('title')), 'description': self.ui('desc'), 'inLanguage': hl,
             'publisher': {'@id': 'https://huanmao.co/#organization'},
             'isPartOf': {'@type': 'WebSite', '@id': 'https://huanmao.co/#website', 'name': 'Huan Mao International', 'url': 'https://huanmao.co/'},
             'about': {'@id': 'https://huanmao.co/#organization'},
             'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(self.items), 'itemListElement': [
                 {'@type': 'ListItem', 'position': n, 'name': un(d['name']), 'url': f'{url}#{d["id"]}', 'image': 'https://huanmao.co/' + d['img']}
                 for n, d in enumerate(self.items, 1)]}},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': self.ui('home'), 'item': home_url},
                {'@type': 'ListItem', 'position': 2, 'name': self.ui('products'), 'item': url}]}]
        return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1).replace('</', '<\\/')
