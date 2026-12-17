"""
★2の見本ページ（index.html）を自動で操作して、部品ごとに
  - 静止画（PNG）
  - 動き（連続スクショ → GIF）
を作るスクリプト（★2の40部品）。

使うもの：Python、Playwright（ブラウザを自動操作する道具）、ffmpeg（画像をGIFにする道具）
実行：python capture.py          … 全部作る
      python capture.py toast    … 名前に「toast」を含む部品だけ作る
"""
import base64
import shutil
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
PAGE = (HERE / "index.html").resolve().as_uri()      # 見本ページの場所
OUT = HERE / "output"                                # 出来上がりの保存先
FRAMES_TMP = HERE / "frames_tmp"                     # GIF用の連続スクショの一時置き場
PHONE = {"width": 390, "height": 844}                # スマホの画面サイズ
PC = {"width": 1024, "height": 640}                  # PC版の画面サイズ
CHROME = shutil.which("google-chrome")               # 使うブラウザ（なければPlaywright付属のもの）


# =========================================================
# 台本で使う小さな道具
# =========================================================
def label(page, text, selector, place="top"):
    """部品名の吹き出しを出す。place は top / bottom / left / right（吹き出しを置く側）"""
    page.evaluate("([t, s, p]) => showLabel(t, s, p)", [text, selector, place])

def hide(page):
    page.evaluate("hideLabel()")

def wait(page, ms):
    page.wait_for_timeout(ms)

def center(page, selector):
    b = page.locator(selector).first.bounding_box()
    return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2

def swipe(page, selector, dx, start_x=300):
    """指で横にスワイプする（マウスで再現）"""
    _, y = center(page, selector)
    page.mouse.move(start_x, y); page.mouse.down()
    page.mouse.move(start_x + dx, y, steps=14); page.mouse.up()

def long_press(page, selector, ms=900):
    """長押しする"""
    x, y = center(page, selector)
    page.mouse.move(x, y); page.mouse.down(); wait(page, ms); page.mouse.up()

def drag(page, selector, dy):
    """押したまま上下に動かす"""
    x, y = center(page, selector)
    page.mouse.move(x, y); page.mouse.down()
    page.mouse.move(x, y + dy, steps=20); wait(page, 200); page.mouse.up()

def to_step(page, n):
    """「記録を追加」を手順 n まで進める"""
    page.fill("#nameInput", "インクラインベンチプレス")
    page.click(".chip:nth-child(1)")
    page.evaluate("document.getElementById('suggest').classList.add('hidden')")
    if n >= 2: page.click("#next1")
    if n >= 3: page.click("#next2")


# =========================================================
# 部品ごとの台本
#   snap() の瞬間が静止画になる。GIFでは snap() を素通りして最後まで動かす
# =========================================================
# --- 1. ボタン・操作 ---
def fab(page, snap):
    label(page, "FAB（フローティングアクションボタン）", "#fab", "left"); wait(page, 600); snap()
    wait(page, 600); hide(page); page.click("#fab"); wait(page, 1200)

def segmented(page, snap):
    wait(page, 1800)
    label(page, "Segmented button", "#segmented", "bottom"); wait(page, 300); snap()
    for r in ["month", "year", "week"]:
        wait(page, 900); page.click(f"#segmented div[data-r='{r}']")
    wait(page, 900)

def toolbar(page, snap):
    wait(page, 1800)
    label(page, "Toolbar", "#toolbar", "top"); wait(page, 400); snap()
    wait(page, 1500)

def context_menu(page, snap):
    wait(page, 400)
    long_press(page, ".ex-row:nth-child(2) .main")
    label(page, "Context menu", "#ctx", "top"); wait(page, 300); snap()
    wait(page, 1300); hide(page); page.mouse.click(60, 780); wait(page, 600)

def swipe_action(page, snap):
    wait(page, 400)
    swipe(page, ".ex-row:nth-child(2)", -140); wait(page, 400)
    label(page, "Swipe Action", ".ex-row:nth-child(2) .del", "top"); snap()
    wait(page, 1200); hide(page); wait(page, 300)
    swipe(page, ".ex-row:nth-child(2)", 120, start_x=200); wait(page, 800)

def activity_view(page, snap):
    wait(page, 1800); page.click("#shareBtn"); wait(page, 450)
    label(page, "Activity view（共有シート）", "#shareSheet", "top"); snap()
    wait(page, 1600); hide(page); page.mouse.click(195, 150); wait(page, 600)

