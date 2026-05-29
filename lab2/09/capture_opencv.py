import cv2

cam = cv2.VideoCapture(0)

ret, img = cam.read()

if ret:
    cv2.imwrite("capture.jpg", img)
    print("capture.jpg 저장 완료")
else:
    print("카메라 프레임을 읽지 못했습니다.")

cam.release()