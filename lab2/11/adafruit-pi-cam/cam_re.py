#!/usr/bin/env python3
# cam_re.py
# Raspberry Pi Camera + 3.5inch TFT Touch Camera
# Current environment version:
# - X11 display: 480x320
# - Camera backend: Picamera2
# - Touch input: X11 mouse/touch event
#
# Run:
#   cd ~/leeseungmin/lab2/11/adafruit-pi-cam
#   python3 cam_re.py
#
# Controls:
#   Touch preview area / SPACE : Capture
#   Gear button                : Settings
#   Play button                : Show last image
#   ESC or q                   : Quit

import os
import sys
import time
import pickle
import fnmatch
from datetime import datetime

import pygame
from pygame.locals import *

from picamera2 import Picamera2


# -------------------------------------------------------------------------
# Basic settings
# -------------------------------------------------------------------------

SCREEN_W = 480
SCREEN_H = 320

PREVIEW_H = 260
BAR_Y = 260
BAR_H = 60

ICON_PATH = "icons"
SAVE_DIR = os.path.expanduser("~/Photos")
SETTINGS_FILE = "cam_re.pkl"

os.makedirs(SAVE_DIR, exist_ok=True)

os.environ.setdefault("SDL_VIDEODRIVER", "x11")
os.environ.setdefault("DISPLAY", ":0")

# 화면 방향이 뒤집히거나 돌아가면 0, 90, 180, 270 중 하나로 변경
ROTATE_PREVIEW = 0


# -------------------------------------------------------------------------
# Icon / Button
# -------------------------------------------------------------------------

class Icon:

    def __init__(self, name):
        self.name = name
        self.bitmap = None

        path = os.path.join(ICON_PATH, name + ".png")

        try:
            self.bitmap = pygame.image.load(path).convert_alpha()
        except Exception:
            self.bitmap = None


class Button:

    def __init__(self, rect, **kwargs):
        self.rect = pygame.Rect(rect)
        self.color = kwargs.get("color", None)

        self.bg = kwargs.get("bg", None)
        self.fg = kwargs.get("fg", None)

        self.iconBg = None
        self.iconFg = None

        self.text = kwargs.get("text", "")
        self.callback = kwargs.get("cb", None)
        self.value = kwargs.get("value", None)

    def selected(self, pos):
        if self.rect.collidepoint(pos):
            if self.callback:
                if self.value is None:
                    self.callback()
                else:
                    self.callback(self.value)
            return True

        return False

    def draw(self, screen, font):
        if self.color:
            pygame.draw.rect(screen, self.color, self.rect)

        if self.iconBg and self.iconBg.bitmap:
            bmp = self.iconBg.bitmap
            x = self.rect.x + (self.rect.w - bmp.get_width()) // 2
            y = self.rect.y + (self.rect.h - bmp.get_height()) // 2
            screen.blit(bmp, (x, y))

        elif self.text:
            pygame.draw.rect(screen, (58, 68, 78), self.rect)
            pygame.draw.rect(screen, (230, 230, 230), self.rect, 2)

            label = font.render(self.text, True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=self.rect.center))

        if self.iconFg and self.iconFg.bitmap:
            bmp = self.iconFg.bitmap
            x = self.rect.x + (self.rect.w - bmp.get_width()) // 2
            y = self.rect.y + (self.rect.h - bmp.get_height()) // 2
            screen.blit(bmp, (x, y))

    def setBg(self, name):
        self.bg = name
        self.iconBg = findIcon(name)


# -------------------------------------------------------------------------
# Picamera2 wrapper
# -------------------------------------------------------------------------