# --- 2. 画面移動 ---
def navigation_drawer(page, snap):
    wait(page, 400); page.click("#menuBtn"); wait(page, 450)
    label(page, "Navigation drawer", "#drawer", "right"); snap()
    wait(page, 1200); hide(page); page.click(".drawer .item[data-go='help']"); wait(page, 1000)

def sidebar(page, snap):
    label(page, "Sidebar", ".sidebar .item:last-child", "bottom"); wait(page, 600); snap()
    page.mouse.move(110, 180, steps=10); wait(page, 600); page.mouse.move(110, 250, steps=10); wait(page, 900)

def breadcrumb(page, snap):
    label(page, "Breadcrumb（パンくず）", "#breadcrumb", "bottom"); wait(page, 600); snap()
    hide(page); x, y = center(page, "#pagination div[data-p='2']")
    page.mouse.move(x, y, steps=15); page.mouse.click(x, y); wait(page, 300)
    label(page, "Breadcrumb（パンくず）", "#breadcrumb", "bottom"); wait(page, 1500)

def pagination(page, snap):
    label(page, "Pagination", "#pagination", "bottom"); wait(page, 600); snap()
    for p in ["2", "3", "1"]:
        x, y = center(page, f"#pagination div[data-p='{p}']")
        page.mouse.move(x, y, steps=12); page.mouse.click(x, y); wait(page, 800)
        label(page, "Pagination", "#pagination", "bottom")
    wait(page, 600)

def steps(page, snap):
    to_step(page, 1); wait(page, 300)
    label(page, "Steps", "#steps", "bottom"); wait(page, 500)
    page.click("#next1"); wait(page, 500); snap()
    wait(page, 600); page.click("#next2"); wait(page, 1200)

def page_control(page, snap):
    label(page, "Page control", "#pageControl", "top"); wait(page, 600); snap()
    for _ in range(2):
        wait(page, 600); page.click("#onbNext"); label(page, "Page control", "#pageControl", "top")
    wait(page, 900)

# --- 3. 入力・選択 ---
def stepper(page, snap):
    to_step(page, 2); wait(page, 300)
    label(page, "Stepper", "#wStepper", "top"); wait(page, 400)
    for _ in range(2): page.click("#wStepper button:last-child"); wait(page, 350)
    snap()
    for _ in range(2): page.click("#rStepper button:last-child"); wait(page, 350)
    wait(page, 800)

def slider(page, snap):
    to_step(page, 2); wait(page, 300)
    label(page, "Slider", "#sKnob", "top"); wait(page, 400)
    x, y = center(page, "#sKnob")
    page.mouse.move(x, y); page.mouse.down(); page.mouse.move(x + 70, y, steps=15)
    label(page, "Slider", "#sKnob", "top"); wait(page, 300); snap()
    page.mouse.move(x - 60, y, steps=15); label(page, "Slider", "#sKnob", "top")
    page.mouse.up(); wait(page, 900)

def chips(page, snap):
    label(page, "Chips（チップ）", "#chips", "bottom"); wait(page, 400)
    page.click(".chip:nth-child(1)"); wait(page, 400); page.click(".chip:nth-child(4)"); wait(page, 300); snap()
    wait(page, 300); page.click(".chip:nth-child(6)"); wait(page, 1000)

def date_picker(page, snap):
    wait(page, 400); page.click("#dateBox"); wait(page, 300)
    label(page, "Date picker", "#datePicker", "bottom"); snap()
    wait(page, 900); page.click("#datePicker .d[data-d='20']"); wait(page, 500); hide(page); wait(page, 900)

def autocomplete(page, snap):
    page.click("#nameInput")
    page.locator("#nameInput").press_sequentially("ベン", delay=300); wait(page, 300)
    label(page, "Autocomplete", "#suggest", "bottom"); snap()
    wait(page, 1000); hide(page); page.click("#suggest div:first-child"); wait(page, 900)

def upload(page, snap):
    to_step(page, 3); wait(page, 400)
    page.click("#uploadBtn"); wait(page, 600); page.click("#asLibrary"); wait(page, 500)
    label(page, "Upload", "#uploadList .thumb", "right"); wait(page, 200); snap()
    wait(page, 1600)

