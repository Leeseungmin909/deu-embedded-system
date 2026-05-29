import cv2
import numpy as np


def diffImage(i0, i1, i2):
    diff0 = cv2.absdiff(i0, i1)
    diff1 = cv2.absdiff(i1, i2)
    return cv2.bitwise_and(diff0, diff1)


def getGrayCamImg(cam):
    ret, img = cam.read()

    if not ret:
        return None

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return gray


def updateCameraImage(cam, i):
    i[0] = i[1]
    i[1] = i[2]
    i[2] = getGrayCamImg(cam)


if __name__ == "__main__":
    thresh = 32

    cam = cv2.VideoCapture(0)
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

    img = cam.read()[1]
    i0 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    img = cam.read()[1]
    i1 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    img = cam.read()[1]
    i2 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    while True:
        diff = diffImage(i0, i1, i2)

        ret, thrimg = cv2.threshold(diff, thresh, 1, cv2.THRESH_BINARY)
        count = cv2.countNonZero(thrimg)

        if count > 1:
            nz = np.nonzero(thrimg)

            cv2.rectangle(
                diff,
                (min(nz[1]), min(nz[0])),
                (max(nz[1]), max(nz[0])),
                (255, 0, 0),
                2
            )

            cv2.rectangle(
                img,
                (min(nz[1]), min(nz[0])),
                (max(nz[1]), max(nz[0])),
                (0, 0, 255),
                2
            )

            cv2.imwrite("capture.jpg", img)

        cv2.imshow("Detecting Motion", diff)

        i0 = i1
        i1 = i2

        img = cam.read()[1]
        i2 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        key = cv2.waitKey(10)

        if key == 27:
            break

    cam.release()
    cv2.destroyAllWindows()