class PiCamera2Compat:

    def __init__(self):
        self.picam2 = Picamera2()

        preview_config = self.picam2.create_preview_configuration(
            main={"size": (640, 480), "format": "RGB888"}
        )

        self.picam2.configure(preview_config)
        self.picam2.start()

        time.sleep(1.0)

        self.resolution = (1280, 720)
        self.crop = (0.0, 0.0, 1.0, 1.0)
        self.image_effect = "none"
        self.ISO = 0

    def close(self):
        try:
            self.picam2.stop()
        except Exception:
            pass

    def _effect_surface(self, surface):
        if self.image_effect == "negative":
            arr = pygame.surfarray.pixels3d(surface)
            arr[:, :, :] = 255 - arr[:, :, :]
            del arr

        return surface

    def previewSurface(self, size):
        frame = self.picam2.capture_array()

        # frame: H x W x 3, RGB888
        surf = pygame.image.frombuffer(
            frame.tobytes(),
            (frame.shape[1], frame.shape[0]),
            "RGB"
        )

        if ROTATE_PREVIEW == 90:
            surf = pygame.transform.rotate(surf, 90)
        elif ROTATE_PREVIEW == 180:
            surf = pygame.transform.rotate(surf, 180)
        elif ROTATE_PREVIEW == 270:
            surf = pygame.transform.rotate(surf, 270)

        surf = pygame.transform.scale(surf, size)
        surf = self._effect_surface(surf)

        return surf

    def capture(self, filename):
        # 실시간 프리뷰 중에도 파일 촬영 가능
        self.picam2.capture_file(filename)


# -------------------------------------------------------------------------
# Global state
# -------------------------------------------------------------------------

screen = None
camera = None

fontBig = None
fontMid = None
fontSmall = None

screenMode = 3
screenModePrior = -1
settingMode = 4

storeMode = 0
storeModePrior = -1

sizeMode = 0
fxMode = 0
isoMode = 0

saveIdx = -1
loadIdx = -1
scaled = None

message = ""

icons = []

sizeData = [
    [(1280, 720), (SCREEN_W, PREVIEW_H), (0.0, 0.0, 1.0, 1.0)],
    [(640, 480),  (SCREEN_W, PREVIEW_H), (0.0, 0.0, 1.0, 1.0)],
    [(480, 320),  (SCREEN_W, PREVIEW_H), (0.0, 0.0, 1.0, 1.0)]
]

isoData = [
    [0, 50], [100, 90], [200, 130], [320, 170],
    [400, 210], [500, 250], [640, 310], [800, 370]
]

fxData = [
    "none",
    "negative"
]

pathData = [
    SAVE_DIR,
    SAVE_DIR,
    SAVE_DIR
]


# -------------------------------------------------------------------------
# Utilities
# -------------------------------------------------------------------------

def findIcon(name):
    if name is None:
        return None

    for icon in icons:
        if icon.name == name:
            return icon

    return None


def drawText(text, x, y, font, color=(255, 255, 255), center=True):
    label = font.render(text, True, color)

    if center:
        rect = label.get_rect(center=(x, y))
    else:
        rect = label.get_rect(topleft=(x, y))

    screen.blit(label, rect)


def setMessage(text):
    global message
    message = text


def imgRange(path):
    min_idx = 9999
    max_idx = 0

    try:
        for file in os.listdir(path):
            if fnmatch.fnmatch(file, "IMG_[0-9][0-9][0-9][0-9].JPG"):
                idx = int(file[4:8])

                if idx < min_idx:
                    min_idx = idx

                if idx > max_idx:
                    max_idx = idx

    except Exception:
        return None

    if min_idx > max_idx:
        return None

    return (min_idx, max_idx)


def nextImageIndex(path):
    r = imgRange(path)

    if r is None:
        return 1

    return r[1] + 1


def saveSettings():
    try:
        data = {
            "fx": fxMode,
            "iso": isoMode,
            "size": sizeMode,
            "store": storeMode
        }

        with open(SETTINGS_FILE, "wb") as f:
            pickle.dump(data, f)

    except Exception:
        pass


def loadSettings():
    global fxMode, isoMode, sizeMode, storeMode

    try:
        with open(SETTINGS_FILE, "rb") as f:
            data = pickle.load(f)

        fxMode = data.get("fx", fxMode)
        isoMode = data.get("iso", isoMode)
        sizeMode = data.get("size", sizeMode)
        storeMode = data.get("store", storeMode)

    except Exception:
        pass


# -------------------------------------------------------------------------
# Callbacks
# -------------------------------------------------------------------------

def quitCallback():
    saveSettings()
    raise SystemExit


def doneCallback():
    global screenMode, settingMode

    if screenMode >= 4:
        settingMode = screenMode
        saveSettings()

    screenMode = 3


def settingCallback(n):
    global screenMode

    screenMode += n

    if screenMode < 4:
        screenMode = len(buttons) - 1
    elif screenMode >= len(buttons):
        screenMode = 4