def form(page, snap):
    wait(page, 400); page.click("#next1"); wait(page, 200)
    label(page, "Form（入力チェック付き）", "#nameField .err", "right"); snap()
    wait(page, 1000); page.click("#nameInput")
    page.locator("#nameInput").press_sequentially("スクワット", delay=120)
    page.evaluate("document.getElementById('suggest').classList.add('hidden')"); wait(page, 400)
    page.click("#next1"); hide(page); wait(page, 1000)

# --- 4. 内容の見せ方 ---
def carousel(page, snap):
    label(page, "Carousel（カルーセル）", "#carousel", "bottom"); wait(page, 600); snap()
    for _ in range(3):
        x, y = center(page, "#carousel"); page.mouse.move(x, y); page.mouse.wheel(252, 0); wait(page, 900)
    wait(page, 400)

def grid(page, snap):
    label(page, "Collection / Grid", "#grid", "bottom"); wait(page, 600); snap()
    wait(page, 1500)

def accordion(page, snap):
    label(page, "Accordion", "#acc", "bottom"); wait(page, 400)
    page.click(".acc-item:nth-child(1) .acc-q"); wait(page, 500); label(page, "Accordion", "#acc", "bottom"); snap()
    wait(page, 700); page.click(".acc-item:nth-child(3) .acc-q"); wait(page, 400); label(page, "Accordion", "#acc", "bottom")
    wait(page, 900)

def avatar(page, snap):
    label(page, "Avatar", "#avatar", "bottom"); wait(page, 600); snap()
    wait(page, 600); hide(page); page.click("#menuBtn"); wait(page, 450)
    label(page, "Avatar", ".drawer .avatar", "right"); wait(page, 1300)

def chart(page, snap):
    wait(page, 1800); label(page, "Chart（グラフ）", "#chartArea", "bottom"); wait(page, 300); snap()
    wait(page, 700); page.click("#segmented div[data-r='month']"); label(page, "Chart（グラフ）", "#chartArea", "bottom")
    wait(page, 1000); page.click("#segmented div[data-r='year']"); label(page, "Chart（グラフ）", "#chartArea", "bottom"); wait(page, 1000)

def calendar(page, snap):
    label(page, "Calendar", "#calendar", "bottom"); wait(page, 600); snap()
    for d in ["14", "10", "17"]:
        wait(page, 700); page.click(f"#calendar .d[data-d='{d}']")
    wait(page, 800)

def empty(page, snap):
    label(page, "Empty（空の状態）", "#empty .big", "top"); wait(page, 600); snap()
    wait(page, 1500)

# --- 5. 重ねて出すもの ---
def action_sheet(page, snap):
    to_step(page, 3); wait(page, 400); page.click("#uploadBtn"); wait(page, 450)
    label(page, "Action sheet", "#actionSheet", "top"); snap()
    wait(page, 1300); hide(page); page.click("#asCancel"); wait(page, 700)

def bottom_sheet(page, snap):
    wait(page, 400); page.click(".ex-row:nth-child(1) .main"); wait(page, 450)
    label(page, "Bottom sheet", "#detailSheet", "top"); snap()
    wait(page, 1500); hide(page); page.mouse.click(195, 150); wait(page, 700)

def tooltip(page, snap):
    page.mouse.move(600, 300); wait(page, 400)
    x, y = center(page, "#tipExport"); page.mouse.move(x, y, steps=15); wait(page, 300)
    label(page, "Tooltip", "#tipExport .tooltip", "left"); snap()
    wait(page, 900); hide(page)
    x, y = center(page, "#tipPrint"); page.mouse.move(x, y, steps=8); wait(page, 300)
    label(page, "Tooltip", "#tipPrint .tooltip", "left"); wait(page, 1000)

# --- 6. お知らせ・状態の表示 ---
def snackbar(page, snap):
    wait(page, 300); swipe(page, ".ex-row:nth-child(2)", -140); wait(page, 400)
    page.click(".ex-row:nth-child(2) .del"); wait(page, 300)
    label(page, "Snackbar", "#snackbar", "top"); snap()
    wait(page, 2000)

def alert(page, snap):
    label(page, "Alert（帯型）", "#alert", "bottom"); wait(page, 600); snap()
    wait(page, 1000); hide(page); page.click("#alertClose"); wait(page, 1000)

def skeleton(page, snap):
    wait(page, 150); label(page, "Skeleton", "#chartArea", "bottom"); wait(page, 250); snap()
    wait(page, 1300); hide(page); wait(page, 900)

