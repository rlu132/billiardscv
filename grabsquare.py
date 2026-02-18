import sys
import cv2 as cv
import numpy as np
 
 
def grabsquare(argv):
    '''Zooms and crops image such that the result is the table itself'''
    default_file = 'IMG_4497.jpg'
    filename = argv[0] if len(argv) > 0 else default_file

    # Loads an image
    img = cv.imread(cv.samples.findFile(filename), cv.IMREAD_COLOR)

    # Check if image is loaded fine
    if img is None:
        print ('Error opening image!')
        print ('Usage: hough_circle.py [image_name -- default ' + default_file + '] \n')
        return -1
    # duplicate frame for result and processing
    output = img

    # process frame by blurring -> rgb to bgr --> split into channels
    img = cv.GaussianBlur(img,(5,5),0)
    bgr = cv.cvtColor(img, cv.COLOR_BGR2RGB)
    h,s,v = cv.split(bgr)

    # detect edges using canny
    edges = cv.Canny(h,50000,70000, apertureSize=7, L2gradient=True)
    
    # find contours given canny img, then sort them by their area
    # contourArea(x,True) can give duplicate values so we take the negative values, meaning the contour is oriented counterclockwise, which means it is the inner part of the countour.
    contours, hierarchy = cv.findContours(edges, cv.RETR_TREE, cv.CHAIN_APPROX_NONE)
    contours = sorted(contours, key=lambda x: cv.contourArea(x,True))[0:4]

    # calculate centers of the contours using centroid, then draw contour along with center
    points = []
    for i in contours:
       M = cv.moments(i)
    #    print('moment10', M['m10'],'moment01',M['m01'],'area:',cv.contourArea(i,False))
       cX = int(M['m10']/M['m00'])
       cY = int(M['m01']/M['m00'])
       cv.drawContours(output, i, -1,(0,255,0),3)
       cv.circle(output, (cX,cY), 7, (0,0,255), -1)
       points.append([cX,cY])
    points = np.float32(points)

    # create target points for perspective transformation, calculate the transform matrix then transform
    ouput_points = np.float32([[2500,0], [0,0], [0,1600], [2500,1600]])
    np.save("perspective_coords.npy", points)
    
    M = cv.getPerspectiveTransform(points,ouput_points)
    result = cv.warpPerspective(output, M, (2500,1600))

    # Output images of detected square, 
    cv.imwrite('detected_edge_square.png', edges)
    cv.imwrite('detected_square.png', output)
    cv.imwrite('result.png', result)

    return 0
 
 
if __name__ == "__main__":
 grabsquare(sys.argv[1:])