def viewCallback(n):
    global screenMode, screenModePrior

    if n == 0:
        screenMode = settingMode

    elif n == 1:
        r = imgRange(pathData[storeMode])

        if r:
            showImage(r[1])
        else:
            screenMode = 2
            screenModePrior = -1
            setMessage("No images")

    else:
        takePicture()


def imageCallback(n):
    global screenMode

    if n == 0:
        screenMode = 1
    else:
        showNextImage(n)


def deleteCallback(n):
    global loadIdx, screenMode, screenModePrior, scaled

    if n is True and loadIdx >= 0:
        filename = os.path.join(pathData[storeMode], "IMG_" + "%04d" % loadIdx + ".JPG")

        try:
            os.remove(filename)
            setMessage("Deleted")
        except Exception as e:
            print("삭제 실패:", e)
            setMessage("Delete failed")

    r = imgRange(pathData[storeMode])

    if r:
        showImage(r[1])
    else:
        scaled = None
        loadIdx = -1
        screenMode = 2
        screenModePrior = -1


def storeModeCallback(n):
    global storeMode

    buttons[4][storeMode + 3].setBg("radio3-0")
    storeMode = n
    buttons[4][storeMode + 3].setBg("radio3-1")
    setMessage("Storage changed")


def sizeModeCallback(n):
    global sizeMode

    buttons[5][sizeMode + 3].setBg("radio3-0")
    sizeMode = n
    buttons[5][sizeMode + 3].setBg("radio3-1")
    camera.resolution = sizeData[sizeMode][0]
    setMessage("Size changed")


def fxCallback(n):
    global fxMode

    fxMode = (fxMode + n) % len(fxData)
    camera.image_effect = fxData[fxMode]

    buttons[6][5].setBg("fx-" + fxData[fxMode])
    setMessage("Effect: " + fxData[fxMode])


def isoCallback(n):
    global isoMode

    isoMode = (isoMode + n) % len(isoData)
    camera.ISO = isoData[isoMode][0]
    buttons[7][5].setBg("iso-" + str(isoData[isoMode][0]))

    setMessage("ISO: " + str(isoData[isoMode][0]))


# -------------------------------------------------------------------------
# Photo functions
# -------------------------------------------------------------------------

def takePicture():
    global saveIdx, scaled, loadIdx, storeModePrior

    path = pathData[storeMode]
    os.makedirs(path, exist_ok=True)

    if storeMode != storeModePrior:
        saveIdx = nextImageIndex(path)
        storeModePrior = storeMode

    while True:
        filename = os.path.join(path, "IMG_" + "%04d" % saveIdx + ".JPG")

        if not os.path.exists(filename):
            break

        saveIdx += 1

        if saveIdx > 9999:
            saveIdx = 1

    setMessage("Capturing...")
    drawScreen()
    pygame.display.update()

    try:
        camera.resolution = sizeData[sizeMode][0]
        camera.capture(filename)

        img = pygame.image.load(filename)
        scaled = pygame.transform.scale(img, sizeData[sizeMode][1])

        loadIdx = saveIdx
        saveIdx += 1

        setMessage("Saved: " + os.path.basename(filename))

        screen.fill((0, 0, 0))
        screen.blit(scaled, (0, 0))
        pygame.display.update()
        pygame.time.wait(1000)

    except Exception as e:
        print("촬영 실패:", e)
        setMessage("Capture failed")


def showImage(n):
    global scaled, loadIdx, screenMode, screenModePrior

    filename = os.path.join(pathData[storeMode], "IMG_" + "%04d" % n + ".JPG")

    try:
        img = pygame.image.load(filename)
        scaled = pygame.transform.scale(img, sizeData[sizeMode][1])
        loadIdx = n
        screenMode = 0
        screenModePrior = -1
        setMessage("Image: " + str(n))

    except Exception as e:
        print("이미지 표시 실패:", e)
        setMessage("Image load failed")


def showNextImage(direction):
    if loadIdx < 0:
        r = imgRange(pathData[storeMode])

        if r:
            showImage(r[1])
        else:
            setMessage("No images")

        return

    n = loadIdx

    for _ in range(10000):
        n += direction

        if n > 9999:
            n = 1
        elif n < 1:
            n = 9999

        filename = os.path.join(pathData[storeMode], "IMG_" + "%04d" % n + ".JPG")

        if os.path.exists(filename):
            showImage(n)
            return

    setMessage("No images")