# --- 7. 操作の仕組み・画面パターン ---
def infinite_scroll(page, snap):
    wait(page, 400); x, y = center(page, "#histList")
    for _ in range(3): page.mouse.move(x, y); page.mouse.wheel(0, 300); wait(page, 250)
    wait(page, 150); label(page, "Infinite scroll", "#histLoading", "top"); snap()
    wait(page, 1200); hide(page)
    for _ in range(3): page.mouse.wheel(0, 300); wait(page, 250)
    wait(page, 1300)

def drag_and_drop(page, snap):
    wait(page, 400)
    x, y = center(page, ".ex-row:nth-child(1) .handle")
    page.mouse.move(x, y); page.mouse.down(); page.mouse.move(x, y + 70, steps=12)
    label(page, "Drag & drop（並び替え）", ".ex-row.dragging", "top"); wait(page, 200); snap()
    page.mouse.move(x, y + 130, steps=12); label(page, "Drag & drop（並び替え）", ".ex-row.dragging", "top"); wait(page, 300)
    page.mouse.up(); hide(page); wait(page, 1000)

def long_press_(page, snap):
    wait(page, 400)
    x, y = center(page, ".ex-row:nth-child(3) .main")
    label(page, "Long press（長押し）", ".ex-row:nth-child(3) .name", "right")
    page.mouse.move(x, y); page.mouse.down(); wait(page, 900)
    snap()
    page.mouse.up(); wait(page, 1200); hide(page); page.mouse.click(60, 780); wait(page, 600)

def hover(page, snap):
    page.mouse.move(700, 560); wait(page, 400)
    for n in [1, 2, 3]:
        x, y = center(page, f"#pcBody tr:nth-child({n})"); page.mouse.move(x, y, steps=10)
        label(page, "Hover", f"#pcBody tr:nth-child({n})", "right"); wait(page, 500)
        if n == 2: snap()
    wait(page, 600)

def undo(page, snap):
    wait(page, 300); swipe(page, ".ex-row:nth-child(1)", -140); wait(page, 400)
    page.click(".ex-row:nth-child(1) .del"); wait(page, 300)
    label(page, "Undo（元に戻す）", "#undoBtn", "top"); snap()
    wait(page, 900); hide(page); page.click("#undoBtn"); wait(page, 1300)

def onboarding(page, snap):
    label(page, "Onboarding", ".onb-slide:nth-child(1) .art", "top"); wait(page, 600); snap()
    hide(page)
    for _ in range(2):
        wait(page, 500); page.mouse.move(320, 400); page.mouse.down(); page.mouse.move(120, 400, steps=10); page.mouse.up()
    wait(page, 1000)

def splash(page, snap):
    label(page, "Splash screen", "#splash .logo", "top"); wait(page, 200); snap()
    wait(page, 1100); hide(page); wait(page, 1200)

# --- 8. OSの機能 ---
def widget(page, snap):
    label(page, "Widget（イメージ）", "#widget", "bottom"); wait(page, 600); snap()
    wait(page, 1500)


# 部品の一覧：（ファイル名, 最初に開く画面, 画面の大きさ, 台本）
SCENES = [
    ("01_fab", "home", PHONE, fab),
    ("02_segmented-button", "graph", PHONE, segmented),
    ("03_toolbar", "graph", PHONE, toolbar),
    ("04_context-menu", "home", PHONE, context_menu),
    ("05_swipe-action", "home", PHONE, swipe_action),
    ("06_activity-view", "graph", PHONE, activity_view),
    ("07_navigation-drawer", "home", PHONE, navigation_drawer),
    ("08_sidebar", "pc", PC, sidebar),
    ("09_breadcrumb", "pc", PC, breadcrumb),
    ("10_pagination", "pc", PC, pagination),
    ("11_steps", "add", PHONE, steps),
    ("12_page-control", "onboarding", PHONE, page_control),
    ("13_stepper", "add", PHONE, stepper),
    ("14_slider", "add", PHONE, slider),
    ("15_chips", "add", PHONE, chips),
    ("16_date-picker", "add", PHONE, date_picker),
    ("17_autocomplete", "add", PHONE, autocomplete),
    ("18_upload", "add", PHONE, upload),
    ("19_form", "add", PHONE, form),
    ("20_carousel", "home", PHONE, carousel),
    ("21_collection-grid", "photos", PHONE, grid),
    ("22_accordion", "help", PHONE, accordion),
    ("23_avatar", "home", PHONE, avatar),
    ("24_chart", "graph", PHONE, chart),
    ("25_calendar", "history", PHONE, calendar),
    ("26_empty", "fav", PHONE, empty),
    ("27_action-sheet", "add", PHONE, action_sheet),
    ("28_bottom-sheet", "home", PHONE, bottom_sheet),
    ("29_tooltip", "pc", PC, tooltip),
    ("30_snackbar", "home", PHONE, snackbar),
    ("31_alert", "home", PHONE, alert),
    ("32_skeleton", "graph", PHONE, skeleton),
    ("33_infinite-scroll", "history", PHONE, infinite_scroll),
    ("34_drag-and-drop", "home", PHONE, drag_and_drop),
    ("35_long-press", "home", PHONE, long_press_),
    ("36_hover", "pc", PC, hover),
    ("37_undo", "home", PHONE, undo),
    ("38_onboarding", "onboarding", PHONE, onboarding),
    ("39_splash-screen", "splash", PHONE, splash),
    ("40_widget", "homescreen", PHONE, widget),
]


