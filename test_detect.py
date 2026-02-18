import sys
import cv2
import numpy as np

# Define output window size
ouput_points = np.float32([ [0,0], [0,960], [1500,0], [1500,960]])

points = np.load("perspective_coords.npy").astype(np.float32)
img = np.load("saved_frame.npy")

blur = cv2.GaussianBlur(img, (5,5),0)

M = cv2.getPerspectiveTransform(points, ouput_points)
warped = cv2.warpPerspective(blur, M, (1500,960))

hsv = cv2.cvtColor(warped, cv2.COLOR_BGR2HSV)
b,g,r = cv2.split(img)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
edges = cv2.Canny(gray, 600,700, apertureSize=5 )
# METHOD 1: HoughCircles (Quick attempt)
circles_hough = cv2.HoughCircles(
    gray,
    cv2.HOUGH_GRADIENT,
    dp=1.7,
    minDist=15,  # Balls are at least 30px apart
    param1=45,
    param2=20,   # Lower threshold for better detection
    minRadius=5,
    maxRadius=10
)

output_hough = img.copy()
if circles_hough is not None:
    circles_hough = np.uint16(np.around(circles_hough))
    for i in circles_hough[0, :]:
        cv2.circle(output_hough, (i[0], i[1]), i[2], (255, 0, 0), 1)
        # cv2.circle(output_hough, (i[0], i[1]), 2, (255, 0, 0), 3)

warped_hough = cv2.warpPerspective(output_hough, M, (1500,960))



# cv2.imshow("frame",edges)
# cv2.waitKey(0)
# cv2.imshow("frame",warped_hough)
cv2.waitKey(0)
# cv2.imwrite("warped.jpeg", warped)
cv2.destroyAllWindows