# -------------------------------------------------------------------------
# Buttons
# -------------------------------------------------------------------------

buttons = [
    # 0: playback
    [Button((0, BAR_Y, SCREEN_W, BAR_H), bg="done", text="DONE", cb=doneCallback),
     Button((0, 0, 90, 60), bg="prev", text="PREV", cb=imageCallback, value=-1),
     Button((SCREEN_W - 90, 0, 90, 60), bg="next", text="NEXT", cb=imageCallback, value=1),
     Button((190, 0, 100, 60), bg="trash", text="DEL", cb=imageCallback, value=0)],

    # 1: delete
    [Button((0, 35, SCREEN_W, 40), bg="delete", text="DELETE?"),
     Button((70, 110, 150, 90), bg="yn", fg="yes", text="YES", cb=deleteCallback, value=True),
     Button((260, 110, 150, 90), bg="yn", fg="no", text="NO", cb=deleteCallback, value=False)],

    # 2: no images
    [Button((0, 0, SCREEN_W, SCREEN_H), cb=doneCallback),
     Button((0, BAR_Y, SCREEN_W, BAR_H), bg="done", text="DONE"),
     Button((0, 80, SCREEN_W, 80), bg="empty", text="NO IMAGES")],

    # 3: viewfinder
    [Button((0, BAR_Y, 230, BAR_H), bg="gear", text="SET", cb=viewCallback, value=0),
     Button((250, BAR_Y, 230, BAR_H), bg="play", text="PLAY", cb=viewCallback, value=1),
     Button((0, 0, SCREEN_W, PREVIEW_H), cb=viewCallback, value=2)],

    # 4: storage
    [Button((0, BAR_Y, SCREEN_W, BAR_H), bg="done", text="DONE", cb=doneCallback),
     Button((0, 0, 90, 60), bg="prev", text="PREV", cb=settingCallback, value=-1),
     Button((SCREEN_W - 90, 0, 90, 60), bg="next", text="NEXT", cb=settingCallback, value=1),
     Button((50, 100, 110, 90), bg="radio3-1", fg="store-folder", text="FOLDER", cb=storeModeCallback, value=0),
     Button((185, 100, 110, 90), bg="radio3-0", fg="store-boot", text="BOOT", cb=storeModeCallback, value=1),
     Button((320, 100, 110, 90), bg="radio3-0", fg="store-dropbox", text="DROP", cb=storeModeCallback, value=2),
     Button((0, 60, SCREEN_W, 30), bg="storage", text="STORAGE")],

    # 5: size
    [Button((0, BAR_Y, SCREEN_W, BAR_H), bg="done", text="DONE", cb=doneCallback),
     Button((0, 0, 90, 60), bg="prev", text="PREV", cb=settingCallback, value=-1),
     Button((SCREEN_W - 90, 0, 90, 60), bg="next", text="NEXT", cb=settingCallback, value=1),
     Button((50, 100, 110, 90), bg="radio3-1", fg="size-l", text="L", cb=sizeModeCallback, value=0),
     Button((185, 100, 110, 90), bg="radio3-0", fg="size-m", text="M", cb=sizeModeCallback, value=1),
     Button((320, 100, 110, 90), bg="radio3-0", fg="size-s", text="S", cb=sizeModeCallback, value=2),
     Button((0, 60, SCREEN_W, 30), bg="size", text="SIZE")],

    # 6: effect
    [Button((0, BAR_Y, SCREEN_W, BAR_H), bg="done", text="DONE", cb=doneCallback),
     Button((0, 0, 90, 60), bg="prev", text="PREV", cb=settingCallback, value=-1),
     Button((SCREEN_W - 90, 0, 90, 60), bg="next", text="NEXT", cb=settingCallback, value=1),
     Button((0, 110, 90, 60), bg="prev", text="-", cb=fxCallback, value=-1),
     Button((SCREEN_W - 90, 110, 90, 60), bg="next", text="+", cb=fxCallback, value=1),
     Button((0, 105, SCREEN_W, 80), bg="fx-none", text="EFFECT"),
     Button((0, 60, SCREEN_W, 30), bg="fx", text="FX")],

    # 7: ISO
    [Button((0, BAR_Y, SCREEN_W, BAR_H), bg="done", text="DONE", cb=doneCallback),
     Button((0, 0, 90, 60), bg="prev", text="PREV", cb=settingCallback, value=-1),
     Button((SCREEN_W - 90, 0, 90, 60), bg="next", text="NEXT", cb=settingCallback, value=1),
     Button((0, 110, 90, 60), bg="prev", text="-", cb=isoCallback, value=-1),
     Button((SCREEN_W - 90, 110, 90, 60), bg="next", text="+", cb=isoCallback, value=1),
     Button((0, 105, SCREEN_W, 80), bg="iso-0", text="ISO"),
     Button((0, 60, SCREEN_W, 30), bg="iso", text="ISO")],

    # 8: quit
    [Button((0, BAR_Y, SCREEN_W, BAR_H), bg="done", text="DONE", cb=doneCallback),
     Button((0, 0, 90, 60), bg="prev", text="PREV", cb=settingCallback, value=-1),
     Button((SCREEN_W - 90, 0, 90, 60), bg="next", text="NEXT", cb=settingCallback, value=1),
     Button((160, 105, 160, 90), bg="quit-ok", text="QUIT", cb=quitCallback),
     Button((0, 60, SCREEN_W, 30), bg="quit", text="QUIT")]
]