# =========================================================
# 撮影と変換のしくみ（★1と同じ）
# =========================================================
class Snapped(Exception):
    """静止画を撮り終えたことを知らせる合図"""

def take_still(browser, name, screen, size, script):
    ctx = browser.new_context(viewport=size, device_scale_factor=2)
    page = ctx.new_page()
    page.goto(f"{PAGE}?screen={screen}")
    page.wait_for_timeout(200)

    def snap():
        page.wait_for_timeout(350)                    # 動きが落ち着くのを待つ
        page.screenshot(path=OUT / f"{name}.png")
        raise Snapped

    try:
        script(page, snap)
    except Snapped:
        pass
    ctx.close()

def take_gif(browser, name, screen, size, script):
    """画面を「高画質のスクショを連続で撮る」方式で記録して、GIFにする"""
    shutil.rmtree(FRAMES_TMP, ignore_errors=True)
    FRAMES_TMP.mkdir()
    ctx = browser.new_context(viewport=size, device_scale_factor=2)
    page = ctx.new_page()
    page.goto(f"{PAGE}?screen={screen}")
    page.wait_for_timeout(200)

    frames = []                                       # （撮った時刻, ファイル名）の一覧
    cdp = ctx.new_cdp_session(page)                   # Chromeに直接命令を出すための窓口

    def on_frame(params):
        path = FRAMES_TMP / f"{len(frames):05d}.jpg"
        path.write_bytes(base64.b64decode(params["data"]))
        frames.append((params["metadata"]["timestamp"], path))
        cdp.send("Page.screencastFrameAck", {"sessionId": params["sessionId"]})

    cdp.on("Page.screencastFrame", on_frame)
    cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 95,
                                      "maxWidth": size["width"] * 2, "maxHeight": size["height"] * 2})
    page.wait_for_timeout(200)
    script(page, lambda: None)
    page.wait_for_timeout(200)
    end = time.time()
    cdp.send("Page.stopScreencast")
    ctx.close()
    width = 390 if size is PHONE else 800             # GIFの幅（PC版は横長なので広めに）
    frames_to_gif(frames, end, OUT / f"{name}.gif", width)

def frames_to_gif(frames, end_time, dst: Path, width):
    """撮った画像を、撮った時刻どおりの長さで並べてGIFにする"""
    lst = FRAMES_TMP / "list.txt"
    with open(lst, "w", encoding="utf-8") as f:
        for i, (t, path) in enumerate(frames):
            nxt = frames[i + 1][0] if i + 1 < len(frames) else end_time
            f.write(f"file '{path.name}'\nduration {max(0.01, nxt - t):.3f}\n")
        f.write(f"file '{frames[-1][1].name}'\n")    # 最後の1枚は2回書くのがffmpegの決まり
    palette = FRAMES_TMP / "palette.png"
    filters = f"fps=15,scale={width}:-1:flags=lanczos"
    common = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst)]
    subprocess.run(common + ["-vf", f"{filters},palettegen=stats_mode=full", str(palette)], check=True)
    subprocess.run(common + ["-i", str(palette), "-lavfi", f"{filters}[x];[x][1:v]paletteuse=dither=none", str(dst)], check=True)


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME) if CHROME else p.chromium.launch()
        for name, screen, size, script in SCENES:
            if only and only not in name:
                continue
            take_still(browser, name, screen, size, script)
            take_gif(browser, name, screen, size, script)
            print("できた:", name)
        browser.close()
    shutil.rmtree(FRAMES_TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