# -------------------------------------------------------------------------
# Draw / init
# -------------------------------------------------------------------------

def loadIcons():
    if not os.path.isdir(ICON_PATH):
        return

    for file in os.listdir(ICON_PATH):
        if fnmatch.fnmatch(file, "*.png"):
            icons.append(Icon(file.split(".")[0]))

    for screenButtons in buttons:
        for button in screenButtons:
            if button.bg:
                button.iconBg = findIcon(button.bg)
            if button.fg:
                button.iconFg = findIcon(button.fg)


def drawScreen():
    global screenModePrior

    if screenMode == 3 or screenMode >= 4:
        try:
            img = camera.previewSurface(sizeData[sizeMode][1])
        except Exception as e:
            print("프리뷰 실패:", e)
            img = None

    elif screenMode < 2:
        img = scaled

    else:
        img = None

    if img is None:
        screen.fill((0, 0, 0))
    else:
        screen.blit(img, (0, 0))

    if screenMode >= 4:
        overlay = pygame.Surface((SCREEN_W, PREVIEW_H))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

    for button in buttons[screenMode]:
        button.draw(screen, fontMid)

    if message:
        pygame.draw.rect(screen, (0, 0, 0), (0, SCREEN_H - 24, SCREEN_W, 24))
        drawText(message, SCREEN_W // 2, SCREEN_H - 12, fontSmall)

    pygame.display.update()
    screenModePrior = screenMode


def initPygame():
    pygame.init()

    display = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN)
    pygame.mouse.set_visible(True)

    return display


def main():
    global screen, camera, fontBig, fontMid, fontSmall

    screen = initPygame()

    fontBig = pygame.font.SysFont(None, 34)
    fontMid = pygame.font.SysFont(None, 26)
    fontSmall = pygame.font.SysFont(None, 18)

    loadIcons()
    loadSettings()

    camera = PiCamera2Compat()
    camera.resolution = sizeData[sizeMode][0]
    camera.image_effect = fxData[fxMode]

    print("cam_re.py 실행")
    print("화면 터치: 촬영 / SPACE: 촬영 / ESC 또는 q: 종료")
    print("사진 저장 경로:", pathData[storeMode])
    print("화면 크기:", SCREEN_W, SCREEN_H)

    clock = pygame.time.Clock()

    try:
        while True:
            for event in pygame.event.get():
                if event.type == QUIT:
                    quitCallback()

                elif event.type == KEYDOWN:
                    if event.key == K_ESCAPE or event.key == K_q:
                        quitCallback()
                    elif event.key == K_SPACE:
                        takePicture()

                elif event.type == MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()

                    for button in buttons[screenMode]:
                        if button.selected(pos):
                            break

            drawScreen()
            clock.tick(20)

    finally:
        if camera:
            camera.close()
        pygame.quit()


if __name__ == "__main__":
    main()
